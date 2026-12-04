# CI/CD, Docker Security & Kubernetes Deployment Lab

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Multi--Stage-2496ED?logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Manifests-326CE5?logo=kubernetes&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-DevSecOps-2088FF?logo=githubactions&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

An end-to-end **DevSecOps CI/CD & Kubernetes** lab demonstrating a hardened Python microservice with Prometheus metrics, automated unit tests, multi-stage Docker build, **Trivy** container vulnerability scanning, **GHCR** publishing, and production-grade Kubernetes manifests.

```mermaid
flowchart LR
  push["git push (main)"] --> test["Unit Tests\n(unittest)"]
  test --> build["Multi-Stage Docker Build\n(Non-Root · Slim)"]
  build --> trivy["Trivy Vulnerability Scan\n(HIGH / CRITICAL)"]
  trivy --> ghcr["Push Image to GHCR"]
  ghcr --> k8s["Kubernetes Cluster\n(Deployment · HPA · NetworkPolicy)"]
```

## Endpoints

| Path | Description |
| :--- | :--- |
| `GET /healthz` | Liveness probe (`200 OK`) |
| `GET /readyz` | Readiness probe (`200 OK`) |
| `GET /api/status` | Service metadata, version, uptime, and request counter |
| `GET /metrics` | Prometheus-compatible metrics (`app_requests_total`, `app_uptime_seconds`) |

## Quick Start

```bash
# Run unit tests locally
python3 -m unittest discover -s tests -v

# Run locally
python3 app/server.py

# Build and run with Docker
docker build -t ci-cd-k8s-lab:local .
docker run --rm -p 8080:8080 ci-cd-k8s-lab:local

# Deploy to Kubernetes (kind / k3s / minikube / AKS)
kubectl apply -f k8s/
kubectl get pods,svc,hpa,networkpolicy
```

## Security Controls Demonstrated

- **Container hardening:** Non-root user (`UID 10001`), `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`.
- **Supply chain security:** Automated **Trivy** image scan in GitHub Actions before publishing.
- **Zero-trust networking:** Kubernetes `NetworkPolicy` allowing ingress only to port `8080`.

## License

[MIT](./LICENSE)
