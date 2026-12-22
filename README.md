# AKS Retail Platform
Commented learning application with React, FastAPI microservices, Redis, Gateway API, HPA, KEDA, PDB, NetworkPolicy, Workload Identity-ready service account and ACR build commands.

## Build using ACR
```bash
az acr build -r <acr> -t retail/frontend:v1 ./frontend
for svc in product-service inventory-service order-service notification-worker; do az acr build -r <acr> -t retail/$svc:v1 ./services/$svc; done
```
Replace `YOUR_ACR.azurecr.io` and placeholders under `k8s/`, then apply the manifests in filename order.

## Test
```bash
kubectl get pods,svc,hpa,pdb -n retail
kubectl port-forward svc/frontend 8080:80 -n retail
kubectl logs deploy/notification-worker -n retail -f
```
Open `http://localhost:8080` after port-forwarding.

> Product, inventory and order storage is intentionally in memory. Multiple replicas do not share it. Replace these repositories with Azure SQL before treating persistence as production-grade.
