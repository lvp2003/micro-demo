# Skyway Flight Booking

A beginner-friendly DevOps prototype with **11 independently containerized application services**: one responsive flight-booking storefront and ten REST API microservices. The frontend supports sample flight search and booking, and includes a Travel Services dashboard for authentication, passenger profiles, inventory, booking history, mock payments, tickets, check-in, notifications, and loyalty points. The services use FastAPI, return JSON, and keep sample state in memory. Payments, authentication, and bookings are demonstrations only; do not use this project for real passengers or payments.

## Architecture

```text
Browser
  |
  | one URL, paths selected by NGINX Ingress
  +-- /                         -> frontend-service :8000
  +-- /api/auth                 -> auth-service :8101
  +-- /api/users                -> user-service :8102
  +-- /api/flights              -> flight-search-service :8103
  +-- /api/inventory            -> inventory-service :8104
  +-- /api/bookings             -> booking-service :8105
  +-- /api/payments             -> payment-service :8106
  +-- /api/tickets              -> ticket-service :8107
  +-- /api/checkin              -> checkin-service :8108
  +-- /api/notifications        -> notification-service :8109
  +-- /api/loyalty              -> loyalty-service :8110
```

| Service | Container port | Example endpoint |
|---|---:|---|
| Frontend | 8000 | `GET /` |
| Authentication | 8101 | `POST /api/auth/login` |
| Passengers | 8102 | `GET /api/users/demo-user` |
| Flight search | 8103 | `GET /api/flights/search?origin=SFO&destination=JFK` |
| Seat inventory | 8104 | `GET /api/inventory/SW101/seats` |
| Booking | 8105 | `POST /api/bookings`, `GET /api/bookings` |
| Mock payment | 8106 | `POST /api/payments` |
| Tickets | 8107 | `POST /api/tickets` |
| Check-in | 8108 | `POST /api/checkin` |
| Notifications | 8109 | `POST /api/notifications` |
| Loyalty | 8110 | `GET /api/loyalty/demo-user/points` |

Each service has its own source folder, `Dockerfile`, dependencies, image, Kubernetes Deployment, and Kubernetes Service. In Kubernetes, only the Ingress controller is exposed; the application Services are internal `ClusterIP` Services. Open the **Services** link in the storefront to use the frontend controls for the API features.

## Prerequisites

- Docker Desktop (or Docker Engine) with Docker Compose.
- A Docker Hub account.
- For Kubernetes deployment: `kubectl`, Helm, and a Kubernetes cluster. The example below uses GKE; K3s, AKS, EKS, and local clusters also work if they support NGINX Ingress.
- PowerShell for the included build/push and smoke-test scripts.

## 1. Run locally with Docker Compose

From the project directory:

```powershell
docker compose up --build -d
docker compose ps
```

Open `http://localhost:8081`. The local NGINX gateway uses the same URL paths as the Kubernetes Ingress. Run the end-to-end route checks:

```powershell
.\scripts\smoke-test.ps1
```

Expected result: the script prints `PASS` for the frontend and all ten API services, followed by `All 11 application services passed...`.

Useful direct checks:

```powershell
curl.exe "http://localhost:8081/api/flights/search?origin=SFO&destination=JFK"
curl.exe "http://localhost:8081/api/inventory/SW101/seats"
docker compose logs -f
```

Stop the local prototype with:

```powershell
docker compose down
```

## 2. Build and push 11 independent images to Docker Hub

Log in interactively. Use a Docker Hub access token if your account requires one; do not put credentials in the source files.

```powershell
docker login --username YOUR_DOCKERHUB_USERNAME
.\scripts\build-push.ps1 -DockerHubUsername YOUR_DOCKERHUB_USERNAME
```

The script builds and pushes tags named `1.0.0`, for example `YOUR_DOCKERHUB_USERNAME/flight-booking-service:1.0.0`. Confirm the 11 repositories/tags appear in Docker Hub before deploying.

To build the namespaced images locally before logging in, add `-BuildOnly`; after logging in, run the command again without that switch to build and push.

When publishing an update, use a new version tag instead of overwriting the old one:

