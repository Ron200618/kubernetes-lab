# Kubernetes Three-Tier Application

![Kubernetes CI](https://github.com/Ron200618/kubernetes-lab/actions/workflows/ci.yml/badge.svg)

A hands-on DevOps project focused on Kubernetes orchestration, Helm-based deployments, containerization, networking, persistent storage, monitoring, and CI automation.

## Project Overview

This project implements a three-tier application using Nginx, Flask, and PostgreSQL, deployed in a local Kubernetes cluster using kind.

The project was developed to gain practical experience with Kubernetes and understand how containerized applications and services can be deployed, managed, monitored, and secured.

The project includes a custom Helm Chart for application deployment and configuration management, a GitHub Actions CI pipeline, and a monitoring stack based on Prometheus and Grafana.

## Architecture

```mermaid
flowchart TD
    Client[Client]
    Client --> Nginx[Nginx Frontend]

    subgraph Kubernetes Cluster
        Nginx -->|HTTP| Backend[Flask Backend]
        Backend -->|PostgreSQL 5432| DB[PostgreSQL Database]
        DB --> PVC[Persistent Storage]

        Nginx -.->|Blocked by NetworkPolicy| DB
    end

    subgraph Monitoring
        Prometheus --> Grafana
        Prometheus --> Alertmanager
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
| Prometheus | Metrics collection and storage |
| Grafana | Monitoring dashboards and visualization |
| Alertmanager | Alert management |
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
- Namespace-aware deployments
- Helm-based deployment automation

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
- Persistent storage for Prometheus and Grafana

### Reliability and Resource Management

- Readiness and liveness probes
- CPU and memory requests
- CPU and memory limits
- Deployment scaling and recovery
- Resource usage monitoring

### CI Automation

- Automated Docker image builds
- Temporary Kubernetes cluster creation
- Helm Chart validation
- Server-side Kubernetes resource validation
- Automated Helm deployment
- Application connectivity testing
- Failure diagnostics and log collection

### Monitoring and Observability

- Prometheus metrics collection
- Grafana dashboards
- CPU and memory monitoring
- Kubernetes Pod and Deployment monitoring
- Network traffic monitoring
- PromQL queries
- Custom PrometheusRule resources
- Backend availability alerting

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
├── monitoring/
│   ├── values.yaml
│   ├── prometheus-rules.yaml
│   └── dashboards/
│       └── three-tier-monitoring.json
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
- Helm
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

Warning: deleting the cluster also removes its locally stored database and monitoring data.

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

![GitHub Actions CI](docs/screenshots/19-ci-success.png)

## Monitoring and Observability

The project uses Prometheus and Grafana to monitor Kubernetes infrastructure and application-level metrics.

### Monitoring Stack

The `kube-prometheus-stack` Helm chart is used to deploy the monitoring infrastructure in a separate `monitoring` namespace.

Components:

- **Prometheus:** Collects and stores Kubernetes and application metrics.
- **Grafana:** Provides dashboards and metric visualization.
- **Alertmanager:** Handles alerts generated by Prometheus.
- **Node Exporter:** Collects node-level system metrics.
- **Kube State Metrics:** Exposes Kubernetes resource states and metadata.
- **Prometheus Operator:** Manages Prometheus-related Kubernetes resources.

### Persistent Storage

Persistent storage is configured using Kubernetes PersistentVolumeClaims.

| Component | Storage |
|---|---:|
| Prometheus | 5Gi |
| Grafana | 1Gi |

Prometheus metrics retention is configured for seven days with a 4GB retention size limit.

### Kubernetes Monitoring Dashboard

A custom Grafana dashboard was created to monitor the Kubernetes workloads running in the `staging` namespace.

The dashboard includes:

- Healthy monitoring targets
- Failed monitoring targets
- CPU usage by container
- Memory usage by Pod
- Running Pods
- Container restarts

![Kubernetes Monitoring Dashboard](docs/screenshots/29-grafana-compute-resources.png)

#### Application Load Testing

A controlled load test was performed by sending 300 HTTP requests to the Flask API through Nginx.

Grafana was used to observe CPU utilization changes during the test.

![Application Load Test](docs/screenshots/30-grafana-load-test.png)

#### Network Monitoring

Network traffic and dropped packets are monitored across Kubernetes workloads.

![Network Monitoring](docs/screenshots/31-grafana-networking.png)

The dashboard configuration is stored in:

`monitoring/dashboards/three-tier-monitoring.json`

### Flask Application Metrics

Custom Prometheus metrics were integrated into the Flask backend using the `prometheus-client` Python library.

The application exposes metrics through a dedicated `/metrics` HTTP endpoint.

#### Implemented Metrics

| Metric | Type | Description |
|---|---|---|
| `http_requests_total` | Counter | Total HTTP requests, grouped by method, endpoint and status code |
| `http_request_duration_seconds` | Histogram | HTTP request processing duration |
| Python process metrics | Gauge / Counter | Python runtime and process resource information |

Flask request lifecycle hooks (`before_request` and `after_request`) are used to measure request duration and count completed requests.

#### Prometheus Integration

A Kubernetes `ServiceMonitor` was configured to discover the backend Service and scrape its metrics endpoint.

Configuration:

| Setting | Value |
|---|---|
| Namespace | monitoring |
| Target namespace | staging |
| Service | backend |
| Service port | http |
| Metrics endpoint | `/metrics` |
| Scrape interval | 15 seconds |

A NetworkPolicy allows the Prometheus Pod in the monitoring namespace to access the Flask backend on port 5000 while preserving the existing Nginx access rule.

Both backend replicas were successfully discovered by Prometheus and reported as `UP`.

![Flask Prometheus Targets](docs/screenshots/32-flask-prometheus-targets.png)

#### HTTP Request Monitoring

Prometheus uses `rate()` to calculate HTTP request rates from the application Counter.

![Flask HTTP Load Test](docs/screenshots/33-flask-http-load-test.png)

#### Response Time Monitoring

The Histogram metric is used with `histogram_quantile()` to calculate the 95th percentile (p95) HTTP response time.

![Flask p95 Response Time](docs/screenshots/34-flask-p95-latency.png)

#### Flask Application Dashboard

A separate Grafana dashboard was created to monitor application-level metrics.

The dashboard contains four panels:

1. HTTP Requests per Second
2. HTTP 5xx Errors per Second
3. HTTP p95 Response Time
4. Total HTTP Requests

![Flask Application Monitoring](docs/screenshots/35-flask-dashboard-overview.png)

![Total HTTP Requests](docs/screenshots/36-flask-total-http-requests.png)

The dashboard configuration is stored in:

`monitoring/dashboards/flask-application-monitoring.json`

### PromQL Queries

The following PromQL queries were used to analyze Kubernetes and application metrics.

#### Healthy Monitoring Targets

```promql
count(up == 1)
```

Counts successfully scraped monitoring targets.

#### Failed Monitoring Targets

```promql
count(up == 0) or vector(0)
```

Counts monitoring targets that cannot be scraped.

#### Application HTTP Request Rate

```promql
sum(
  rate(http_requests_total{
    namespace="staging",
    exported_endpoint!="/metrics"
  }[5m])
)
```

Calculates application HTTP requests per second across backend replicas.

#### HTTP 5xx Error Rate

```promql
sum(
  rate(http_requests_total{
    namespace="staging",
    status=~"5..",
    exported_endpoint!="/metrics"
  }[5m])
) or vector(0)
```

Measures the rate of HTTP server errors.

#### HTTP p95 Response Time

```promql
histogram_quantile(
  0.95,
  sum by (le) (
    rate(http_request_duration_seconds_bucket{
      namespace="staging"
    }[5m])
  )
)
```

Calculates the 95th percentile HTTP request duration.

#### Memory Usage by Pod

```promql
sum by (pod) (
  container_memory_working_set_bytes{
    namespace="staging",
    container!="",
    container!="POD"
  }
)
```

Aggregates container memory usage by Pod.

#### Running Pods

```promql
sum(
  kube_pod_status_phase{
    namespace="staging",
    phase="Running"
  }
)
```

Counts Pods in the Running phase.

### Alerting

Custom alerting rules are defined using Kubernetes `PrometheusRule` resources.

#### BackendDown Alert

A custom alert named `BackendDown` was created to detect when the Flask backend has no available replicas.

| Parameter | Value |
|---|---|
| Alert name | BackendDown |
| Namespace | staging |
| Severity | critical |
| Evaluation period | 2 minutes |

The alert was tested by temporarily scaling the backend Deployment to zero replicas.

The complete alert lifecycle was successfully verified:

`INACTIVE → PENDING → FIRING → INACTIVE`

After testing, the backend was restored to two available replicas.

The alert configuration is stored in:

`monitoring/prometheus-rules.yaml`

Alertmanager is deployed and receives Prometheus alerts. External notification channels such as email or Slack have not yet been configured.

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
| Prometheus targets unavailable | Investigated system component metrics endpoint configuration |
| Grafana connection errors | Checked Grafana Pod status and restored port forwarding |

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

### Helm Deployment and Management

![Helm First Release](docs/screenshots/20-helm-first-release.png)

![Helm Upgrade](docs/screenshots/26-helm-custom-chart-upgrade.png)

![Helm Rollback](docs/screenshots/27-helm-custom-chart-rollback.png)

### Monitoring and Alerting

![Grafana Compute Resources](docs/screenshots/29-grafana-compute-resources.png)

![Grafana Load Test](docs/screenshots/30-grafana-load-test.png)

![Grafana Network Monitoring](docs/screenshots/31-grafana-networking.png)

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
- Monitoring Kubernetes workloads using Prometheus and Grafana.
- Writing PromQL queries to analyze system metrics.
- Creating and testing custom Prometheus alerting rules.
- Automating deployments and validation with GitHub Actions.
- Troubleshooting deployment, networking and monitoring issues.
- Integrating custom Prometheus metrics into Flask applications.
- Monitoring HTTP request rates and response times.
- Configuring ServiceMonitors and NetworkPolicies.
- Creating and testing custom Prometheus alerting rules.


This project helped me understand how Kubernetes and Helm can be used to manage, monitor and secure containerized applications in enterprise environments.

## Future Improvements

- [ ] Argo CD for GitOps-based continuous delivery.
- [ ] Horizontal Pod Autoscaling (HPA).
- [ ] Ingress and TLS configuration.
- [ ] External Alertmanager notifications.
- [ ] Improved monitoring and alerting.
- [ ] Automated load testing.

---

**Project:** Kubernetes Three-Tier Application
**Repository:** https://github.com/Ron200618/kubernetes-lab
**Helm Chart:** `three-tier-app`
**Chart Version:** 1.0.0
**Application Version:** 2.0.0
