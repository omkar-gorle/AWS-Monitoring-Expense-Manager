# Troubleshooting

Use only with authorized access to the target host and AWS account.

## Application unavailable

1. Check Nginx syntax and service status.
2. Check the Gunicorn service and loopback bind address.
3. Check the Flask WSGI entry point and runtime environment.
4. Check application and Nginx logs.
5. Confirm SQLite permissions and database location.

Do not claim the application is runnable until the redacted source files are restored.

## Monitoring target unavailable

1. Inspect the service definitions:

   ```bash
   systemctl cat prometheus-agent
   systemctl cat node_exporter
   systemctl cat sampleapp
   ```

2. Confirm the services are active.
3. Confirm the configured private listeners are reachable.
4. Compare target addresses with `prometheus.yml`.
5. Inspect logs:

   ```bash
   journalctl -u prometheus-agent
   journalctl -u node_exporter
   journalctl -u sampleapp
   ```

Do not expose monitoring ports publicly as a troubleshooting shortcut.

## Grafana has no data

1. Confirm Grafana is running.
2. Confirm the Amazon Prometheus datasource is configured.
3. Confirm the AMP workspace and region are correct.
4. Confirm the Prometheus Agent remote-write target is active.
5. Confirm the expected metric names and labels exist.
6. Confirm the selected dashboard time range.

The exact datasource configuration and project-owned dashboard JSON are not available.

## Alert not firing

1. Confirm the rule data source and PromQL.
2. Confirm the query returns data.
3. Confirm threshold and evaluation interval.
4. Confirm notification channel configuration.
5. Use a controlled test to verify delivery.

Historical screenshots prove only that alert rules were visible, not that notifications were delivered.
