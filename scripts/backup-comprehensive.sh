#!/bin/bash
# Comprehensive backup script with multiple targets

set -e

BACKUP_DIR="/opt/esx-platform/backups"
DB_HOST="postgres"
DB_USER="esx_user"
DB_NAME="esx_db"
DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30

echo "[$(date)] Starting backup process..."

# Create backup directory
mkdir -p "$BACKUP_DIR"

# 1. PostgreSQL Backup
echo "[$(date)] Backing up PostgreSQL database..."
docker compose exec -T postgres pg_dump \
  -U "$DB_USER" "$DB_NAME" | \
  gzip > "$BACKUP_DIR/postgres_$DATE.sql.gz"

# 2. Redis Backup
echo "[$(date)] Backing up Redis..."
docker compose exec -T redis redis-cli BGSAVE
docker compose exec redis cat /data/dump.rdb | \
  gzip > "$BACKUP_DIR/redis_$DATE.rdb.gz"

# 3. Application Data
echo "[$(date)] Backing up application data..."
tar -czf "$BACKUP_DIR/app_data_$DATE.tar.gz" \
  --exclude='*.log' \
  --exclude='__pycache__' \
  /opt/esx-platform/data 2>/dev/null || true

# 4. Configuration
echo "[$(date)] Backing up configuration..."
tar -czf "$BACKUP_DIR/config_$DATE.tar.gz" \
  /opt/esx-platform/.env \
  /opt/esx-platform/docker-compose.yml 2>/dev/null || true

# 5. Upload to S3 (if configured)
if [ ! -z "$S3_BUCKET" ]; then
  echo "[$(date)] Uploading to S3..."
  aws s3 cp "$BACKUP_DIR/postgres_$DATE.sql.gz" \
    "s3://$S3_BUCKET/backups/postgresql/"
  aws s3 cp "$BACKUP_DIR/redis_$DATE.rdb.gz" \
    "s3://$S3_BUCKET/backups/redis/"
fi

# 6. Cleanup old backups
echo "[$(date)] Cleaning up old backups..."
find "$BACKUP_DIR" -name "*.gz" -mtime +$RETENTION_DAYS -delete
find "$BACKUP_DIR" -name "*.tar.gz" -mtime +$RETENTION_DAYS -delete

# 7. Generate report
echo "[$(date)] Generating backup report..."
echo "Backup Date: $DATE" > "$BACKUP_DIR/backup_report_$DATE.txt"
echo "Files:" >> "$BACKUP_DIR/backup_report_$DATE.txt"
ls -lh "$BACKUP_DIR"/*_$DATE.* >> "$BACKUP_DIR/backup_report_$DATE.txt" 2>/dev/null || true
echo "" >> "$BACKUP_DIR/backup_report_$DATE.txt"
echo "Disk Usage:" >> "$BACKUP_DIR/backup_report_$DATE.txt"
du -sh "$BACKUP_DIR" >> "$BACKUP_DIR/backup_report_$DATE.txt"

# 8. Verify backup
echo "[$(date)] Verifying backup integrity..."
if gunzip -t "$BACKUP_DIR/postgres_$DATE.sql.gz" 2>/dev/null; then
  echo "✓ PostgreSQL backup verified"
else
  echo "✗ PostgreSQL backup verification failed"
  exit 1
fi

echo "[$(date)] Backup completed successfully"
echo ""
echo "Backup files:"
ls -lh "$BACKUP_DIR"/*_$DATE.* | awk '{print $9, $5}'
