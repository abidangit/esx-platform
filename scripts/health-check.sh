#!/bin/bash
# Health check and alerting script

set -e

ALERT_EMAIL="ops@esx-platform.com"
THRESHOLD_MEMORY=80  # %
THRESHOLD_DISK=85    # %
THRESHOLD_CPU=75     # %

echo "[$(date)] Running comprehensive health check..."

# Check 1: Services Running
echo "[1] Checking if all services are running..."
SERVICES=("api" "postgres" "redis" "ui" "scraper" "analytics")
for service in "${SERVICES[@]}"; do
  status=$(docker compose ps "$service" --format json 2>/dev/null | jq -r '.[0].State' || echo "missing")
  if [[ "$status" == "running" ]]; then
    echo "✓ $service is running"
  else
    echo "✗ $service is NOT running"
    echo "Alert: $service service is down" | mail -s "ESX Platform Alert" "$ALERT_EMAIL"
  fi
done

# Check 2: API Health
echo ""
echo "[2] Checking API health..."
if curl -s http://localhost:8000/health | jq . > /dev/null 2>&1; then
  echo "✓ API is healthy"
else
  echo "✗ API health check failed"
fi

# Check 3: Database Connection
echo ""
echo "[3] Checking database connection..."
if docker compose exec -T postgres pg_isready -U esx_user > /dev/null 2>&1; then
  echo "✓ Database is accessible"
else
  echo "✗ Database is not accessible"
fi

# Check 4: Memory Usage
echo ""
echo "[4] Checking memory usage..."
MEMORY_USED=$(free | grep Mem | awk '{print int($3/$2 * 100)}')
echo "Memory usage: $MEMORY_USED%"
if [ "$MEMORY_USED" -gt "$THRESHOLD_MEMORY" ]; then
  echo "✗ Memory usage is high (>$THRESHOLD_MEMORY%)"
else
  echo "✓ Memory usage is normal"
fi

# Check 5: Disk Usage
echo ""
echo "[5] Checking disk usage..."
DISK_USED=$(df / | tail -1 | awk '{print int($5)}')
echo "Disk usage: $DISK_USED%"
if [ "$DISK_USED" -gt "$THRESHOLD_DISK" ]; then
  echo "✗ Disk usage is high (>$THRESHOLD_DISK%)"
else
  echo "✓ Disk usage is normal"
fi

# Check 6: CPU Usage
echo ""
echo "[6] Checking CPU usage..."
CPU_USAGE=$(top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print 100 - $1}')
echo "CPU usage: $CPU_USAGE%"

# Check 7: Docker Container Health
echo ""
echo "[7] Checking container health..."
UNHEALTHY=$(docker compose ps --format json | jq '.[] | select(.State != "running") | .Name' | wc -l)
if [ "$UNHEALTHY" -gt 0 ]; then
  echo "✗ $UNHEALTHY container(s) are not running"
else
  echo "✓ All containers are healthy"
fi

# Check 8: Backup Status
echo ""
echo "[8] Checking backup status..."
LATEST_BACKUP=$(ls -t /opt/esx-platform/backups/*.sql.gz 2>/dev/null | head -1)
if [ ! -z "$LATEST_BACKUP" ]; then
  AGE_HOURS=$(( ($(date +%s) - $(stat -f%m "$LATEST_BACKUP")) / 3600 ))
  if [ "$AGE_HOURS" -lt 26 ]; then
    echo "✓ Latest backup is $AGE_HOURS hours old"
  else
    echo "✗ Latest backup is $AGE_HOURS hours old (should be <24h)"
  fi
else
  echo "✗ No backups found"
fi

echo ""
echo "[$(date)] Health check completed"
