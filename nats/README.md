# Exercise 4.6: NATS message broker

Install (namespace `project`, release `my-nats`):
  helm repo add nats https://nats-io.github.io/k8s/helm/charts/
  helm install my-nats nats/nats --namespace project -f values.yaml

The broker serves the todo project: todo-backend publishes one message
per event to subject `todos` (todo_created / todo_done); the broadcaster
service (`broadcaster/`) subscribes and logs them.

Monitoring: the chart's Prometheus exporter sidecar (port 7777) and the
PodMonitor are enabled; the PodMonitor carries label `release: monitoring`
so the ex. 2.10 kube-prometheus-stack in namespace `monitoring` scrapes it.
Check: `kubectl -n project port-forward my-nats-0 8222:8222` then open
http://localhost:8222/varz ; in Prometheus, look for a target whose job
mentions nats.
