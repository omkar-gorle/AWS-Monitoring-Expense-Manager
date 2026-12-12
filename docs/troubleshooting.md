# Troubleshooting

Use this guide only with authorized access to the intended host and AWS account.

## Application is unavailable

1. Confirm the public HTTPS endpoint and DNS or IP address are expected.
2. Inspect Nginx configuration and syntax from the actual host.
3. Confirm Nginx is running and listening on the intended public interface.
4. Confirm Gunicorn is running on the configured loopback address.
5. Confirm the Flask application source and WSGI entry point exist at the recorded deployment path.
6. Confirm runtime environment variables and secrets are available to the service.
7. Check the application and Nginx logs.

The exact application health endpoint, service name and deployment path are not documented in the repository. Do not assume them.

## Monitoring target is unavailable

1. Inspect the actual service definitions:

   ```bash
   systemctl cat prometheus-agent
   systemctl cat node_exporter
   systemctl cat sampleapp
   ```

2. Confirm the services are active.
3. Confirm the configured scrape ports are listening.
4. Compare the target address in the Prometheus Agent configuration with the actual listener.
5. Confirm local firewall or security-group rules allow the required traffic.
6. Inspect logs:

   ```bash
   journalctl -u prometheus-agent
   journalctl -u node_exporter
   journalctl -u sampleapp
   ```

Do not expose monitoring ports publicly to make a target reachable.

## Grafana has no data

1. Confirm the Grafana service is running:

   ```bash
   systemctl cat grafana-server
   ```

2. Confirm Grafana uses the intended Amazon Managed Prometheus data source.
3. Confirm the workspace identifier and region are correct.
4. Confirm the Prometheus Agent remote-write path is active.
5. Confirm the expected metric names and labels exist.
6. Confirm the dashboard time range includes the recorded sample period.

The repository does not contain Grafana dashboard JSON or the data-source configuration, so exact settings cannot be verified.

## Alert rule is inactive or not firing

1. Confirm the rule's data source and query.
2. Confirm the query returns a series in the selected time range.
3. Confirm the rule threshold and evaluation interval.
4. Confirm the alert notification channel and contact point.
5. Use a controlled test to verify notification delivery.

The historical alert screenshots show rule names and folders, but they do not prove current alert state or delivery.

## Collection helper output is unsafe

Stop before committing and review:

- Public and private IP addresses
- AWS account and resource identifiers
- Hostnames and domain names
- Certificate paths
- Workspace identifiers
- Tokens, credentials and passwords
- Production database files and user data

The helper intentionally excludes common runtime secrets, but it does not guarantee complete sanitization.
