# Build and Push Script for all microservices
#!/bin/bash

set -e

echo "========================================"
echo "ESX Platform - Multi-Service Build"
echo "========================================"
echo ""

REGISTRY=${REGISTRY:-"registry.gitlab.com"}
REPO=${REPO:-"abidangit/esx-platform"}
TAG=${TAG:-"latest"}
COMMIT_SHA=${CI_COMMIT_SHA:-"local"}

echo "Registry: $REGISTRY"
echo "Repository: $REPO"
echo "Tag: $TAG"
echo ""

# Build API
echo "[1/5] Building API service..."
docker build -f Dockerfile.api \
  -t $REGISTRY/$REPO/api:$TAG \
  -t $REGISTRY/$REPO/api:$COMMIT_SHA \
  .
echo "✓ API built successfully"

# Build Scraper
echo "[2/5] Building Scraper service..."
docker build -f Dockerfile.scraper \
  -t $REGISTRY/$REPO/scraper:$TAG \
  -t $REGISTRY/$REPO/scraper:$COMMIT_SHA \
  .
echo "✓ Scraper built successfully"

# Build Analytics
echo "[3/5] Building Analytics service..."
docker build -f Dockerfile.analytics \
  -t $REGISTRY/$REPO/analytics:$TAG \
  -t $REGISTRY/$REPO/analytics:$COMMIT_SHA \
  .
echo "✓ Analytics built successfully"

# Build UI
echo "[4/5] Building UI service..."
docker build -f Dockerfile.ui \
  -t $REGISTRY/$REPO/ui:$TAG \
  -t $REGISTRY/$REPO/ui:$COMMIT_SHA \
  .
echo "✓ UI built successfully"

# Build AI Engine
echo "[5/5] Building AI Engine service..."
docker build -f Dockerfile.ai-engine \
  -t $REGISTRY/$REPO/ai-engine:$TAG \
  -t $REGISTRY/$REPO/ai-engine:$COMMIT_SHA \
  .
echo "✓ AI Engine built successfully"

echo ""
echo "========================================"
echo "All services built successfully!"
echo "========================================"
echo ""
echo "Images created:"
docker images | grep esx-platform
echo ""
echo "To push images, run:"
echo "docker push $REGISTRY/$REPO/api:$TAG"
echo "docker push $REGISTRY/$REPO/scraper:$TAG"
echo "docker push $REGISTRY/$REPO/analytics:$TAG"
echo "docker push $REGISTRY/$REPO/ui:$TAG"
echo "docker push $REGISTRY/$REPO/ai-engine:$TAG"
