#!/usr/bin/env bash
# Collect source/configuration from the known EC2 deployment into this repository.
# Run from the repository root on the EC2 instance:
#   sudo bash scripts/collect_project_from_ec2.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP="/opt/expense-manager"

mkdir -p "$ROOT/application" "$ROOT/monitoring" "$ROOT/infrastructure"

echo "[1/5] Collecting Flask source (excluding runtime/secrets/database)..."
if [[ -d "$APP/app" ]]; then
  mkdir -p "$ROOT/application/app"
  rsync -a --delete \
    --exclude='__pycache__/' --exclude='*.pyc' \
    --exclude='instance/' --exclude='*.db' --exclude='*.sqlite*' \
    --exclude='.env' --exclude='*.pem' --exclude='*.key' \
    "$APP/app/" "$ROOT/application/app/"
fi
for f in requirements.txt wsgi.py; do
  [[ ! -f "$APP/$f" ]] || cp "$APP/$f" "$ROOT/application/"
done

echo "[2/5] Collecting sanitized service and Nginx templates..."
if [[ -f /etc/systemd/system/expense-manager.service ]]; then
  cp /etc/systemd/system/expense-manager.service "$ROOT/infrastructure/expense-manager.service.example"
fi
if [[ -f /etc/nginx/conf.d/expense-manager.conf ]]; then
  sed -E \
    -e 's/13\.61\.123\.250/<YOUR_PUBLIC_IP_OR_DOMAIN>/g' \
    -e 's#/etc/letsencrypt/live/[^/]+/fullchain\.pem#/path/to/fullchain.pem#g' \
    -e 's#/etc/letsencrypt/live/[^/]+/privkey\.pem#/path/to/privkey.pem#g' \
    /etc/nginx/conf.d/expense-manager.conf \
    > "$ROOT/infrastructure/expense-manager.nginx.example"
fi

echo "[3/5] Collecting Prometheus configuration (review before publishing)..."
if [[ -d /etc/prometheus ]]; then
  mkdir -p "$ROOT/monitoring/prometheus"
  find /etc/prometheus -maxdepth 1 -type f \
    \( -name '*.yml' -o -name '*.yaml' \) \
    -exec cp {} "$ROOT/monitoring/prometheus/" \;
fi

echo "[4/5] Recording service definitions and installation hints..."
mkdir -p "$ROOT/monitoring/systemd"
for svc in prometheus-agent node_exporter sampleapp grafana-server; do
  if systemctl cat "$svc" >/dev/null 2>&1; then
    systemctl cat "$svc" > "$ROOT/monitoring/systemd/$svc.service.reference.txt"
  fi
done
{
  echo "SampleApp and Grafana dashboard locations may be custom."
  echo "Discover service executable paths with: systemctl cat sampleapp"
  echo "Find dashboard JSON files with: sudo find /etc/grafana /var/lib/grafana -type f -name '*.json' 2>/dev/null"
  echo "Export dashboards from Grafana UI/API after reviewing them for sensitive data."
} > "$ROOT/monitoring/ADD_CUSTOM_MONITORING_ASSETS.txt"

echo "[5/5] Writing collection report..."
cat > "$ROOT/COLLECTION_REPORT.txt" <<REPORT
Collection date: $(date -Is)
Source root: $APP
Excluded intentionally: environment files, SQLite database, backups, TLS keys/certificates, virtualenv, logs.
Review every file before committing. Prometheus configs and service references can contain deployment-specific values.
SampleApp source and Grafana dashboards may require manual export from their actual install locations.
REPORT

echo
echo "Collection complete: $ROOT"
echo "NEXT: inspect all files, redact deployment-specific data, add SampleApp source and Grafana dashboard exports, then git status."
