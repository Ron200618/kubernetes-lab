# Kubernetes Three-Tier Application

![Kubernetes CI](https://github.com/Ron200618/kubernetes-lab/actions/workflows/ci.yml/badge.svg)

A hands-on DevOps project focused on Kubernetes orchestration, Helm-based deployments, containerization, networking, persistent storage, and CI automation.

## Project Overview

This project implements a three-tier application using Nginx, Flask, and PostgreSQL, deployed in a local Kubernetes cluster using kind.

The project was developed to gain practical experience with Kubernetes and understand how containerized applications and services can be managed in enterprise environments.

The project also includes a custom Helm Chart that simplifies application deployment and configuration management.

## Architecture

```mermaid
flowchart TD
    Client[Client]
    Client --> Nginx[Nginx Frontend]

    subgraph Kubernetes Cluster
        Nginx -->|HTTP| Backend[Flask Backend]
        Backend -->|PostgreSQL 5432| DB[PostgreSQL Database]
        DB --> PVC[Persistent Storage]

        Nginx -.->|Blocked| DB
    end
```

### Application Components

- **Nginx:** Serves the frontend and acts as a reverse proxy for backend API requests.
- **Flask:** Provides the REST API and handles application logic.
- **PostgreSQL:** Stores application data using persistent storage.

### Network Security

NetworkPolicies control communication between application layers:

- Nginx can communicate with the Flask backend.
- Flask can communicate with PostgreSQL.
- Direct Nginx-to-PostgreSQL communication is blocked.

The configuration follows the principle of least privilege.

## Technologies Used

| Technology | Purpose |
|---|---|
| Kubernetes | Container orchestration |
| kind | Local Kubernetes cluster |
| Docker | Container image creation |
| Helm | Kubernetes application packaging and deployment |
| Nginx | Web server and reverse proxy |
| Flask | Backend REST API |
| PostgreSQL | Relational database |
| GitHub Actions | Continuous integration and automated testing |
| YAML | Declarative infrastructure configuration |
| Linux / WSL2 | Development environment |
| Git | Version control |

## Implemented Features

### Kubernetes Orchestration

- Deployments, Pods and ReplicaSets
- Horizontal scaling
- Automatic container recovery and self-healing
- Rolling updates and rollbacks
- Namespace-based resource organization
- Kubernetes Services and internal DNS

### Helm

- Custom Helm Chart for the three-tier application
- Reusable YAML templates
- Centralized configuration using `values.yaml`
- Dynamic application configuration
- Helm Install, Upgrade and Rollback
- Resource management through Helm
- Namespace-aware deployments

### Networking and Security

- ClusterIP Services
- Internal DNS and service discovery
- Nginx reverse proxy
- NetworkPolicies for traffic isolation
- Principle of least privilege
- Kubernetes Secrets

### Configuration and Storage

- ConfigMaps and environment variables
- PersistentVolumeClaims (PVC)
- Automated database initialization
- Data persistence across Pod replacements

### Reliability and Resource Management

- Readiness and liveness probes
- CPU and memory requests
- CPU and memory limits
- Deployment scaling and recovery

### CI Automation

- Automated Docker image builds
- Temporary Kubernetes cluster creation
- Helm Chart validation
- Server-side Kubernetes resource validation
- Automated Helm deployment
- Application connectivity testing
- Failure diagnostics and log collection

## Project Structure

```text
kubernetes-lab/
├── .github/
│   └── workflows/
│       └── ci.yml
├── backend/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── manifests/
│   ├── namespace.yaml
│   ├── configmap.yaml
│   ├── secret.example.yaml
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── backend-networkpolicy.yaml
│   ├── nginx-config.yaml
│   ├── nginx-html.yaml
│   ├── nginx-deployment.yaml
│   ├── nginx-service.yaml
│   ├── postgres-deployment.yaml
│   ├── postgres-service.yaml
│   ├── postgres-init.yaml
│   ├── postgres-pvc.yaml
│   └── postgres-networkpolicy.yaml
├── three-tier-app/
│   ├── Chart.yaml
│   ├── values.yaml
│   └── templates/
│       ├── backend-deployment.yaml
│       ├── backend-service.yaml
│       ├── backend-networkpolicy.yaml
│       ├── configmap.yaml
│       ├── nginx-config.yaml
│       ├── nginx-deployment.yaml
│       ├── nginx-html.yaml
│       ├── nginx-service.yaml
│       ├── postgres-deployment.yaml
│       ├── postgres-service.yaml
│       ├── postgres-pvc.yaml
│       ├── postgres-init.yaml
│       └── postgres-networkpolicy.yaml
├── docs/
│   └── screenshots/
├── .gitignore
└── README.md
```

## Installation and Deployment

### Prerequisites

- Docker
- kind
- kubectl
- Helm 4
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Ron200618/kubernetes-lab.git
cd kubernetes-lab
```

### 2. Create a Kubernetes cluster

```bash
kind create cluster --name devops-lab --image kindest/node:v1.37.0
```

### 3. Build and load the backend image

```bash
docker build -t flask-backend:v8 ./backend

kind load docker-image flask-backend:v8 --name devops-lab
```

### 4. Create the namespace

```bash
kubectl create namespace staging
```

### 5. Create Kubernetes Secret

Generate a random password for the PostgreSQL test environment:

```bash
kubectl create secret generic app-secret \
  --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 32)" \
  -n staging
```

The actual password is not stored in the Helm Chart or committed to Git.

### 6. Validate the Helm Chart

```bash
helm lint ./three-tier-app
```

Render the Kubernetes manifests:

```bash
helm template three-tier ./three-tier-app \
  --namespace staging
