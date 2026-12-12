# Monitoring

The recorded monitoring architecture uses Node Exporter, SampleApp, Prometheus Agent, Amazon Managed Prometheus and Grafana on the same EC2 instance as the Expense Manager application.

## Components

| Component | Purpose |
|---|---|
| Node Exporter | Exposes host-level metrics such as CPU, memory, filesystem and network activity. |
| SampleApp | Exposes application/sample metrics for the monitoring demonstration. |
| Prometheus Agent | Scrapes the local Node Exporter and SampleApp targets and forwards metrics to Amazon Managed Prometheus. |
| Amazon Managed Prometheus | Stores the forwarded metrics in a managed Prometheus workspace. |
| Grafana | Queries the managed workspace and renders dashboards and alert rules. |

## Recorded metric evidence

The historical Grafana overview capture contains:

- CPU utilization
- Memory utilization
- Disk utilization
- Network incoming traffic
- Network outgoing traffic
- Application P95 latency
- Application request rate
- HTTP request status counts
- Application queue depth

The capture is historical evidence. It does not prove current live monitoring.

The disk utilization panel editor capture shows Node Exporter filesystem expressions for available and total filesystem bytes. The repository does not contain the exported Grafana dashboard JSON, so the complete dashboard cannot be reproduced here.

## Alert evidence

The historical Grafana screenshots show alert rules for:

- EC2 high disk usage
- SampleApp availability
- EC2 high CPU utilization
- EC2 high memory utilization

The alert-rule screenshots show the Grafana-managed data source and rule folders. They do not verify alert delivery or current rule state.

## Service inspection

The collection helper uses these service names when inspecting systemd definitions:

```bash
systemctl cat prometheus-agent
systemctl cat node_exporter
systemctl cat sampleapp
systemctl cat grafana-server
```

Run these commands only on the authorized host. The repository does not contain the complete service definitions, so exact executable paths and arguments cannot be verified.

## Health checks

The project guide records historical checks for Prometheus Agent health and the `node` / `sampleapp` targets reporting as up. Exact health URLs and target endpoints are not present in the repository. Do not assume an endpoint or port.

Before claiming current status:

1. Inspect the actual service definitions.
2. Confirm the service is active and enabled.
3. Confirm the configured scrape endpoints are reachable on the instance.
4. Confirm the Prometheus Agent remote-write target is configured.
5. Confirm the Amazon Managed Prometheus workspace receives the expected series.
6. Confirm Grafana uses the intended data source.
7. Confirm alert notifications with a controlled test.

## Troubleshooting unavailable targets

- Verify that Node Exporter and SampleApp are running.
- Use `systemctl cat` to inspect the actual service definitions and executable paths.
- Confirm that the configured scrape ports are listening only on the intended private interfaces.
- Compare the Prometheus Agent scrape configuration with the actual target addresses.
- Inspect service logs with `journalctl -u <service-name>` after identifying the exact service name.
- Confirm that firewall and security-group rules allow the required local or private traffic.
- Confirm the Prometheus Agent can reach the configured Amazon Managed Prometheus remote-write endpoint.
- Check Grafana data-source settings and workspace identifiers without publishing them.

Do not expose monitoring ports to the internet as a troubleshooting shortcut.
