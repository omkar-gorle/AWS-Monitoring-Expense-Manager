# Architecture

The audited deployment placed the application and monitoring components on one Amazon Linux 2023 EC2 host.

## Application flow

```mermaid
flowchart LR
    Browser[Browser] -->|HTTPS| Nginx[Nginx]
    Nginx -->|Loopback HTTP| Gunicorn[Gunicorn]
    Gunicorn --> Flask[Flask Expense Manager]
    Flask --> SQLite[(SQLite)]
```

1. Nginx terminated TLS and served the public HTTPS endpoint.
2. Nginx proxied application requests to Gunicorn on the loopback interface.
3. Gunicorn served the Flask application.
4. Flask used SQLAlchemy to read and write SQLite data.

The exact Gunicorn bind address and database path are deployment-specific. Sanitized templates use loopback and placeholders.

## Monitoring flow

```mermaid
flowchart LR
    NodeExporter[Node Exporter] -->|Scrape| Agent[Prometheus Agent]
    SampleApp[SampleApp] -->|Scrape| Agent
    Agent -->|Remote write with SigV4| AMP[Amazon Managed Prometheus]
    AMP --> Grafana[Grafana]
    Operator[Operator] -->|Dashboard access| Grafana
```

The Prometheus Agent configured two local scrape targets:

- `localhost:9100` for Node Exporter
- `localhost:8000` for SampleApp

It remote-wrote selected metrics to AMP using SigV4. Grafana used the Amazon Prometheus data source plugin to query AMP.

## Evidence boundaries

- The audit confirms the components and paths above.
- The exact AMP workspace ID and private endpoints were redacted.
- The exact Grafana datasource configuration and project-owned dashboard JSON were not collected.
- SampleApp generates simulated traffic.
- The architecture is historical and not a claim of current live status.
