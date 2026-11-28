# Monitoring (ex. 2.10) — Prometheus, Loki, Grafana

Installed with Helm (v3.22.1) into namespace `monitoring`:

```sh
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update
kubectl create namespace monitoring
helm install loki grafana/loki -n monitoring -f loki-values.yaml
helm install promtail grafana/promtail -n monitoring -f promtail-values.yaml
helm install monitoring prometheus-community/kube-prometheus-stack \
  -n monitoring -f kube-prometheus-stack-values.yaml
```

What it is:

- **Prometheus** (kube-prometheus-stack) scrapes the cluster: Kubernetes
  nodes, pods, kubelet, kube-state-metrics, node-exporter and the
  Prometheus operator itself. Reach it with
  `kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090`
  then http://localhost:9090 (Targets page shows the scrape targets).
- **Loki** (grafana/loki, single-binary) stores pod logs, shipped by
  **Promtail** (grafana/promtail DaemonSet, tails /var/log/pods on every
  node and pushes to Loki). Grafana reaches Loki through the
  `loki-gateway` service (http://loki-gateway.monitoring.svc.cluster.local).
  Reach Loki directly with
  `kubectl port-forward -n monitoring svc/loki-gateway 3100:80`
  then http://localhost:3100/ready, or query
  /loki/api/v1/query?query={namespace="project"}.
- **Grafana** (part of kube-prometheus-stack) has Prometheus (default)
  and Loki datasources pre-configured (see
  kube-prometheus-stack-values.yaml). Reach it with
  `kubectl port-forward -n monitoring svc/monitoring-grafana 3000:80`
  then http://localhost:3000, login admin / prom-operator.

Note: the stack is Helm-managed, so the manifests live in the Helm
release, not as YAML files in this repo; the values files above are the
source of truth for how it was installed.
