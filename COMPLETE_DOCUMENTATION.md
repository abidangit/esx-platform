# ESX Platform - Complete Documentation

## Table of Contents
1. [Quick Start](#quick-start)
2. [Architecture](#architecture)
3. [Deployment Guides](#deployment-guides)
4. [Configuration](#configuration)
5. [Operations](#operations)
6. [Monitoring](#monitoring)
7. [Troubleshooting](#troubleshooting)
8. [Security](#security)
9. [CI/CD](#cicd)
10. [Backup & Recovery](#backup--recovery)

---

## Quick Start

### Local Development (5 minutes)

```bash
# Clone and setup
git clone https://github.com/abidangit/esx-platform.git
cd esx-platform
cp .env.example .env

# Start all services
docker compose up -d

# Access services
echo "Dashboard: http://localhost:8501"
echo "API Docs: http://localhost:8000/docs"
echo "Prometheus: http://localhost:9090"
echo "Grafana: http://localhost:3000"
```

### Docker Deployment (15 minutes)

```bash
# On your server
wget https://raw.githubusercontent.com/abidangit/esx-platform/main/deploy/ORACLE_LINUX_SETUP.sh
chmod +x ORACLE_LINUX_SETUP.sh
sudo ./ORACLE_LINUX_SETUP.sh
```

### Kubernetes Deployment (30 minutes)

```bash
# Deploy to K8s cluster
bash deploy/k8s-deploy.sh

# Verify
kubectl get all -n esx-platform
```

---

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────────┐
│                        Load Balancer (Nginx)                    │
└──────────┬──────────────────────────────────────────────────────┘
           │
     ┌─────┴─────┬─────────────┬──────────────┐
     │           │             │              │
┌────▼──┐  ┌────▼──┐  ┌──────▼──┐  ┌────────▼───┐
│  UI   │  │  UI   │  │   API   │  │  Analytics │
│ (8501)│  │ (8502)│  │ (8000)  │  │ Dashboard  │
└────┬──┘  └────┬──┘  └──────┬──┘  └────────┬───┘
     │          │            │              │
     └──────────┼────────────┼──────────────┘
                │            │
        ┌───────▼────────────▼────────┐
        │  Shared Services            │
        ├─────────────────────────────┤
        │ • PostgreSQL (Database)     │
        │ • Redis (Cache)             │
        │ • Elasticsearch (Logging)   │
        │ • Prometheus (Metrics)      │
        └─────┬───────────┬───────────┘
              │           │
        ┌─────▼──┐  ┌──────▼──┐
        │ Scraper│  │AI Engine │
        │        │  │ (ML/NLP) │
        └────────┘  └──────────┘
```

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|----------|
| **Backend** | FastAPI (Python 3.10) | REST API, Authentication |
| **Frontend** | Streamlit | Real-time Dashboard |
| **Database** | PostgreSQL 14 | Primary data store |
| **Cache** | Redis 7 | Session/Cache layer |
| **Message Queue** | N/A | Future: RabbitMQ/Kafka |
| **Scraper** | BeautifulSoup, Selenium | Market data collection |
| **Analytics** | Pandas, NumPy, scikit-learn | Technical analysis |
| **AI/ML** | TensorFlow, VADER | Decision engine |
| **Logging** | Elasticsearch, Kibana | Centralized logging |
| **Metrics** | Prometheus, Grafana | Monitoring |
| **Tracing** | Jaeger | Distributed tracing |
| **Orchestration** | Docker/Kubernetes | Container management |
| **CI/CD** | GitLab CI | Automated deployment |

---

## Deployment Guides

### 1. Docker Compose (Development/Staging)

**Pros:**
- Single host deployment
- Easy local testing
- Low resource requirements
- Simple management

**When to use:**
- Development environments
- Small staging setups
- Demo deployments
- Testing

```bash
# Start services
docker compose up -d

# Monitor
docker compose logs -f

# Scale API (manual)
docker compose up -d --scale api=3

# Stop all
docker compose down
```

### 2. Docker on Single Server (Production-lite)

**Pros:**
- Production-ready single deployment
- Nginx load balancing
- SSL/TLS support
- Automated backups

**When to use:**
- Small production deployments
- Budget-constrained environments
- Proof of concept deployments

```bash
# Run setup script
sudo bash /opt/esx-platform/deploy/ORACLE_LINUX_SETUP.sh

# Configure environment
sudo nano /opt/esx-platform/.env

# Start services
cd /opt/esx-platform
docker compose -f docker-compose.microservices.yml up -d

# Setup SSL
sudo certbot certonly --standalone -d your-domain.com

# Restart with SSL
sudo systemctl restart nginx
```

### 3. Kubernetes (Enterprise Production)

**Pros:**
- High availability
- Auto-scaling
- Self-healing
- Declarative management
- Multi-cluster support

**When to use:**
- Production deployments
- Multi-region deployments
- High-traffic systems
- Enterprise environments

```bash
# Deploy to existing cluster
kubectl create namespace esx-platform
bash deploy/k8s-deploy.sh

# Monitor deployment
kubectl get all -n esx-platform
kubectl logs -f deployment/api-deployment -n esx-platform

# Scale replicas
kubectl scale deployment api-deployment --replicas=5 -n esx-platform

# Update image
kubectl set image deployment/api-deployment api=registry.io/api:v2 -n esx-platform
```

---

## Configuration

### Environment Variables

```bash
# .env file

# Application
ENVIRONMENT=production          # development, staging, production
DEBUG=false                     # Enable/disable debug mode
LOG_LEVEL=INFO                  # DEBUG, INFO, WARNING, ERROR

# Database
DATABASE_HOST=postgres
DATABASE_PORT=5432
DATABASE_NAME=esx_db
DATABASE_USER=esx_user
DATABASE_PASSWORD=<strong-password>

# Redis
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0

# API
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# JWT
JWT_SECRET_KEY=<generate-with>: openssl rand -hex 32
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Payment Gateway (Chapa)
CHAPA_API_KEY=<your-chapa-api-key>
CHAPA_SECRET_KEY=<your-chapa-secret>

# Market Data
ESX_BASE_URL=https://www.esx.com.et
SCRAPER_INTERVAL=900            # 15 minutes

# Email (for notifications)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=<your-email>
SMTP_PASSWORD=<your-password>
SMTP_FROM=noreply@esx-platform.com

# Monitoring
PROMETHEUS_ENABLED=true
JAEGER_ENABLED=true
JAEGER_AGENT_HOST=jaeger
JAEGER_AGENT_PORT=6831
```

### SSL/TLS Configuration

```bash
# Generate self-signed certificate (development)
openssl req -x509 -newkey rsa:4096 \
  -keyout certs/key.pem \
  -out certs/cert.pem \
  -days 365 -nodes

# Let's Encrypt (production)
sudo certbot certonly --standalone \
  -d esx-platform.com \
  -d api.esx-platform.com

# Copy to nginx
sudo cp /etc/letsencrypt/live/esx-platform.com/* /opt/esx-platform/certs/
```

---

## Operations

### Daily Operations

#### Monitoring Checklist

```bash
#!/bin/bash
# daily-check.sh

echo "[$(date)] Starting daily checks..."

# Check service status
echo "1. Checking service status..."
docker compose ps

# Check disk usage
echo "2. Checking disk usage..."
df -h /

# Check database
echo "3. Checking database..."
docker compose exec postgres pg_isready

# Check API
echo "4. Checking API health..."
curl -s http://localhost:8000/health | jq .

# Check Redis
echo "5. Checking Redis..."
docker compose exec redis redis-cli ping

# Check backups
echo "6. Checking backups..."
ls -lh backups/ | tail -5

echo "Daily checks completed!"
```

#### Service Management

```bash
# View logs
docker compose logs -f api
docker compose logs -f --tail=100 scraper

# Restart service
docker compose restart api

# Restart all
docker compose restart

# View resource usage
docker stats

# Execute command in container
docker compose exec api python -c "import sys; print(sys.version)"
```

### Scaling

#### Docker Compose

```bash
# Scale API to 3 replicas
docker compose up -d --scale api=3

# View replicas
docker compose ps

# Update load balancer
# Edit deploy/nginx-lb.conf with new upstream servers
sudo docker compose exec load-balancer nginx -s reload
```

#### Kubernetes

```bash
# Auto-scaling (HPA already configured)
kubectl get hpa -n esx-platform

# Manual scaling
kubectl scale deployment api-deployment --replicas=5 -n esx-platform

# Monitor scaling
kubectl watch pods -n esx-platform
```

### Database Management

#### Backup

```bash
# Manual backup
docker compose exec postgres pg_dump \
  -U esx_user esx_db > backup_$(date +%Y%m%d).sql

# Gzip backup
gzip backup_$(date +%Y%m%d).sql

# Automated daily backup
0 2 * * * docker compose exec postgres pg_dump -U esx_user esx_db | gzip > /backups/esx_$(date +\%Y\%m\%d).sql.gz
```

#### Restore

```bash
# Restore from backup
gunzip backup_20260709.sql.gz
docker compose exec postgres psql -U esx_user esx_db < backup_20260709.sql

# Verify restore
docker compose exec postgres psql -U esx_user esx_db -c "SELECT COUNT(*) FROM users;"
```

#### Maintenance

```bash
# Vacuum and analyze (monthly)
docker compose exec postgres psql -U esx_user esx_db -c "VACUUM ANALYZE;"

# Reindex (if performance degrades)
docker compose exec postgres psql -U esx_user esx_db -c "REINDEX DATABASE esx_db;"
```

---

## Monitoring

### Prometheus Queries

```promql
# API Response Time (p95)
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Request Rate
rate(http_requests_total[5m])

# Error Rate
rate(http_requests_total{status=~"5.."}[5m])

# API Availability
100 * (1 - (rate(http_requests_total{status=~"5.."}[5m]) / rate(http_requests_total[5m])))

# Database Connection Pool
postgres_connections

# Redis Memory Usage
redis_memory_used_bytes
```

### Grafana Dashboards

**Pre-configured dashboards:**
1. **System Overview** - CPU, Memory, Disk, Network
2. **API Performance** - Response times, throughput, errors
3. **Database Metrics** - Connections, queries, cache hit rate
4. **Business Metrics** - Orders, trades, users
5. **Error Tracking** - Error rates, stack traces

### Alerts

```yaml
groups:
  - name: esx_alerts
    interval: 30s
    rules:
      - alert: HighAPILatency
        expr: histogram_quantile(0.95, http_request_duration_seconds) > 1
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "API latency is high"

      - alert: DatabaseDown
        expr: up{job="postgres"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "PostgreSQL is down"

      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "Error rate above 5%"
```

---

## Troubleshooting

### Common Issues

#### 1. Database Connection Failed

```bash
# Check if PostgreSQL is running
docker compose ps postgres

# View logs
docker compose logs postgres

# Verify connection string
echo $DATABASE_URL

# Test connection
docker compose exec postgres psql -U esx_user -c "SELECT 1"

# Reset database
docker compose down -v
docker compose up -d postgres
```

#### 2. High API Latency

```bash
# Check resource usage
docker stats api

# Check database queries
docker compose exec postgres psql -U esx_user -d esx_db -c "
SELECT query, calls, mean_exec_time 
FROM pg_stat_statements 
ORDER BY mean_exec_time DESC 
LIMIT 10;
"

# Check slow logs
docker compose logs api | grep "Slow query"

# Scale up API replicas
docker compose up -d --scale api=5
```

#### 3. Redis Memory Issues

```bash
# Check Redis memory
docker compose exec redis redis-cli INFO memory

# Get top keys
docker compose exec redis redis-cli --bigkeys

# Clear cache
docker compose exec redis redis-cli FLUSHALL

# Monitor Redis
docker compose exec redis redis-cli MONITOR
```

#### 4. Disk Space Full

```bash
# Check disk usage
df -h

# Find large files
du -sh /* | sort -rh | head -10

# Clean old logs
find . -name "*.log" -mtime +30 -delete

# Clean Docker
docker system prune -a
```

#### 5. Service Won't Start

```bash
# Check logs
docker compose logs <service-name>

# Check port conflicts
lsof -i :8000
lsof -i :5432
lsof -i :6379

# Remove and recreate container
docker compose rm -f <service-name>
docker compose up -d <service-name>
```

---

## Security

### Security Checklist

- [ ] Change default passwords
- [ ] Enable SSL/TLS
- [ ] Configure firewall rules
- [ ] Enable authentication
- [ ] Configure CORS properly
- [ ] Enable rate limiting
- [ ] Setup security scanning
- [ ] Enable audit logging
- [ ] Configure backup encryption
- [ ] Regular security updates
- [ ] Implement WAF
- [ ] Enable DDoS protection
- [ ] Configure VPN access
- [ ] Regular penetration testing
- [ ] Security incident response plan

### SSL/TLS Setup

```bash
# Generate strong certificate
openssl req -x509 -newkey rsa:4096 \
  -keyout key.pem -out cert.pem \
  -days 365 -nodes \
  -subj "/C=ET/ST=AA/L=Addis Ababa/O=ESX/CN=esx-platform.com"

# Verify certificate
openssl x509 -in cert.pem -text -noout

# Test SSL
openssl s_client -connect esx-platform.com:443
```

### Firewall Rules

```bash
# Allow HTTP/HTTPS
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https

# Allow specific ports
sudo firewall-cmd --permanent --add-port=8000/tcp  # API
sudo firewall-cmd --permanent --add-port=8501/tcp  # UI
sudo firewall-cmd --permanent --add-port=9090/tcp  # Prometheus
sudo firewall-cmd --permanent --add-port=3000/tcp  # Grafana

# Restrict database access
sudo firewall-cmd --permanent --add-rich-rule='rule family="ipv4" source address="10.0.0.0/8" port protocol="tcp" port="5432" accept'

# Apply changes
sudo firewall-cmd --reload
```

---

## CI/CD

### GitLab Pipeline

```bash
# Push code to trigger pipeline
git push origin main

# View pipeline
# GitLab UI -> CI/CD -> Pipelines

# Manual deployment
# GitLab UI -> CI/CD -> Pipelines -> Deploy button
```

### Build Process

```bash
# Local build and test
bash scripts/build-all.sh

# Run tests
docker compose run api pytest

# Push to registry
docker push registry.gitlab.com/abidangit/esx-platform/api:latest
```

---

## Backup & Recovery

### Automated Backup Strategy

```bash
# Daily backup (cron job)
0 2 * * * /opt/esx-platform/scripts/backup-daily.sh

# Weekly full backup
0 3 * * 0 /opt/esx-platform/scripts/backup-full.sh

# Monthly archive
0 4 1 * * /opt/esx-platform/scripts/backup-archive.sh
```

### Recovery Procedures

**Recovery Time Objective (RTO):** 15 minutes
**Recovery Point Objective (RPO):** 1 hour

```bash
# Quick recovery (latest backup)
bash scripts/restore-latest.sh

# Point-in-time recovery
bash scripts/restore-point-in-time.sh --timestamp "2026-07-09 12:00:00"

# Full recovery from S3
bash scripts/restore-from-s3.sh --backup-date 20260709
```

---

## Support & Contact

- **Documentation**: https://github.com/abidangit/esx-platform/wiki
- **Issues**: https://github.com/abidangit/esx-platform/issues
- **Email**: support@esx-platform.com
- **Slack**: #esx-platform-support

---

**Last Updated**: July 2026  
**Version**: 1.0.0  
**Maintainer**: ESX Platform DevOps Team
