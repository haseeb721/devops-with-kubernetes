devops-with-kubernetes
========================

Muhammad Haseeb (haseeb721) - MOOC.fi DevOps with Kubernetes 2026, Chapters 2 and 3
(exercises 1.1-1.13 and 2.1-2.10).

Apps are plain Python 3 (standard library only, plus psycopg2 for the Postgres
exercises), written from scratch, containerised and deployed to a local k3d
cluster (`k3s-default`, 2 agents, port 8081:80 on the load balancer, local
registry `k3d-registry.localhost:5000`).

## Chapter 2 exercises

- [1.1](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.1) Log output app
- [1.2](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.2) Project v0.1 - todo web server
- [1.3](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.3) Declarative approach - log output
- [1.4](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.4) Project v0.2 - declarative deployment
- [1.5](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.5) Project v0.3 - GET response
- [1.6](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.6) Project v0.4 - NodePort service
- [1.7](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.7) Log output with Ingress
- [1.8](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.8) Project v0.5 - Ingress instead of NodePort
- [1.9](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.9) More services - ping-pong app
- [1.10](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.10) Even more services - two containers, one pod
- [1.11](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.11) Persisting data - shared PersistentVolume
- [1.12](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.12) Project v0.6 - hourly image, cached in a volume
- [1.13](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/1.13) Project v0.7 - todo input, button and list

## Chapter 3 exercises

- [2.1](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/2.1) Connecting pods - Log output fetches the pong count from Ping-pong over HTTP; shared volume removed
- [2.2](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/2.2) Project step 8 - todo-backend service (GET/POST /todos); todo app fetches from it
- [2.3](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/2.3) Keep them separated - Log output and Ping-pong moved to namespace `exercises`
- [2.4](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/2.4) Project step 9 - Todo App and Todo Backend moved to namespace `project` (host `project.localhost`)
- [2.5](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/2.5) Documentation and ConfigMaps - message injected into Log output from a ConfigMap (visible on /status)
- [2.6](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/2.6) Project step 10 - todo project settings (backend URL, port, image flag) moved into a ConfigMap
- [2.7](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/2.7) Stateful applications - Postgres StatefulSet for the Ping-pong counter
- [2.8](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/2.8) Project step 11 - Postgres StatefulSet for the Todo Backend; todos persist in the database
- [2.9](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/2.9) Project step 12 - hourly CronJob adds a "Read <random Wikipedia article>" todo
- [2.10](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/2.10) Project step 13 - monitoring with Prometheus, Loki and Grafana (Helm, namespace `monitoring`)

## Chapter 4 exercises

- [3.1](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.1) Pingpong GKE - GKE-ready manifests (LoadBalancer Service, Postgres with GKE default storage)
- [3.2](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.2) Pingpong + LogOutput in GKE - one Ingress for both apps
- [3.3](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.3) Gateway API instead of Ingress - Gateway + HTTPRoute (Istio GatewayClass)
- [3.4](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.4) Rewrite on /pingpong - URLRewrite filter /pingpong -> /
- [3.5](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.5) TODO project to GKE - Gateway + HTTPRoute for the todo app (host project.localhost)
- [3.6](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.6) TODO to GKE with GitHub Actions - deploy workflow (build -> Artifact Registry -> GKE)
- [3.7](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.7) Each branch = separate deployment - branch preview workflow + dev/staging overlays
- [3.8](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.8) Deleting a branch deletes the environment - branch cleanup workflow
- [3.9](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.9) DBaaS vs DIY - pros/cons comparison, see below
- [3.10](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.10) Backup DB to Google Cloud - pg_dump CronJob daily 02:00 (local equivalent; GCS upload blocked)
- [3.11](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.11) Resource limits - requests/limits on both Postgres StatefulSets + ResourceQuota and LimitRange
- [3.12](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/3.12) Logging - logging verified via Loki + Promtail (local equivalent; gcloud logging command is GKE-only)

Note: GKE deployment itself is blocked for this chapter (no GCP account / billing). Manifests are GKE-ready and were verified on the local k3d cluster.

### 3.9 DBaaS vs DIY (146 words)

Cloud SQL (DBaaS) vs self-managed Postgres on PersistentVolumeClaims (DIY):

Setup: Cloud SQL needs a few console or gcloud commands — Google provisions the instance, storage and high availability. DIY needs a StatefulSet, Secret, ConfigMap and PVC, plus image and version choice — more work up front, but no cloud account or billing.

Cost: Cloud SQL bills per instance size, storage and backups, even while idle. DIY costs only the cluster's existing nodes and disk — cheaper for a small course project, but hides the operator's time.

Maintenance: Cloud SQL patches, upgrades and handles failover. DIY leaves patching, upgrades, restarts and scaling to us.

Backups: Cloud SQL gives automated backups and point-in-time recovery with one click. DIY needs our own pg_dump CronJob (exercise 3.10) and a restore procedure to test.

Verdict: DIY is fine for learning and small loads; Cloud SQL wins for production, where managed backups outweigh its price.

## Chapter 5 exercises

