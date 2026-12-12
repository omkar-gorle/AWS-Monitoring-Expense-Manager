# Project overview

## Audit basis

The project was compared against an EC2 audit ZIP containing:

- Flask source fragments
- Nginx and systemd configuration
- Prometheus Agent configuration
- SampleApp source
- Grafana configuration and plugin evidence
- System, service, health, and monitoring evidence
- Historical screenshots

The audit ZIP and original audit folder were not modified.

## Application evidence

The complete source fragments demonstrate expense, budget, income, savings, recurring transaction, report, and CSV APIs. Financial values are stored as integer paise.

The current Flask factory, authentication module, and browser client contain `[REDACTED]` markers. They are not published.

## Monitoring evidence

The audit confirms:

- Node Exporter with selected host collectors
- Prometheus Agent scraping Node Exporter and SampleApp
- AMP remote write using SigV4
- Grafana with the Amazon Prometheus datasource plugin
- SampleApp simulated traffic

No project-owned Grafana dashboard JSON was exported.

## Deployment evidence

The audit records Amazon Linux 2023, EC2 `t3.small`, Nginx HTTPS, Gunicorn, SQLite, and Systems Manager Session Manager. These are historical characteristics.

## Unverified items

- Current live deployment status
- Complete application source and exact environment variables
- Application tests
- Multi-user isolation
- Database restore
- Grafana datasource configuration
- Project-owned dashboard JSON
- Alert notification delivery
- Infrastructure-as-code
