#!/usr/bin/env python3
"""Exercise 5.1: DummySite controller (Python stdlib only).

Watches DummySite custom resources (group stable.dwk, v1) in the
DUMMYSITE_NAMESPACE namespace. For each DummySite it fetches
spec.website_url with urllib, stores the HTML in a ConfigMap
<name>-html, and creates a Deployment <name>-site (nginx:alpine serving
the ConfigMap) + a Service <name>-site. All three carry an
OwnerReference to the DummySite, so deleting the DummySite garbage
collects them. The DummySite status is updated to Serving / Failed.

Uses the in-cluster ServiceAccount token and CA, talking to the API
server over HTTPS with urllib. No third-party dependencies.
"""
import json
import os
import ssl
import time
import urllib.error
import urllib.request

API = "https://kubernetes.default.svc"
TOKEN = open("/var/run/secrets/kubernetes.io/serviceaccount/token").read().strip()
CA = "/var/run/secrets/kubernetes.io/serviceaccount/ca.crt"
NS = os.environ.get("DUMMYSITE_NAMESPACE", "exercises")
GROUP = "stable.dwk"
VERSION = "v1"


def log(msg):
    print(f"[dummysite-controller] {msg}", flush=True)


def api(method, path, body=None, timeout=30):
    ctx = ssl.create_default_context(cafile=CA)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Authorization", "Bearer " + TOKEN)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def owner_ref(site):
    return {
        "apiVersion": f"{GROUP}/{VERSION}",
        "kind": "DummySite",
        "name": site["metadata"]["name"],
        "uid": site["metadata"]["uid"],
    }


def apply_resource(kind, path, obj):
    """Create obj at path (a collection URL), or replace it if it
    already exists."""
    status, _ = api("POST", path, obj)
    if status in (200, 201):
        return True
    if status == 409:
        # Already exists: fetch it for its resourceVersion, then replace.
        item_path = path + "/" + obj["metadata"]["name"]
        s2, existing = api("GET", item_path)
        if s2 == 200:
            obj["metadata"]["resourceVersion"] = existing["metadata"]["resourceVersion"]
            s3, _ = api("PUT", item_path, obj)
            return s3 in (200, 201)
    log(f"apply {kind} failed: HTTP {status}")
    return False