```

### 7. Deploy using Helm

```bash
helm install three-tier ./three-tier-app \
  --namespace staging \
  --wait \
  --timeout 5m
```

### 8. Verify the deployment

```bash
helm list -n staging

kubectl get deployments,pods,services,pvc,networkpolicies \
  -n staging
```

### 9. Access the application

```bash
kubectl port-forward service/nginx 8080:80 -n staging
```

Open:

- Frontend: http://localhost:8080/
- REST API: http://localhost:8080/users

### 10. Cleanup

```bash
helm uninstall three-tier -n staging
kind delete cluster --name devops-lab
```

Warning: deleting the cluster also removes its locally stored database data.

## Helm Operations

The custom Helm Chart supports application lifecycle management.

### Upgrade

Example: increase backend replicas to four.

```bash
helm upgrade three-tier ./three-tier-app \
  -n staging \
  --reuse-values \
  --set backend.replicaCount=4
```

### Rollback

View deployment history:

```bash
helm history three-tier -n staging
```

Restore a previous revision:

```bash
helm rollback three-tier 1 -n staging
```

Verify the deployment:

```bash
kubectl get deployments -n staging
```

## GitHub Actions CI

The project uses GitHub Actions to automatically validate and deploy the application in a temporary Kubernetes environment.

The workflow runs on pushes and pull requests targeting the `main` branch.

### CI Workflow

```mermaid
flowchart TD
    A[Push or Pull Request] --> B[Checkout Repository]
    B --> C[Build Backend Docker Image]
    C --> D[Create kind Cluster]
    D --> E[Load Backend Image]
    E --> F[Setup Helm]
    F --> G[Lint Helm Chart]
    G --> H[Create Namespace]
    H --> I[Render Helm Templates]
    I --> J[Server-side Validation]
    J --> K[Create Kubernetes Secret]
    K --> L[Helm Install]
    L --> M[Verify Deployments]
    M --> N[Application Connectivity Test]
    N --> O[CI Success]
```

### Automated Validation

- Docker image build verification
- Helm Chart linting
- Helm template rendering
- Server-side Kubernetes resource validation
- Automated Helm deployment
- Deployment readiness verification
- Application connectivity testing
- Failure diagnostics and log collection

Sensitive credentials are managed through GitHub Actions Secrets. A randomly generated test password is used when no repository secret is configured.

## Troubleshooting

During development, several Kubernetes and CI configuration issues were identified and resolved.

| Issue | Solution |
|---|---|
| Backend Service routing failure | Corrected Pod selectors and verified EndpointSlices |
| Nginx startup failure | Investigated DNS resolution and container logs |
| Container restarts | Investigated and corrected liveness probe configuration |
| Network connectivity issues | Inspected Services, DNS and NetworkPolicies |
| GitHub Actions workflow failures | Corrected YAML indentation and workflow configuration |
| Helm template errors | Corrected YAML structure and template expressions |
| Helm deployment configuration | Verified values and template rendering |

### Troubleshooting Tools

- `kubectl get`
- `kubectl describe`
- `kubectl logs`
- `kubectl exec`
- `kubectl rollout history`
- `kubectl rollout undo`
- `kubectl apply --dry-run=server`
- `helm lint`
- `helm template`
- `helm history`
- `helm rollback`

## Screenshots

Screenshots documenting the implementation and testing process are available in the `docs/screenshots/` directory.

### Kubernetes Cluster

![Kubernetes Cluster](docs/screenshots/02-cluster-ready.png)

### Horizontal Scaling

![Horizontal Scaling](docs/screenshots/08-scaling.png)

### Persistent Storage

![Persistent Storage](docs/screenshots/10-data-persistence.png)

### Three-Tier Application

![Frontend](docs/screenshots/12-frontend.png)

![REST API](docs/screenshots/11-application-test.png)

### Rolling Updates and Rollbacks

![Rolling Update](docs/screenshots/13-rolling-update.png)

![Rollback](docs/screenshots/15-rollback.png)

### Network Security

![Network Segmentation](docs/screenshots/18-network-segmentation.png)

### GitHub Actions

![GitHub Actions CI](docs/screenshots/19-ci-success.png)

### Helm Deployment and Management

#### First Helm Release

Successfully deployed Nginx using Helm with two replicas.

![Helm First Release](docs/screenshots/20-helm-first-release.png)

Additional implementation screenshots are available in [docs/screenshots](docs/screenshots/).

## Lessons Learned

Throughout this project, I developed practical experience with Kubernetes and DevOps tools.

Key learning outcomes:

- Managing containerized applications using Kubernetes.
- Creating and maintaining Kubernetes YAML manifests.
- Understanding Kubernetes Services and internal DNS.
- Managing application configuration with ConfigMaps and Secrets.
- Implementing network security using NetworkPolicies.
- Managing persistent storage with PVCs.
- Creating reusable Helm Charts and templates.
- Managing configuration through `values.yaml`.
- Performing Helm installations, upgrades and rollbacks.
- Automating deployments and validation with GitHub Actions.
- Troubleshooting deployment, networking and configuration issues.

This project helped me understand how Kubernetes and Helm can be used to manage multiple applications and services in enterprise environments.

## Future Improvements

- [ ] Prometheus for cluster and application monitoring.
- [ ] Grafana for metrics visualization and dashboards.
- [ ] Argo CD for GitOps-based continuous delivery.
- [ ] Horizontal Pod Autoscaling (HPA).
- [ ] Ingress and TLS configuration.
- [ ] Improved monitoring and alerting.

---

**Project:** Kubernetes Three-Tier Application
**Repository:** https://github.com/Ron200618/kubernetes-lab
**Helm Chart:** `three-tier-app`
**Chart Version:** 1.0.0
**Application Version:** 2.0.0
