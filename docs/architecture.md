# Architecture

This repository documents a deployment where the Expense Manager application and monitoring components run on the same Amazon EC2 instance. The architecture separates browser application traffic from the monitoring data pipeline.

## System architecture

```mermaid
flowchart LR
    Browser[User Browser]

    subgraph ApplicationTraffic["Application traffic"]
        Browser -->|HTTPS| Nginx[Nginx reverse proxy]
        Nginx -->|HTTP on loopback| Gunicorn[Gunicorn]
        Gunicorn --> Flask[Flask application]
        Flask --> SQLite[(SQLite database)]
    end

    subgraph EC2["Amazon EC2 - Amazon Linux 2023"]
        NodeExporter[Node Exporter]
        SampleApp[SampleApp]
        Agent[Prometheus Agent]
        NodeExporter -->|Scrape| Agent
        SampleApp -->|Scrape| Agent
    end

    subgraph MonitoringPipeline["Monitoring pipeline"]
        Agent -->|Remote write| AMP[Amazon Managed Prometheus]
        AMP --> Grafana[Grafana]
    end

    Operator[Operator] -->|Dashboard access| Grafana
```

## Application request flow

1. A browser sends HTTPS traffic to Nginx.
2. Nginx terminates TLS and proxies requests to Gunicorn on the EC2 loopback interface.
3. Gunicorn serves the Flask application.
4. Flask reads and writes application data through SQLAlchemy and SQLite.

The repository does not contain the Flask source, Nginx configuration or Gunicorn service definition, so exact routes, ports and service names cannot be verified here.

## Monitoring data flow

1. Node Exporter exposes host metrics.
2. SampleApp exposes application/sample metrics.
3. Prometheus Agent scrapes the local targets.
4. Prometheus Agent forwards metrics to Amazon Managed Prometheus.
5. Grafana queries the managed workspace to render dashboards and evaluate alert rules.

Monitoring and administrative ports should remain private. The public web endpoint should be limited to the intended HTTPS application traffic.

## Recorded deployment facts

The project guide records:

- Amazon Linux 2023
- EC2 `t3.small`
- AWS Region `eu-north-1`
- Nginx with Let's Encrypt/Certbot
- Gunicorn on the loopback interface
- SQLite and SQLAlchemy
- AWS Systems Manager Session Manager administration

These are historical characteristics, not values to copy into a different account or region.

## Repository status

The actual application source, complete monitoring configuration, Grafana dashboard exports and infrastructure templates are not present. The repository is a documentation and collection scaffold, not a complete reproducible deployment.
