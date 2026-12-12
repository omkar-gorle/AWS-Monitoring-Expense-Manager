# Infrastructure

The repository contains sanitized templates derived from the audit:

- `nginx/expense-manager.conf.example`
- `systemd/expense-manager.service.example`
- `systemd/prometheus-agent.service.example`
- `systemd/node_exporter.service.example`
- `systemd/sampleapp.service.example`
- `systemd/grafana-server.service.example`

The templates replace private endpoints and certificate paths with loopback addresses or placeholders. They are not a complete infrastructure-as-code deployment.

Review package-managed environment files, SELinux policy, firewall rules, security groups, IAM permissions, and certificate paths before use.
