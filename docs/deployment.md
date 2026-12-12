# Deployment

This document describes the audited EC2 deployment pattern. It is not a one-command deployment and it does not represent a current live environment.

## Recorded deployment

- Amazon Linux 2023 EC2
- `t3.small`
- Region `eu-north-1`
- Nginx HTTPS reverse proxy
- Gunicorn application server on loopback
- Flask + SQLAlchemy + SQLite
- Prometheus Agent, Node Exporter, SampleApp, AMP, and Grafana
- Systems Manager Session Manager administration

Treat these values as historical evidence. Use your own account, region, network, IAM role, domain, instance, and workspace values.

## Application path

1. Browser traffic reaches Nginx on HTTPS.
2. Nginx terminates TLS and proxies to Gunicorn.
3. Gunicorn runs the Flask WSGI entry point.
4. Flask reads and writes SQLite through SQLAlchemy.

The audit's Nginx site configuration uses a private loopback proxy target and a certificate path. The repository provides a sanitized example with placeholders.

## systemd services

The audit confirms these service names:

- `expense-manager.service`
- `nginx.service`
- `prometheus-agent.service`
- `node_exporter.service`
- `sampleapp.service`
- `grafana-server.service`

The repository includes sanitized unit templates. The exact environment directives and package-managed variables must be reviewed on the target host.

## Monitoring path

1. Node Exporter listens on a private address and exposes host metrics.
2. SampleApp listens on a private address and exposes simulated application metrics.
3. Prometheus Agent scrapes both targets every 30 seconds.
4. Prometheus Agent remote-writes selected metrics to AMP using SigV4.
5. Grafana queries AMP through the Amazon Prometheus datasource plugin.

The exact AMP workspace ID and private endpoint are not published.

## Safe deployment sequence

1. Create a dedicated EC2 instance and network controls.
2. Attach a least-privilege instance role for Systems Manager and AMP remote write.
3. Expose only the intended HTTPS port publicly.
4. Keep SSH, Gunicorn, Prometheus, exporters, SampleApp, and Grafana private.
5. Restore and review the complete Flask source.
6. Create a dedicated non-login application user.
7. Configure runtime secrets outside the repository.
8. Install reviewed Nginx and systemd templates.
9. Configure TLS with your own domain and certificate.
10. Configure monitoring targets and AMP remote write.
11. Configure Grafana and export project-owned dashboards.
12. Verify application health, monitoring targets, alert delivery, backup, and restore.

## Manual verification

Run only on an authorized host:

```bash
systemctl status expense-manager nginx prometheus-agent node_exporter sampleapp grafana-server
sudo nginx -t
curl -sS http://127.0.0.1:5000/health
curl -sS http://127.0.0.1:9090/-/healthy
curl -sS http://127.0.0.1:8000/metrics
curl -sS http://127.0.0.1:9100/metrics
```

Do not use these commands to claim current status; rerun them in the target environment.

## Backup and recovery

The audit did not include a verified backup script or restore drill. Before production use:

- Create SQLite backups from a safe application state.
- Encrypt and store backups outside the instance.
- Define retention and recovery objectives.
- Test restore on a separate copy.
- Verify permissions and application data after restore.
