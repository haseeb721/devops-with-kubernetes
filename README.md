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