```powershell
.\scripts\build-push.ps1 -DockerHubUsername YOUR_DOCKERHUB_USERNAME -Tag 1.0.1
```

Update the `newTag` values in `k8s/kustomization.yaml` to `1.0.1`, then apply the manifests again. This ensures Kubernetes pulls the updated images.

Set the image namespace in [`k8s/kustomization.yaml`](k8s/kustomization.yaml): replace every `YOUR_DOCKERHUB_USERNAME` with your Docker Hub username. This is what makes Kubernetes pull your images rather than local placeholder names.

## 3. Create a GKE cluster (optional cloud example)

These commands incur Google Cloud charges. Choose a project and region appropriate for you:

```powershell
gcloud auth login
gcloud config set project YOUR_GCP_PROJECT_ID
gcloud services enable container.googleapis.com
gcloud container clusters create flight-demo --region us-central1 --num-nodes 2
gcloud container clusters get-credentials flight-demo --region us-central1
kubectl get nodes
```

For an existing GKE/AKS/EKS/K3s cluster, skip cluster creation and make sure `kubectl config current-context` points to the intended cluster.

## 4. Install NGINX Ingress and deploy

Install the community NGINX Ingress Controller once per cluster:

```powershell
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm repo update
helm upgrade --install ingress-nginx ingress-nginx/ingress-nginx --namespace ingress-nginx --create-namespace
```

After replacing the Docker Hub username in the Kustomize file:

```powershell
kubectl apply -k .\k8s
kubectl get deployments,services,ingress -n flight-booking
kubectl rollout status deployment --all -n flight-booking --timeout=5m
kubectl get pods -n flight-booking
```

Wait for every pod to show `Running` and `1/1` Ready. Get the external address assigned to the controller:

```powershell
kubectl get service ingress-nginx-controller -n ingress-nginx
```

Use the `EXTERNAL-IP` (or cloud hostname) as the one application URL. The cloud load balancer can take a few minutes to provision:

```powershell
$BASE_URL = "http://YOUR_INGRESS_EXTERNAL_IP"
.\scripts\smoke-test.ps1 -BaseUrl $BASE_URL
```

The ingress has no host constraint, so the same address serves the frontend and all service paths. Add DNS and TLS before exposing anything beyond a demo.

## 5. Example API calls through the single URL

```powershell
$BASE_URL = "http://YOUR_INGRESS_EXTERNAL_IP"
curl.exe "$BASE_URL/api/flights/search?origin=SFO&destination=JFK"
curl.exe "$BASE_URL/api/inventory/SW101/seats"
curl.exe -X POST "$BASE_URL/api/bookings" `
  -H "Content-Type: application/json" `
  -d '{\"user_id\":\"demo-user\",\"flight_id\":\"SW101\",\"passenger_name\":\"Demo Passenger\"}'
```

FastAPI's interactive API documentation is also available on each service inside the cluster at `/docs`; the public paths are intentionally kept to the sample API routes.

## Project layout

```text
frontend-service/            # web UI and frontend API
auth-service/                # demo login/token response
user-service/                # passenger sample records
flight-search-service/       # sample flight search
inventory-service/           # sample seat counts
booking-service/             # create/read in-memory bookings
payment-service/             # mock payment authorization
ticket-service/               # issue/read sample tickets
checkin-service/              # sample check-in
notification-service/         # queue sample notifications
loyalty-service/              # sample points balance
nginx/default.conf            # local one-URL path router
k8s/                          # per-service Deployments and Services + Ingress
scripts/                      # Docker Hub and smoke-test helpers
compose.yaml                  # local 11-service runtime
```

## Prototype limitations

- All sample data is in process memory; it resets on container restart and is not shared across replicas.
- Services demonstrate independent endpoints and routing; they do not implement a distributed transaction or robust inter-service workflow.
- Login tokens are illustrative and are not validated by other services. Payment responses are simulated.
- No production authentication, secrets management, database, TLS, rate limiting, or persistent storage is configured.
- The frontend and APIs are publicly reachable through the ingress by design for this project demo. Apply access controls before using it on a public cluster.
