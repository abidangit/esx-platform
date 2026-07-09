# Production Deployment Scripts for Oracle Linux
#!/bin/bash

set -e

echo "========================================"
echo "ESX Platform - Oracle Linux Setup"
echo "========================================"

# Update system packages
echo "[1/10] Updating system packages..."
sudo dnf update -y

# Install Docker and Docker Compose
echo "[2/10] Installing Docker..."
sudo dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo dnf install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo systemctl enable --now docker
sudo usermod -aG docker $USER

# Install Kubernetes (optional)
echo "[3/10] Installing Kubernetes tools..."
sudo dnf install -y kubectl

# Install Git
echo "[4/10] Installing Git..."
sudo dnf install -y git

# Setup firewall
echo "[5/10] Configuring firewall..."
sudo firewall-cmd --permanent --add-port=8501/tcp  # Streamlit UI
sudo firewall-cmd --permanent --add-port=8000/tcp  # FastAPI
sudo firewall-cmd --permanent --add-port=5432/tcp  # PostgreSQL
sudo firewall-cmd --permanent --add-port=6379/tcp  # Redis
sudo firewall-cmd --permanent --add-port=5050/tcp  # PgAdmin
sudo firewall-cmd --permanent --add-port=80/tcp    # HTTP
sudo firewall-cmd --permanent --add-port=443/tcp   # HTTPS
sudo firewall-cmd --permanent --add-port=30000:32767/tcp  # Kubernetes NodePort
sudo firewall-cmd --reload

# Install SSL Certificate (Let's Encrypt)
echo "[6/10] Installing Certbot for SSL..."
sudo dnf install -y certbot python3-certbot-nginx

# Clone repository
echo "[7/10] Cloning ESX Platform repository..."
cd /opt
sudo git clone https://github.com/abidangit/esx-platform.git
sudo chown -R $USER:$USER esx-platform
cd esx-platform

# Create environment file
echo "[8/10] Creating environment configuration..."
cp .env.example .env

# Start services
echo "[9/10] Starting Docker containers..."
docker compose up -d

# Verify services
echo "[10/10] Verifying services..."
sleep 10
docker compose ps

echo ""
echo "========================================"
echo "ESX Platform Installation Complete!"
echo "========================================"
echo ""
echo "Services:"
echo "  Dashboard:  http://localhost:8501"
echo "  API Docs:   http://localhost:8000/docs"
echo "  PgAdmin:    http://localhost:5050"
echo ""
echo "Next steps:"
echo "  1. Update .env with production credentials"
echo "  2. Configure Nginx reverse proxy"
echo "  3. Setup SSL certificate: certbot certonly --standalone -d your-domain.com"
echo "  4. Enable automated backups"
echo ""
