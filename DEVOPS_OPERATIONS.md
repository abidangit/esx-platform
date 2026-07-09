# ESX Platform - DevOps Operations Manual

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation](#installation)
3. [Daily Operations](#daily-operations)
4. [Incident Response](#incident-response)
5. [Performance Tuning](#performance-tuning)
6. [Disaster Recovery](#disaster-recovery)
7. [Scripts & Tools](#scripts--tools)

---

## System Requirements

### Minimum (Development)
- CPU: 2 cores
- RAM: 8GB
- Storage: 50GB
- Network: 10Mbps

### Recommended (Production)
- CPU: 8+ cores
- RAM: 32GB
- Storage: 500GB SSD
- Network: 100Mbps+

### Enterprise (High Availability)
- CPU: 16+ cores per node
- RAM: 64GB per node
- Storage: 1TB SSD per node (3+ nodes)
- Network: 1Gbps+

---

## Installation

### Automated Setup

```bash
# Download and run setup script
wget -O setup.sh https://raw.githubusercontent.com/abidangit/esx-platform/main/deploy/ORACLE_LINUX_SETUP.sh
chmod +x setup.sh
sudo ./setup.sh
```

### Manual Setup

```bash
# 1. Update system
sudo dnf update -y

# 2. Install Docker
sudo dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
sudo dnf install -y docker-ce docker-ce-cli containerd.io
sudo systemctl enable --now docker

# 3. Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 4. Clone repository
git clone https://github.com/abidangit/esx-platform.git /opt/esx-platform
cd /opt/esx-platform

# 5. Configure environment
cp .env.example .env
sudo nano .env

# 6. Start services
docker compose up -d
```

---

## Daily Operations

### Health Check Script

```bash
#!/bin/bash
# scripts/health-check.sh

echo "=== ESX Platform Health Check ==="
echo "Time: $(date)"
echo ""

# Check service status
echo "[1] Service Status:"
docker compose ps

# Check API
echo ""
echo "[2] API Health:"
curl -s http://localhost:8000/health | jq . || echo "FAILED"

# Check Database
echo ""
echo "[3] Database Status:"
docker compose exec -T postgres pg_isready -U esx_user || echo "FAILED"

# Check Redis
echo ""
echo "[4] Redis Status:"
docker compose exec -T redis redis-cli ping || echo "FAILED"

# Check Disk
echo ""
echo "[5] Disk Usage:"
df -h / | tail -1

# Check Memory
echo ""
echo "[6] Memory Usage:"
free -h | grep Mem

# Check CPU
echo ""
echo "[7] CPU Usage:"
top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print "CPU Usage: " 100 - $1 "%"}'

echo ""
echo "=== End Health Check ==="
```

### Log Rotation

```bash
# Configure logrotate
sudo tee /etc/logrotate.d/esx-platform > /dev/null <<EOF
/var/lib/docker/containers/*/*.log {
  rotate 7
  daily
  compress
  delaycompress
  missingok
}
EOF

sudo logrotate -f /etc/logrotate.d/esx-platform
```

---

## Incident Response

### Database is Down

```bash
# 1. Check status
docker compose ps postgres

# 2. View logs
docker compose logs postgres | tail -50

# 3. Restart
docker compose restart postgres

# 4. Wait for readiness
docker compose exec postgres pg_isready -U esx_user

# 5. Verify data
docker compose exec postgres psql -U esx_user esx_db -c "SELECT COUNT(*) FROM users;"

# 6. If failed, restore from backup
bash scripts/restore-latest.sh
```

### API is Not Responding

```bash
# 1. Check health
curl -v http://localhost:8000/health

# 2. Check logs
docker compose logs api | tail -100

# 3. Check resource usage
docker stats api

# 4. Restart service
docker compose restart api

# 5. If memory issue, increase limits
# Edit docker-compose.yml and set memory limit
# Then: docker compose up -d

# 6. Scale if needed
docker compose up -d --scale api=3
```

### High CPU/Memory Usage

```bash
# 1. Identify high-usage container
docker stats

# 2. Check process inside container
docker top <container-name>

# 3. View logs for errors
docker logs <container-name> | tail -100

# 4. Scale horizontally
docker compose up -d --scale <service>=3

# 5. Or optimize configuration
# Edit .env or docker-compose.yml
# Restart: docker compose up -d
```

### Disk Space Issue

```bash
# 1. Check disk usage
df -h
du -sh /var/lib/docker/*

# 2. Clean old logs
find . -name "*.log" -mtime +30 -delete

# 3. Clean Docker
docker system prune -a --volumes

# 4. Archive old data
bash scripts/archive-old-data.sh

# 5. Expand storage if needed
# Add new volume and mount
```

---

## Performance Tuning

### Database Optimization

```bash
# Connection pooling
# Edit api/main.py and set pool_size
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40
)

# Index optimization
docker compose exec postgres psql -U esx_user esx_db <<EOF
CREATE INDEX CONCURRENTLY idx_fast_queries ON market_ticks(symbol, tick_time DESC);
ANALYZE market_ticks;
EOF

# Query optimization
# Enable slow query log
SET log_min_duration_statement = 1000;  # 1 second

# Find slow queries
SELECT query, calls, mean_exec_time 
FROM pg_stat_statements 
ORDER BY mean_exec_time DESC 
LIMIT 10;
```

### Cache Optimization

```bash
# Monitor Redis
docker compose exec redis redis-cli INFO stats

# Optimize memory
docker compose exec redis redis-cli CONFIG SET maxmemory-policy allkeys-lru

# Monitor key space
docker compose exec redis redis-cli --bigkeys

# Clean cache
docker compose exec redis redis-cli FLUSHDB
```

### Application Tuning

```bash
# Edit docker-compose.yml
services:
  api:
    environment:
      API_WORKERS: 4  # cores * 2 + 1
      API_TIMEOUT: 60
    resources:
      limits:
        cpus: '0.5'
        memory: 512M
      reservations:
        cpus: '0.25'
        memory: 256M
```

---

## Disaster Recovery

### Backup Schedule

```bash
# Daily incremental backup (2 AM)
0 2 * * * /opt/esx-platform/scripts/backup-daily.sh

# Weekly full backup (Sunday 3 AM)
0 3 * * 0 /opt/esx-platform/scripts/backup-full.sh

# Monthly to S3 (1st of month, 4 AM)
0 4 1 * * /opt/esx-platform/scripts/backup-to-s3.sh
```

### Recovery Process

**RTO: 15 minutes, RPO: 1 hour**

```bash
# 1. List available backups
ls -lh backups/

# 2. Restore latest backup
bash scripts/restore-latest.sh

# 3. Verify data integrity
docker compose exec postgres psql -U esx_user esx_db -c \
  "SELECT COUNT(*) as user_count, 
          COUNT(DISTINCT created_at::date) as days 
   FROM users;"

# 4. Verify services
curl http://localhost:8000/health
```

---

## Scripts & Tools

### Available Scripts

```bash
# Backup operations
bash scripts/backup-daily.sh          # Daily backup
bash scripts/backup-full.sh           # Full backup
bash scripts/backup-to-s3.sh         # Upload to S3
bash scripts/restore-latest.sh       # Restore latest backup
bash scripts/restore-point-in-time.sh # Point-in-time restore

# Monitoring
bash scripts/health-check.sh         # Health check
bash scripts/performance-report.sh   # Performance metrics
bash scripts/security-scan.sh        # Security scan

# Deployment
bash deploy/k8s-deploy.sh           # Kubernetes deployment
bash deploy/docker-compose-deploy.sh # Docker deployment
bash scripts/build-all.sh           # Build all images

# Maintenance
bash scripts/cleanup.sh              # Clean old data
bash scripts/optimize-db.sh          # Optimize database
bash scripts/upgrade.sh              # Upgrade services
```

---

## Monitoring Commands

```bash
# Real-time monitoring
docker stats

# View all logs
docker compose logs -f

# View specific service logs
docker compose logs -f api --tail=100

# Export logs
docker compose logs api > api.log

# Check resource limits
docker inspect <container> | jq '.[0].HostConfig.Memory'
```

---

**Version**: 1.0.0  
**Last Updated**: July 2026