def fetch_website(url):
    req = urllib.request.Request(url, headers={"User-Agent": "dummysite-controller/5.1"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", "replace")


def set_status(name, phase, message):
    # Only write when the status actually changes: a status write
    # triggers a MODIFIED watch event, and writing the same value
    # every time would reconcile forever.
    s, current = api("GET", f"/apis/{GROUP}/{VERSION}/namespaces/{NS}/dummysites/{name}")
    if s == 200:
        cur = current.get("status") or {}
        if cur.get("phase") == phase and cur.get("message") == message:
            return
    # The status subresource needs a merge patch (application/json is
    # rejected with 415 for CRDs).
    body = {"status": {"phase": phase, "message": message}}
    ctx = ssl.create_default_context(cafile=CA)
    req = urllib.request.Request(
        f"{API}/apis/{GROUP}/{VERSION}/namespaces/{NS}/dummysites/{name}/status",
        data=json.dumps(body).encode(), method="PATCH")
    req.add_header("Authorization", "Bearer " + TOKEN)
    req.add_header("Content-Type", "application/merge-patch+json")
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
            resp.read()
    except urllib.error.HTTPError as e:
        log(f"status update for {name} failed: HTTP {e.code}")


def reconcile(site):
    name = site["metadata"]["name"]
    # Re-fetch first: a watch event can be stale (queued before the CR
    # was deleted). If the DummySite is gone, do nothing — otherwise we
    # would recreate resources the garbage collector just deleted, and
    # the GC would delete them again in a loop. The fresh object also
    # gives the current UID for the OwnerReferences.
    s, current = api("GET", f"/apis/{GROUP}/{VERSION}/namespaces/{NS}/dummysites/{name}")
    if s == 404:
        log(f"DummySite {name} no longer exists, skipping stale reconcile")
        return
    if s != 200:
        log(f"re-fetch of DummySite {name} failed: HTTP {s}")
        return
    site = current
    url = site["spec"]["website_url"]
    log(f"reconciling DummySite {name} -> {url}")
    try:
        html = fetch_website(url)
    except Exception as e:  # noqa: BLE001 - report the fetch failure in status
        log(f"fetch {url} failed: {e}")
        set_status(name, "Failed", f"could not fetch {url}: {e}")
        return
    ref = owner_ref(site)
    cm = {
        "apiVersion": "v1",
        "kind": "ConfigMap",
        "metadata": {"name": f"{name}-html", "namespace": NS,
                     "ownerReferences": [ref]},
        "data": {"index.html": html},
    }
    dep = {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {"name": f"{name}-site", "namespace": NS,
                     "ownerReferences": [ref]},
        "spec": {
            "replicas": 1,
            "selector": {"matchLabels": {"dummysite": name}},
            "template": {
                "metadata": {"labels": {"dummysite": name}},
                "spec": {
                    "volumes": [{"name": "html",
                                 "configMap": {"name": f"{name}-html"}}],
                    "containers": [{
                        "name": "nginx",
                        "image": "nginx:alpine",
                        "ports": [{"containerPort": 80}],
                        "volumeMounts": [{"name": "html",
                                          "mountPath": "/usr/share/nginx/html"}],
                    }],
                },
            },
        },
    }
    svc = {
        "apiVersion": "v1",
        "kind": "Service",
        "metadata": {"name": f"{name}-site", "namespace": NS,
                     "ownerReferences": [ref]},
        "spec": {
            "selector": {"dummysite": name},
            "ports": [{"port": 80, "targetPort": 80}],
        },
    }
    ok = apply_resource("ConfigMap", f"/api/v1/namespaces/{NS}/configmaps", cm)
    ok = apply_resource("Deployment", f"/apis/apps/v1/namespaces/{NS}/deployments", dep) and ok
    ok = apply_resource("Service", f"/api/v1/namespaces/{NS}/services", svc) and ok
    if ok:
        set_status(name, "Serving", f"serving {url} ({len(html)} bytes)")
        log(f"DummySite {name} serving {url}")
    else:
        set_status(name, "Failed", "could not create the nginx resources")


def list_sites():
    status, body = api("GET", f"/apis/{GROUP}/{VERSION}/namespaces/{NS}/dummysites")
    if status != 200:
        log(f"list DummySites failed: HTTP {status}")
        return [], ""
    return body.get("items", []), body["metadata"].get("resourceVersion", "")


def watch_loop():
    while True:
        items, rv = list_sites()
        for site in items:
            reconcile(site)
        # Watch from the list's resourceVersion; re-list on any error.
        ctx = ssl.create_default_context(cafile=CA)
        req = urllib.request.Request(
            f"{API}/apis/{GROUP}/{VERSION}/namespaces/{NS}/dummysites"
            f"?watch=true&resourceVersion={rv}")
        req.add_header("Authorization", "Bearer " + TOKEN)
        try:
            with urllib.request.urlopen(req, context=ctx, timeout=300) as resp:
                for line in resp:
                    if not line.strip():
                        continue
                    event = json.loads(line)
                    obj = event.get("object", {})
                    if event.get("type") in ("ADDED", "MODIFIED"):
                        reconcile(obj)
                    elif event.get("type") == "DELETED":
                        log(f"DummySite {obj.get('metadata', {}).get('name')} deleted (GC handles the rest)")
        except Exception as e:  # noqa: BLE001 - watch drops are normal; re-list
            log(f"watch ended ({e}); re-listing")
            time.sleep(2)


if __name__ == "__main__":
    log(f"starting, watching DummySites in namespace {NS}")
    watch_loop()
