# Kubernetes Three-Tier Application

![Kubernetes CI](https://github.com/Ron200618/kubernetes-lab/actions/workflows/ci.yml/badge.svg)

## Project Overview

This project is a hands-on Kubernetes lab designed to develop practical DevOps skills and understand how containerized applications are deployed, managed, and secured in enterprise environments.

The project implements a three-tier application using Nginx, Flask, and PostgreSQL, running in a local Kubernetes cluster created with kind.

It focuses on container orchestration, declarative YAML configuration, service discovery, persistent storage, network security, and automated testing using GitHub Actions.

## Architecture

```mermaid
flowchart TD
    Client["Client - localhost:8080"]
    Client -->|Port Forward| NS

    subgraph Kubernetes["Kubernetes - three-tier-app"]
        NS["Nginx Service :80"]
        N["Nginx - 2 replicas"]
        BS["Backend Service :5000"]
        B["Flask - 2 replicas"]
        DS["Database Service :5432"]
        DB["PostgreSQL - 1 replica"]
        PVC["PersistentVolumeClaim - 1Gi"]

        NS --> N
        N --> BS
        BS --> B
        B --> DS
        DS --> DB
        DB --- PVC
        N -. Blocked by NetworkPolicy .-> DB
    end
```

The application consists of three layers:

- **Frontend:** Nginx serves static content and acts as a reverse proxy.
- **Backend:** Flask processes API requests and communicates with PostgreSQL.
- **Database:** PostgreSQL stores application data using persistent storage.

NetworkPolicies restrict incoming traffic between application layers, following the principle of least privilege.

## Technologies Used

| Technology | Purpose |
|------------|---------|
| Kubernetes | Container orchestration |
| kind | Local Kubernetes cluster |
| Docker | Container image creation |
| Nginx | Web server and reverse proxy |
| Flask | Backend REST API |
| PostgreSQL | Relational database |
| GitHub Actions | Continuous integration and automated testing |
| YAML | Declarative infrastructure configuration |
| Linux / WSL2 | Development environment |
| Git | Version control |

## Implemented Features

### Container Orchestration
- Deployments, Pods and ReplicaSets
- Horizontal scaling
- Automatic container recovery and self-healing
- Rolling updates and rollbacks
- Namespace-based resource organization

### Networking and Security
- ClusterIP Services
- Internal DNS and service discovery
- Nginx reverse proxy
- NetworkPolicies for traffic isolation
- Principle of least privilege
- Secret management

### Configuration and Storage
- ConfigMaps and environment variables
- PersistentVolumeClaims (PVC)
- Automated database initialization
- Data persistence across pod replacements

### Reliability and Resource Management
- Readiness and liveness probes
- CPU and memory requests
- CPU and memory limits

### CI Automation
- Automated Docker image builds
- Temporary Kubernetes cluster creation
- Server-side manifest validation
- Automated application deployment
- Integration testing
- Network isolation testing
- Failure diagnostics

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
├── docs/
│   └── screenshots/
├── .gitignore
└── README.md
```

- `backend/` - Flask application source code and Dockerfile.
- `manifests/` - Kubernetes resource definitions.
- `.github/workflows/` - Automated CI pipeline.
- `docs/screenshots/` - Evidence of implementation and testing.

Sensitive credentials are excluded from version control.

## Installation and Deployment

### Prerequisites

- Docker
- kind
- kubectl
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

### 4. Create the namespace and configure secrets

```bash
kubectl apply -f manifests/namespace.yaml
cp manifests/secret.example.yaml manifests/secret.yaml
```

Replace `CHANGE_ME` in `manifests/secret.yaml` with a secure password.

```bash
kubectl apply -f manifests/secret.yaml
```

### 5. Deploy the application

```bash
kubectl apply -f manifests/configmap.yaml
kubectl apply -f manifests/postgres-init.yaml
kubectl apply -f manifests/nginx-config.yaml
kubectl apply -f manifests/nginx-html.yaml

kubectl apply -f manifests/postgres-pvc.yaml
kubectl apply -f manifests/postgres-deployment.yaml
kubectl apply -f manifests/postgres-service.yaml
kubectl rollout status deployment/postgres -n three-tier-app --timeout=120s

kubectl apply -f manifests/backend-deployment.yaml
kubectl apply -f manifests/backend-service.yaml
kubectl rollout status deployment/backend -n three-tier-app --timeout=120s

kubectl apply -f manifests/nginx-deployment.yaml
kubectl apply -f manifests/nginx-service.yaml
kubectl rollout status deployment/nginx -n three-tier-app --timeout=120s
```

### 6. Apply network security policies

```bash
kubectl apply -f manifests/postgres-networkpolicy.yaml
kubectl apply -f manifests/backend-networkpolicy.yaml
```

NetworkPolicy enforcement requires a compatible CNI.

### 7. Verify the deployment

```bash
kubectl get deployments,pods,services,pvc,networkpolicies -n three-tier-app
```

All five application pods should be running and ready.

### 8. Access the application

```bash
kubectl port-forward service/nginx 8080:80 -n three-tier-app
```

Open the following URLs:

- Frontend: http://localhost:8080/
- REST API: http://localhost:8080/users

### 9. Cleanup

```bash
kind delete cluster --name devops-lab
```

Warning: deleting the cluster also removes its locally stored database data.

## GitHub Actions CI

The project includes an automated CI pipeline that runs on pushes and pull requests targeting the main branch.

### CI Workflow

```mermaid
flowchart TD
    A[Push or Pull Request] --> B[Checkout Repository]
    B --> C[Build Docker Image]
    C --> D[Create kind Cluster]
    D --> E[Load Backend Image]
    E --> F[Create Namespace]
    F --> G[Validate Kubernetes Manifests]
    G --> H[Configure Secrets and ConfigMaps]
    H --> I[Deploy PostgreSQL]
    I --> J[Deploy Flask Backend]
    J --> K[Deploy Nginx]
    K --> L[Apply NetworkPolicies]
    L --> M[Integration Testing]
    M --> N[Network Isolation Testing]
    N --> O[CI Success]
```

### Automated Validation

- Docker image build verification
- Server-side Kubernetes manifest validation
- Deployment readiness verification
- End-to-end application connectivity testing
- Database network isolation testing
- Automatic diagnostic logs on failure

The pipeline creates an isolated Kubernetes environment for each run, ensuring that testing does not depend on the local development environment.

Sensitive credentials are managed through GitHub Actions Secrets, with a randomly generated test password as a fallback.

### Successful CI Execution

![GitHub Actions CI Success](docs/screenshots/19-ci-success.png)

## Troubleshooting

During the development of this project, several configuration
and networking issues were identified and resolved.

| Issue | Root Cause | Solution |
|-------|------------|----------|
| Backend Service routing failure | Incorrect pod selector | Corrected the selector and verified EndpointSlices |
| Nginx returned HTTP 404 | Port forwarding used the wrong namespace | Specified the correct namespace |
| Nginx startup failure | Temporary DNS resolution failure | Investigated container logs and verified CoreDNS recovery |
| Repeated container restarts | Intentionally incorrect liveness probe | Restored the correct health endpoint |
| GitHub Actions workflow failure | Incorrect YAML indentation | Corrected the workflow structure |
| Kubernetes manifest validation failure | Resource requests exceeded limits | Corrected CPU and memory values |

### Troubleshooting Tools

- `kubectl get`
- `kubectl describe`
- `kubectl logs`
- `kubectl exec`
- `kubectl rollout history`
- `kubectl rollout undo`
- `kubectl apply --dry-run=server`

These challenges helped develop practical troubleshooting
skills and a better understanding of Kubernetes networking,
resource management, and declarative configuration.

## Screenshots

### Kubernetes Cluster

![Kubernetes Cluster](docs/screenshots/02-cluster-ready.png)

### Horizontal Scaling

![Horizontal Scaling](docs/screenshots/08-scaling.png)

### Data Persistence

Database records remain available after pod replacement.

![Data Persistence](docs/screenshots/10-data-persistence.png)

### Working Three-Tier Application

![Frontend](docs/screenshots/12-frontend.png)

![REST API](docs/screenshots/11-application-test.png)

### Rolling Update and Rollback

![Rolling Update](docs/screenshots/13-rolling-update.png)

![Rollback](docs/screenshots/15-rollback.png)

### Network Security

NetworkPolicies restrict unauthorized communication between application layers.

![Network Segmentation](docs/screenshots/18-network-segmentation.png)

Additional screenshots are available in the
[documentation directory](docs/screenshots/).

## Lessons Learned

Throughout this project, I developed practical experience
with Kubernetes and container orchestration.

Key learning outcomes:

- Managing Pods, Deployments and ReplicaSets.
- Writing and validating Kubernetes YAML manifests.
- Managing configuration through environment variables,
  ConfigMaps and Secrets.
- Configuring communication between application layers.
- Implementing network security using the principle
  of least privilege.
- Understanding persistent storage and data recovery.
- Troubleshooting deployment and networking issues.
- Automating deployment validation and testing
  with GitHub Actions.

This project helped me understand how Kubernetes can
be used to manage multiple applications and services
in enterprise environments.

## Future Improvements

- [ ] Prometheus for cluster and application monitoring.
- [ ] Grafana for metrics visualization and dashboards.
- [ ] Helm for Kubernetes application packaging.
- [ ] Argo CD for GitOps-based continuous delivery.
- [ ] Horizontal Pod Autoscaling (HPA).
- [ ] Ingress and TLS configuration.


