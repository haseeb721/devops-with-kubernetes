# Exercise 4.3: Prometheus

A second kube-prometheus-stack installation in its own namespace
`prometheus` (the ex. 2.10 stack lives in namespace `monitoring`).

Install:
  kubectl create namespace prometheus
  helm install prometheus prometheus-community/kube-prometheus-stack \
    --namespace prometheus -f kube-prometheus-stack-values.yaml

Query (port-forward the Prometheus service to 9090 first):
  sum(kube_pod_info{namespace="prometheus", created_by_kind="StatefulSet"})
The kube-prometheus-stack operator itself runs as a StatefulSet in this
namespace, so the query returns 1.
