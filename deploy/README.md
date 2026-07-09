# ESX Platform Production Deployment Guide

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Kubernetes Deployment](#kubernetes-deployment)
5. [Production Hardening](#production-hardening)
6. [Monitoring & Observability](#monitoring--observability)
7. [Backup & Disaster Recovery](#backup--disaster-recovery)
8. [Security](#security)
9. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements
- **CPU**: 4+ cores
- **RAM**: 16GB minimum (32GB recommended)
- **Storage**: 100GB+ SSD
- **OS**: Oracle Linux 8+, Ubuntu 20.04+, or similar
- **Network**: 100Mbps+ connectivity

### Software Requirements
- Docker 20.10+
- Docker Compose 2.0+
- Kubernetes 1.24+ (for K8s deployment)
- kubectl 1.24+
- Git 2.30+

## Local Development

### Quick Start

```bash
# Clone repository
git clone https://github.com/abidangit/esx-platform.git
cd esx-platform

# Copy environment file
cp .env.example .env

# Start all services
docker compose up -d

# View logs
docker compose logs -f

# Access services
# Dashboard: http://localhost:8501
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
# PgAdmin: http://localhost:5050 (admin@esx.com / admin123)
```

### Development Workflow

```bash
# View service status
docker compose ps

# View logs for specific service
docker compose logs api

# Execute command in service
docker compose exec api python -c "import sys; print(sys.version)"

# Stop services
docker compose down

# Remove volumes (WARNING: deletes data)
docker compose down -v
```

## Docker Deployment

### Oracle Linux Server Setup

```bash
# SSH into server
ssh user@your-oracle-server

# Download and run setup script
wget https://raw.githubusercontent.com/abidangit/esx-platform/main/deploy/ORACLE_LINUX_SETUP.sh
chmod +x ORACLE_LINUX_SETUP.sh
sudo ./ORACLE_LINUX_SETUP.sh
```

### Production Configuration

```bash
# Update environment variables
sudo nano /opt/esx-platform/.env

# Critical production settings:
ENVIRONMENT=production
DEBUG=false
JWT_SECRET_KEY=<generate-secure-key>
DATABASE_PASSWORD=<strong-password>
CHAPA_API_KEY=<production-key>
CHAPA_SECRET_KEY=<production-secret>
```

### Reverse Proxy Setup (Nginx)

```bash
# Install Nginx
sudo dnf install -y nginx

# Copy configuration
sudo cp deploy/nginx.conf /etc/nginx/nginx.conf

# Test configuration
sudo nginx -t

# Start Nginx
sudo systemctl enable --now nginx

# Setup SSL with Let's Encrypt
sudo certbot certonly --standalone -d your-domain.com
```

## Kubernetes Deployment

### Cluster Setup

```bash
# Create cluster (using minikube for testing)
minikube start --cpus=4 --memory=8192

# Or use managed Kubernetes (GKE, EKS, AKS)
# Example: EKS
eksctl create cluster --name esx-platform --region us-east-1 --nodes=3
```

### Deploy to Kubernetes

```bash
# Deploy all resources
bash deploy/k8s-deploy.sh

# Verify deployment
kubectl get pods -n esx-platform
kubectl get svc -n esx-platform
kubectl get ingress -n esx-platform

# Port forward for testing
kubectl port-forward svc/ui-service 8501:8501 -n esx-platform
```

## Production Hardening

### Security Best Practices

1. **Database Security**
   ```bash
   # Enable encryption at rest
   # Configure SSL connections
   # Use strong passwords
   # Regular backups
   ```

2. **API Security**
   - Enable CORS restrictions
   - Implement rate limiting
   - Use API keys and tokens
   - Validate all inputs
   - Log all API calls

3. **Network Security**
   - Configure firewall rules
   - Use VPN for management access
   - Enable DDoS protection
   - Monitor network traffic

4. **Application Security**
   - Keep dependencies updated
   - Run security scanning
   - Implement secret management
   - Use container scanning

### SSL/TLS Configuration

```bash
# Generate self-signed certificate (development only)
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365

# Use Let's Encrypt in production
sudo certbot certonly --standalone -d your-domain.com
```

## Monitoring & Observability

### Start Monitoring Stack

```bash
# Start monitoring services
docker compose -f monitoring/docker-compose.monitoring.yml up -d

# Access dashboards
# Prometheus: http://localhost:9090
# Grafana: http://localhost:3000 (admin/admin)
# Kibana: http://localhost:5601
# Jaeger: http://localhost:16686
```

### Key Metrics to Monitor

- API response time (p50, p95, p99)
- Database query performance
- Redis cache hit rate
- CPU and memory usage
- Network I/O
- Error rates
- Transaction volumes

### Setting Up Alerts

```yaml
# Example alert rule
groups:
  - name: esx_alerts
    rules:
      - alert: HighAPILatency
        expr: histogram_quantile(0.95, api_request_duration_seconds) > 1
        for: 5m
        annotations:
          summary: "High API latency detected"
```

## Backup & Disaster Recovery

### Database Backups

```bash
# Manual backup
docker compose exec postgres pg_dump -U esx_user esx_db > backup.sql

# Automated daily backup (cron)
0 2 * * * /opt/esx-platform/scripts/backup.sh

# Restore from backup
docker compose exec postgres psql -U esx_user esx_db < backup.sql
```

### Backup Strategy
- Daily incremental backups
- Weekly full backups
- Monthly archive to S3
- Test restore procedures monthly
- Keep 30-day backup retention

## Security

### Authentication & Authorization

- JWT token-based authentication
- Role-based access control (RBAC)
- KYC/AML verification
- Multi-factor authentication (2FA)

### Data Protection

- Encryption at rest (database)
- Encryption in transit (TLS/SSL)
- Secret management (HashiCorp Vault)
- PCI DSS compliance for payments

### Compliance

- ECMA Proclamation No. 1248/2021 (Ethiopian)
- GDPR for EU data
- SOC 2 compliance
- Regular security audits

## Troubleshooting

### Common Issues

#### Database Connection Error
```bash
# Check database status
docker compose ps postgres

# View database logs
docker compose logs postgres

# Verify connection string in .env
```

#### High API Latency
```bash
# Check API logs
docker compose logs api

# Monitor resource usage
docker stats

# Scale API instances (Docker Compose)
# Modify docker-compose.yml and redeploy
```

#### Redis Connection Issues
```bash
# Test Redis connection
docker compose exec redis redis-cli ping

# Flush Redis cache
docker compose exec redis redis-cli FLUSHALL
```

## Support & Documentation

- [API Documentation](./API.md)
- [Architecture Overview](./ARCHITECTURE.md)
- [Contributing Guide](./CONTRIBUTING.md)
- [Changelog](./CHANGELOG.md)

---

**Last Updated**: July 2026
**Version**: 1.0.0
**Maintained By**: ESX Platform Team
