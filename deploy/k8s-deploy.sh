#!/bin/bash
# Kubernetes Deployment Script

echo "Deploying ESX Platform to Kubernetes..."

# Create namespace
kubectl create namespace esx-platform --dry-run=client -o yaml | kubectl apply -f -

# Create ConfigMap for environment variables
kubectl create configmap esx-config \
  --from-literal=ENVIRONMENT=production \
  --from-literal=DEBUG=false \
  --from-literal=REDIS_HOST=redis-service \
  --from-literal=DATABASE_HOST=postgres-service \
  --dry-run=client -o yaml | kubectl apply -f - -n esx-platform

# Apply all Kubernetes manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/redis.yaml
kubectl apply -f k8s/api.yaml
kubectl apply -f k8s/scraper.yaml
kubectl apply -f k8s/analytics.yaml
kubectl apply -f k8s/ui.yaml
kubectl apply -f k8s/ingress.yaml

# Wait for deployments
echo "Waiting for deployments to be ready..."
kubectl wait --for=condition=available --timeout=300s \
  deployment/postgres-deployment \
  deployment/redis-deployment \
  deployment/api-deployment \
  deployment/ui-deployment \
  -n esx-platform

echo "Kubernetes deployment completed!"
kubectl get all -n esx-platform