- [4.1](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/4.1) Readiness probes on all four apps (GET /healthz)
- [4.2](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/4.2) Health probes - startup + liveness probes on all four apps
- [4.3](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/4.3) Prometheus - a second kube-prometheus-stack in namespace `prometheus`; the exercise query returns 2
- [4.4](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/4.4) Canary release of ping-pong with Argo Rollouts (20% -> analysis -> 50% -> 100%)
- [4.5](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/4.5) TODOs Mark as Done - POST /todos/<id>/done, done todos render struck through
- [4.6](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/4.6) Broadcaster service with NATS - todo-backend publishes todo_created / todo_done events, the broadcaster subscribes and logs them
- [4.7](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/4.7) ArgoCD for the Log Output application (Applications log-output and pingpong)
- [4.8](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/4.8) ArgoCD for the TODO application (Applications todo and todo-backend)
- [4.9](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/4.9) Environments for the TODO project - Kustomize dev/staging overlays, one ArgoCD Application per environment
- [4.10](https://github.com/haseeb721/devops-with-kubernetes/releases/tag/4.10) TODO Project Full GitOps Setup - the whole project under ArgoCD; a Git-driven change (resource requests/limits on the todo Deployment) is synced into the cluster by ArgoCD

## GitOps (ArgoCD)

ArgoCD v3.6.3 runs in namespace `argocd`. Six Applications, all with
automated sync + self-heal (prune off), all syncing branch `main` of
this repo:

| Application | Path | Manages |
| --- | --- | --- |
| log-output | log_output/manifests | log-output Deployment + Service (namespace `exercises`) |
| pingpong | pingpong/manifests | ping-pong Rollout + Service (namespace `exercises`) |
| todo | todo/manifests | todo Deployment, Service, Ingress, ConfigMap (namespace `project`) |
| todo-backend | todo-backend/manifests | todo-backend Deployment, Postgres StatefulSet, hourly CronJob, ConfigMap, Secret, Services (namespace `project`) |
| todo-dev | todo-project/overlays/dev | the whole TODO project in namespace `project-dev` (host dev.project.localhost) |
| todo-staging | todo-project/overlays/staging | the whole TODO project in namespace `project-staging` (host staging.project.localhost) |

Note: the image-cache PersistentVolume/PersistentVolumeClaim are
node-local and Bound to the main `project` namespace, so they are not
part of the Kustomize bases (see todo/manifests/kustomization.yaml);
the dev/staging overlays run with SHOW_IMAGE=false and no image
volume instead. The NodePort service removed in ex. 1.8 is never
recreated: it is excluded from the todo kustomization.

## Chapter 6: Under the Hood

### 5.5 Platform Comparison — Rancher vs OpenShift (125 words)

Rancher and OpenShift both manage Kubernetes, but they differ in philosophy. Rancher is a lightweight, open-source multi-cluster manager: it runs on any Kubernetes (including the k3d cluster used here), supports any distribution, and adds no opinionated platform layer — you keep your own cluster, networking and CI. OpenShift is a full opinionated platform: it bundles its own Kubernetes distribution, router, registry, build system and operator framework, which is powerful but locks you into Red Hat's way of doing things and needs more resources. For flexibility and avoiding vendor lock-in, Rancher wins: it manages whatever clusters you already have, works across clouds and on-prem, and lets you swap components. OpenShift fits large enterprises that want one supported, batteries-included platform and are willing to pay for it.

#### Detailed breakdown

| Aspect | Rancher | OpenShift |
| --- | --- | --- |
| What it is | Multi-cluster management plane (UI + API) on top of any Kubernetes | A complete, opinionated Kubernetes platform (OKD is the free upstream) |
| Licence / cost | Apache-2.0, free; paid support from SUSE | Commercial (Red Hat subscription); OKD is free but community-supported |
| Clusters it manages | Any: k3s, k3d, EKS, GKE, AKS, on-prem, edge | Mainly its own OpenShift clusters (can import others, but the platform is the product) |
| Installation | One Helm chart / Docker container; runs on an existing cluster | Full installer (IPI/UPI) that provisions its own cluster, control plane and nodes |
| Resource needs | Light — a single Rancher server manages many clusters | Heavy — needs dedicated control-plane nodes and more RAM/CPU per cluster |
| Networking / ingress | Uses whatever the cluster has (Traefik, NGINX, Istio) | Ships its own router (HAProxy-based) and OpenShift SDN/OVN |
| Registry / builds | None bundled — use any registry and CI | Integrated image registry, BuildConfigs and Source-to-Image |
| Vendor lock-in | Low — clusters stay plain Kubernetes; remove Rancher and they keep running | High — workloads use OpenShift APIs (Routes, BuildConfigs, DeploymentConfigs); migration means rewriting those |
| Best for | Teams that already run Kubernetes anywhere and want one pane of glass | Large enterprises that want a single supported, batteries-included platform and accept Red Hat's way |
| Verdict | Favoured here: flexibility, low cost, no lock-in, and it works on the k3d cluster this course uses | Strong platform, but the lock-in and resource cost outweigh it for this use |

### 5.8 Landscape — CNCF Cloud Native Landscape (annotated)

Annotated image: `landscape/landscape-annotated.png` (red = used directly, blue = used indirectly, i.e. a dependency of something used). Full list with details: `landscape/LANDSCAPE.md`.

Used directly in this course: Kubernetes, Helm, Prometheus, Grafana, Istio, Knative, NATS, Loki, Traefik, PostgreSQL, k3s. Argo CD and Argo Rollouts share the single "Argo" cell on the image. Used directly outside the course: Terraform, Ansible, GitLab, AWS, Alibaba Cloud, Oracle Cloud, VMware. Used indirectly (dependencies): containerd, etcd, CoreDNS, Flannel, runc. Docker and k3d are used but have no product cell on the landscape image, so they are listed but not circled.

Note: the live landscape.cncf.io site no longer serves a static PNG (it returns the web app), so the base image is the CNCF landscape PNG archived 27 Nov 2023 (Wayback Machine).
