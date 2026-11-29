# Exercise 4.7: ArgoCD for the Log Output application

Install (namespace `argocd`):
  kubectl create namespace argocd
  kubectl apply --server-side -n argocd -f \
    https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
Server-side apply is used because client-side apply fails on the large
ArgoCD CRDs (the last-applied-configuration annotation exceeds the
256KiB limit - same problem as the Argo Rollouts CRDs in ex. 4.4).

Applications (in `argocd/applications/`, applied with kubectl):
  log-output.yaml  -> path log_output/manifests, namespace exercises
  pingpong.yaml    -> path pingpong/manifests,  namespace exercises
Both sync from the public repo https://github.com/haseeb721/devops-with-kubernetes
(branch main) with automated sync + self-heal, prune off.

Access (the argocd-server Service is ClusterIP; a LoadBalancer gets no
external IP on this k3d cluster, so use a port-forward):
  kubectl -n argocd port-forward svc/argocd-server 8080:443
  open https://localhost:8080 (admin password in Secret
  argocd-initial-admin-secret, namespace argocd - only readable by the
  cluster admin; it is NOT stored in this repo).

Self-heal test: `kubectl -n exercises scale deployment/log-output
--replicas=2` - ArgoCD scales it back to 1 (the git desired state).
