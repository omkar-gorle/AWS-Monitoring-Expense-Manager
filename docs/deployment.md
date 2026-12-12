# Deployment

This guide describes the recorded deployment pattern. It is not a one-command deployment script because the application source and complete infrastructure configuration are not present in the repository.

## Prerequisites

- An authorized AWS account and a region selected for the new deployment.
- An EC2 instance running Amazon Linux 2023.
- An instance role with only the permissions required by Systems Manager and the monitoring workflow.
- A domain or controlled HTTPS endpoint.
- A reviewed Flask application source tree and dependency manifest.
- A plan for secrets, database backups, TLS certificates and monitoring access.

Do not copy the recorded region, instance type, account, network or resource identifiers into a new environment without review.

## Recorded deployment pattern

The project guide records:

1. An EC2 instance hosts the application and monitoring services.
2. Nginx serves HTTPS and proxies to Gunicorn on the loopback interface.
3. Flask uses SQLAlchemy with SQLite.
4. Node Exporter and SampleApp expose local metrics.
5. Prometheus Agent scrapes those targets and forwards metrics to Amazon Managed Prometheus.
6. Grafana visualizes the managed metrics.
7. AWS Systems Manager Session Manager provides administrative access.

## Collection helper

Run the helper only on the authorized EC2 host and from the repository root:

```bash
sudo bash scripts/collect_project_from_ec2.sh
```

The helper copies selected application files and configuration references while excluding common runtime data and secrets. It does not guarantee complete sanitization. Review every collected file before committing.

## Deployment sequence

Because source and infrastructure templates are missing, the exact deployment commands cannot be verified. The required sequence is:

1. Create the EC2 instance and network controls.
2. Attach a least-privilege instance role for Systems Manager and the required monitoring workflow.
3. Configure public ingress only for the intended web ports.
4. Keep Gunicorn, Prometheus, Node Exporter, SampleApp and Grafana private.
5. Add the reviewed Flask source, WSGI entry point and dependency manifest.
6. Create a dedicated non-login service account for the application.
7. Store runtime secrets outside the repository.
8. Configure Gunicorn on loopback.
9. Configure Nginx as the HTTPS reverse proxy.
10. Configure Node Exporter, Prometheus Agent, Amazon Managed Prometheus and Grafana.
11. Verify application health, monitoring targets, alerts, backups and restore procedures.

## Network controls

- Publicly expose only the intended HTTPS port.
- Do not expose SSH publicly.
- Do not expose Grafana, Prometheus, exporters or Gunicorn to the internet.
- Restrict administrative access to Systems Manager Session Manager and approved network paths.
- Review security-group and IAM changes in a separate account or test environment before production use.

## Backup and recovery

The repository does not contain a verified backup script or restore procedure. Before production use:

- Create SQLite backups from a safe application state.
- Store backups outside the EC2 instance with encryption and a retention policy.
- Test restoration on a separate copy.
- Confirm that restored application data and permissions are correct.
- Document the recovery time objective and recovery point objective.

Do not run backup or restore commands against live production data until they have been reviewed and tested.

## Deployment status

The repository is not currently reproducible. The Flask application source, complete dependency declaration, service templates and monitoring configuration must be collected, reviewed and added before deployment instructions can be considered complete.
