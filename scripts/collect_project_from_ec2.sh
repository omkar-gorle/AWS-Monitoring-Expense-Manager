#!/usr/bin/env bash
# Collect selected files from the authorized EC2 deployment.
# Run only on the intended host and review every output before committing.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP="/opt/expense-manager"

mkdir -p "$ROOT/application" "$ROOT/monitoring" "$ROOT/infrastructure"

echo "[1/5] Collecting Flask source..."
if [[ -d "$APP/app" ]]; then
  mkdir -p "$ROOT/application/app"
  rsync -a \
    --exclude='__pycache__/' --exclude='*.pyc' \
    --exclude='instance/' --exclude='*.db' --exclude='*.sqlite*' \
    --exclude='.env' --exclude='.env.*' \
    --exclude='*.pem' --exclude='*.key' --exclude='*.crt' \
    "$APP/app/" "$ROOT/application/app/"
fi

for file in requirements.txt wsgi.py; do
  [[ ! -f "$APP/$file" ]] || cp "$APP/$file" "$ROOT/application/$file"
done

echo "[2/5] Collecting sanitized Nginx and systemd templates..."
if [[ -f /etc/nginx/conf.d/expense-manager.conf ]]; then
  sed -E \
    -e 's/[0-9]{1,3}(\.[0-9]{1,3}){3}/<IP_ADDRESS>/g' \
    -e 's/server_name [^;]+;/server_name <DOMAIN>;/' \
    -e 's#/etc/letsencrypt/live/[^/]+/fullchain\.pem#/etc/letsencrypt/live/<DOMAIN>/fullchain.pem#g' \
    -e 's#/etc/letsencrypt/live/[^/]+/privkey\.pem#/etc/letsencrypt/live/<DOMAIN>/privkey.pem#g' \
    /etc/nginx/conf.d/expense-manager.conf \
    > "$ROOT/infrastructure/expense-manager.nginx.example"
fi

for unit in expense-manager prometheus-agent node_exporter sampleapp grafana-server; do
  if systemctl cat "$unit" >/dev/null 2>&1; then
    systemctl cat "$unit" \
      | sed -E \
          -e 's/[0-9]{1,3}(\.[0-9]{1,3}){3}/<IP_ADDRESS>/g' \
          -e 's/ws-[0-9a-f-]+/<AMP_WORKSPACE_ID>/g' \
      > "$ROOT/infrastructure/systemd/$unit.service.example"
  fi
done

echo "[3/5] Collecting Prometheus configuration..."
if [[ -f /etc/prometheus/prometheus.yml ]]; then
  mkdir -p "$ROOT/monitoring/prometheus"
  sed -E \
    -e 's/[0-9]{1,3}(\.[0-9]{1,3}){3}/<IP_ADDRESS>/g' \
    -e 's/ws-[0-9a-f-]+/<AMP_WORKSPACE_ID>/g' \
    /etc/prometheus/prometheus.yml \
    > "$ROOT/monitoring/prometheus/prometheus.yml.example"
fi

echo "[4/5] Recording service names..."
mkdir -p "$ROOT/monitoring/systemd"
for service in prometheus-agent node_exporter sampleapp grafana-server; do
  if systemctl cat "$service" >/dev/null 2>&1; then
    systemctl cat "$service" > "$ROOT/monitoring/systemd/$service.service.reference.txt"
  fi
done

echo "[5/5] Writing collection report..."
cat > "$ROOT/COLLECTION_REPORT.txt" <<REPORT
Collection date: $(date -Is)
Source root: $APP
Excluded: environment files, SQLite database, backups, TLS keys/certificates, virtualenv, logs.
Review every output before committing.
REPORT

echo "Collection complete: $ROOT"
