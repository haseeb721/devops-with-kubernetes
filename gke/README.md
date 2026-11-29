# GKE manifests (Chapter 4, exercises 3.1–3.2, 3.5)

These manifests are the GKE-ready versions of the course apps. They are
verified locally in the scratch namespace `gke-test` on the k3d cluster
(the local cluster's default StorageClass provisions the PVCs, and a
LoadBalancer Service stays `<pending>` there, so verification uses
port-forward).

## What is GKE-ready here

- `pingpong.yaml`: plain Deployment + Service type **LoadBalancer**.
- `postgres.yaml`: StatefulSet with **no storageClassName** (GKE uses its
  default `standard-rwo`) and the volumeMount uses **subPath: postgres**
  (a fresh GKE persistent disk contains `lost+found` at its root, and
  Postgres initdb refuses a non-empty data directory).
- `log-output.yaml` (3.2): the log-output app with a **dynamic PVC**
  (no storageClassName, no hostPath nodeAffinity) instead of the local
  hostPath PV.

## BLOCKED: the actual GKE deployment

Deploying to a real GKE cluster is **not possible** in this setup: there
is no Google Cloud account and no billing is enabled, and none will be
created (no money is spent on this course). To deploy these manifests to
GKE for real you would need to:

1. Create a GCP project + enable billing, create a GKE cluster
   (`gcloud container clusters create ...`).
2. Push the images to Artifact Registry and update the `image:` fields
   (they currently point at the local `k3d-registry.localhost:5000`).
3. `kubectl apply -f gke/` against the GKE cluster context, and use the
   LoadBalancer's external IP.
