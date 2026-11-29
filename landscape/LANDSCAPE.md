# Exercise 5.8 — CNCF Cloud Native Landscape (annotated)

Base image: the CNCF Cloud Native Landscape PNG. The live site
(landscape.cncf.io) no longer serves a static PNG — the
/images/landscape.png URL returns the interactive web app — so the base
image used here is the CNCF landscape PNG archived 27 Nov 2023
(Wayback Machine snapshot of the same URL).

- Red circles = products/projects used directly (something I know I was
  using, in this course or outside it).
- Blue circles = products/projects used indirectly (a dependency of
  something I used), except those already circled red.

Annotated image: `landscape-annotated.png` (in this directory).

## Directly used

| Product | Where used |
| --- | --- |
| Kubernetes | This course: the whole project runs on Kubernetes (local k3d/k3s cluster); also at work (OKE, Docker Swarm alongside) |
| Helm | This course: installed Prometheus, Grafana, Loki, Promtail, NATS and the kube-prometheus-stack with Helm (ex. 2.10, 4.3, 4.6) |
| Prometheus | This course: monitoring stack (ex. 2.10, 4.3); also used at work for monitoring |
| Grafana | This course: dashboards and the Loki datasource (ex. 2.10, 4.3) |
| Istio | This course: service mesh in ambient mode, Gateway API, waypoint proxy (ex. 5.2, 5.3) |
| Argo (Argo CD + Argo Rollouts) | This course: ArgoCD GitOps for the whole TODO project (ex. 4.7–4.10) and the Argo Rollouts canary release of ping-pong (ex. 4.4). The landscape has one "Argo" item for the whole Argo project family (no separate Argo CD or Argo Rollouts cells), so both are covered by this one circle. |
| Knative | This course: serverless helloworld-go and pingpong as Knative Services (ex. 5.6, 5.7) |
| NATS | This course: broadcaster service, todo_created / todo_done events (ex. 4.6) |
| Grafana Loki (labelled "Grafana loki" on the image) | This course: log aggregation with Promtail (ex. 2.10, 3.12) |
| Traefik Proxy (labelled "traefik proxy") | This course: Ingress controller of the k3d cluster (ex. 1.7–2.4). The "traefik mesh" cell is a different product and is NOT circled. |
| PostgreSQL | This course: database for ping-pong and the TODO backend (ex. 2.7, 2.8, 3.1, 3.10) |
| k3s | This course: the Kubernetes distribution inside the k3d cluster |
| Terraform | Outside the course: provisioning cloud infrastructure at work (AWS, OCI) |
| Ansible | Outside the course: configuration, patching and provisioning at work |
| GitLab | Outside the course: GitLab CI/CD pipelines at work |
| AWS (circled cell: hosted "aws", i.e. EKS) | Outside the course: production workloads at work (EC2, VPC, S3, IAM) |
| Alibaba Cloud (circled cell: hosted "Alibaba Cloud", i.e. ACK) | Outside the course: production workloads and cost optimisation at work |
| Oracle Cloud (circled cell: hosted "ORACLE", i.e. OKE) | Outside the course: OCI, including OKE; VMware-to-OCI migration at work |
| VMware vSphere | Outside the course: vSphere/vCenter virtualisation at work |

## Indirectly used (dependencies of the above)

| Product | Where used |
| --- | --- |
| containerd | k3s (and Docker) run containers on containerd |
| etcd | k3s stores cluster state in etcd |
| CoreDNS | k3s ships CoreDNS for in-cluster DNS |
| Flannel | k3d (through k3s) uses Flannel for pod networking |
| runc | containerd runs containers with runc |

## Used but not on the landscape image

| Product | Where used |
| --- | --- |
| k3d | This course: created the local Kubernetes cluster with k3d — no k3d logo appears on the landscape image, so it is listed here but not circled |
| Docker | This course: all app images are built with Docker and imported into the k3d cluster; also used daily at work. There is no Docker product cell on the landscape image (the image has "Docker Swarm" and "Docker Compose" as separate items, and Docker only as a member company), so it is listed here but not circled |

## Not circled / not claimed

Anything else on the image was not used by me and is left uncircled.
Every product in the two tables above was located on the image by
OCR and checked visually against the annotated image — no circle was
placed on a guessed position.
