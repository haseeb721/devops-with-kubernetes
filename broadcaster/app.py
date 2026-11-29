"""Broadcaster service - MOOC.fi DevOps with Kubernetes, Chapter 5 (ex. 4.6).

Subscribes to the "todos" subject on NATS and logs every message (the
todo_created / todo_done events published by todo-backend). Pure stdlib:
the NATS wire protocol over a raw TCP socket (server sends INFO, client
sends CONNECT, PING/PONG handshake, SUB, then MSG frames). Reconnects
forever if the broker goes away.

Env: NATS_HOST (default "my-nats", the broker Service in namespace
project), NATS_PORT (default 4222), NATS_SUBJECT (default "todos").
"""
import json
import os
import socket
import time

NATS_HOST = os.environ.get("NATS_HOST", "my-nats")
NATS_PORT = int(os.environ.get("NATS_PORT", "4222"))
SUBJECT = os.environ.get("NATS_SUBJECT", "todos")


def read_until_pong(f, what):
    """Read lines until PONG, skipping async INFO/+OK lines.

    The NATS server sends an async INFO (with "connect_info": true) after
    a subscription, before the PONG that answers the PING.
    """
    for _ in range(10):
        line = f.readline()
        if not line:
            raise RuntimeError(
                f"connection closed while waiting for PONG ({what})"
            )
        line = line.strip()
        if line == b"PONG":
            return
        if line.startswith(b"-ERR"):
            raise RuntimeError(f"server error ({what}): {line!r}")
        # INFO / +OK: ignore and keep reading


def connect():
    """Connect and subscribe; return (socket, buffered reader)."""
    s = socket.create_connection((NATS_HOST, NATS_PORT), timeout=5)
    # Block (150s) after connect: the server only pings every 120s, so the
    # 5s connect timeout would look like a lost link every 5 seconds.
    s.settimeout(150)
    f = s.makefile("rb")
    info = f.readline()
    if not info.startswith(b"INFO"):
        raise RuntimeError(f"unexpected greeting: {info!r}")
    connect_json = json.dumps(
        {
            "verbose": False,
            "pedantic": False,
            "tls_required": False,
            "name": "broadcaster",
            "lang": "python",
            "version": "1.0",
            "protocol": 1,
        }
    ).encode()
    s.sendall(b"CONNECT " + connect_json + b"\r\n")
    s.sendall(b"PING\r\n")
    read_until_pong(f, "CONNECT")
    s.sendall(f"SUB {SUBJECT} 1\r\n".encode())
    s.sendall(b"PING\r\n")
    read_until_pong(f, "SUB")
    return s, f


def serve():
    while True:
        try:
            s, f = connect()
            print(
                f"Connected to NATS {NATS_HOST}:{NATS_PORT}, "
                f"subscribed to '{SUBJECT}'",
                flush=True,
            )
        except Exception as e:  # noqa: BLE001 - retry forever
            print(f"NATS connect failed: {e}; retrying in 5s", flush=True)
            time.sleep(5)
            continue
        try:
            while True:
                line = f.readline()
                if not line:
                    raise RuntimeError("connection closed by server")
                line = line.strip()
                if line == b"PING":
                    s.sendall(b"PONG\r\n")
                    continue
                if line.startswith(b"MSG "):
                    parts = line.split()
                    # MSG <subject> <sid> [reply-to] <bytes>
                    nbytes = int(parts[-1])
                    payload = f.read(nbytes)
                    f.read(2)  # trailing CRLF
                    print(f"[{SUBJECT}] {payload.decode(errors='replace')}", flush=True)
                # ignore INFO / +OK / -ERR lines
        except Exception as e:  # noqa: BLE001 - reconnect on any drop
            print(f"NATS connection lost: {e}; reconnecting", flush=True)
            try:
                s.close()
            except Exception:
                pass
            time.sleep(2)


if __name__ == "__main__":
    serve()
