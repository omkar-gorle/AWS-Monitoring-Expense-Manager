# AWS Monitoring & Personal Expense Manager

A cloud-hosted personal finance application deployed on **AWS EC2**, combined with an infrastructure monitoring stack built around **Prometheus, Node Exporter, Grafana and Amazon Managed Service for Prometheus (AMP)**.

> **Repository status — documentation and deployment scaffold.** This repository currently contains project documentation, an architecture diagram, security guidance and a source-collection helper. The live Flask application source, complete monitoring configuration, Grafana dashboard exports and infrastructure templates still need to be added. This is not yet a one-command, reproducible deployment.

## Project at a glance

The project brings together two layers on an EC2 host:

- **Expense Manager:** a Flask web application for tracking expenses, budgets, income, savings goals, recurring transaction schedules and financial reports.
- **Monitoring platform:** host and sample-application metrics collected by Prometheus Agent, with metrics forwarded to Amazon Managed Prometheus and visualized in Grafana.

## Architecture

![AWS Monitoring and Expense Manager architecture](docs/architecture.png)

```mermaid
flowchart LR
    Browser[User Browser]

    subgraph ApplicationTraffic["Application traffic"]
        Browser -->|HTTPS| Nginx[Nginx reverse proxy]
        Nginx -->|Loopback HTTP| Gunicorn[Gunicorn]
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

    Browser -.->|Application access only| Nginx
    Grafana -.->|Dashboards and alerts| Operator[Operator]
```

**Request path:** Browser → HTTPS/Nginx → Gunicorn/Flask → SQLite.

**Monitoring path:** Node Exporter and SampleApp → Prometheus Agent → Amazon Managed Prometheus → Grafana.

The application and monitoring platform share an EC2 host in the recorded deployment. Monitoring and administrative ports should remain private; public application traffic should enter through the Nginx HTTPS endpoint.

# Project Screenshots & Live Monitoring

The images below are historical project evidence. They show recorded states and must not be interpreted as proof of current live monitoring or deployment status. Public copies have been redacted where account identifiers or personal information were visible.

### AWS Infrastructure

![AWS Console Home](screenshots/aws/aws-console.png)

**AWS Console Home** — Historical AWS Console capture showing recently visited services and cost/usage widgets. The public copy redacts the account identifier and account name.

An additional infrastructure-specific screenshot was not supplied, so no placeholder image is included.

### Expense Manager Application

![Expense Manager application dashboard](screenshots/application/expense-manager-dashboard.png)

**Expense Manager Dashboard** — Historical dashboard capture showing total expenses, current-month spending, transaction count, category spending, quick financial insights and recent transactions. The public copy redacts the username and email address.

### Grafana Monitoring Dashboard

![Grafana monitoring overview](screenshots/grafana/grafana-overview.png)

**Grafana Monitoring Overview** — Historical capture containing CPU utilization, memory utilization, disk utilization, network incoming/outgoing traffic, application P95 latency, request rate, HTTP request status counts and application queue depth. This is a single overview capture; separate panel screenshots were not supplied.

![Grafana alert rule inventory](screenshots/grafana/additional-01.png)

**Grafana Alert Rule Inventory** — Historical alert-rule list showing the EC2 disk, SampleApp availability, EC2 CPU and EC2 memory rules, their folders and associated Grafana-managed data source.

![Filtered Grafana alert rules](screenshots/grafana/additional-02.png)

**Filtered Alert Rule View** — Historical view of the alert-rule list with the `state:inactive` filter applied. It demonstrates the rule search and filtering interface rather than a live alert state.

![Grafana disk utilization panel editor](screenshots/grafana/additional-03.png)

**Disk Utilization Panel Editor** — Historical Grafana panel editor showing a 19.8% disk utilization gauge and the Node Exporter filesystem PromQL expressions used to calculate available and total filesystem bytes.

See [screenshots/README.md](screenshots/README.md) for the evidence inventory and missing-image notes.

## Technology stack

| Layer | Technologies |
|---|---|
| Cloud | AWS EC2, AWS Systems Manager Session Manager |
| Operating system | Amazon Linux 2023 |
| Backend | Python, Flask, Gunicorn |
| Database | SQLite, SQLAlchemy |
| Web server | Nginx |
| TLS | Let's Encrypt, Certbot |
| Infrastructure metrics | Prometheus Node Exporter |
| Metrics collection | Prometheus Agent |
| Managed metrics | Amazon Managed Service for Prometheus (AMP) |
| Dashboards | Grafana |
| Frontend | HTML, CSS, JavaScript |

## Application features

- User authentication and account-based access
- Expense creation, editing and deletion
- Expense categories and monthly budgets
- Income tracking
- Savings goals and contributions
- Recurring transaction schedule definitions
- Financial summaries and CSV export

**Known limitation:** recurring transaction schedules are stored and managed, but automatic execution of those schedules has not been verified as implemented. Do not describe them as automatically running.

## Repository structure

```text
AWS-Monitoring-Expense-Manager/
├── application/       # Flask application source (to be added)
├── docs/
│   ├── architecture.png
│   ├── architecture.md
│   ├── deployment.md
│   ├── monitoring.md
│   ├── security.md
│   ├── troubleshooting.md
│   └── PROJECT_OVERVIEW.md
├── infrastructure/    # Sanitized Nginx/systemd/IaC templates (to be added)
├── monitoring/        # Prometheus config and Grafana exports (to be added)
├── scripts/
│   └── collect_project_from_ec2.sh
├── screenshots/
│   ├── aws/
│   ├── application/
│   └── grafana/
├── .env.example
├── .gitignore
├── LICENSE            # Add a license before inviting reuse
└── README.md
```

## Documentation

- [Architecture](docs/architecture.md) — application and monitoring data flows.
- [Deployment](docs/deployment.md) — recorded deployment assumptions and safe setup sequence.
- [Monitoring](docs/monitoring.md) — Prometheus, Node Exporter, SampleApp, AMP and Grafana status.
- [Security](docs/security.md) — publication and runtime security guidance.
- [Troubleshooting](docs/troubleshooting.md) — known diagnostic paths.
- [Project overview](docs/PROJECT_OVERVIEW.md) — implementation evidence and outstanding validation.

## Deployment environment recorded for this project

The implementation guide records an AWS EC2 deployment using Amazon Linux 2023 in `eu-north-1`, with Nginx serving HTTPS and proxying to Gunicorn on the loopback interface. The monitoring services run alongside the application. **These are historical project details, not values to copy blindly into another AWS account.** Use your own region, network, instance, IAM role and domain/IP settings.

## Getting started / adding the actual source

### 1. Collect the application source from the EC2 host

The live Flask source is located on the deployment host under `/opt/expense-manager`. From an authorized Systems Manager Session Manager shell, make this repository available on the instance and run:

```bash
sudo bash scripts/collect_project_from_ec2.sh
```

The helper copies selected application source and configuration references into this repository. It intentionally excludes common runtime data and credentials, but **it is not a guarantee that every copied configuration is safe to publish**. Review every collected file before committing it. In particular, inspect systemd, Nginx and Prometheus configuration for hostnames, IP addresses, workspace identifiers, tokens and other deployment-specific values.

### 2. Add monitoring and infrastructure assets

Export and sanitize the Prometheus Agent configuration, Grafana dashboards, relevant service templates and any infrastructure-as-code used by the project. Add them to `monitoring/` and `infrastructure/`. Do not add live secrets, TLS private keys, production databases or user financial data.

### 3. Configure a new environment

Use the deployment guide and your own AWS account settings to provision the environment. At a high level:

1. Create the EC2 instance and attach an appropriately scoped instance role for Systems Manager and the required monitoring workflow.
2. Configure the security group to expose only the intended web ports. Keep Grafana, Prometheus, exporters and Gunicorn private.
3. Deploy the Flask application under a dedicated non-login service account.
4. Store runtime secrets outside the repository, or use a managed secret store.
5. Configure Gunicorn on loopback and Nginx as the HTTPS reverse proxy.
6. Configure Node Exporter, Prometheus Agent, AMP and Grafana.
7. Verify application health, monitoring targets, alert delivery, backups and restore procedures.

Check current AWS documentation and estimated charges before provisioning resources.

## Local setup status

A reproducible local setup cannot be provided yet because the Flask source tree, WSGI entry point and dependency manifest are not in this repository. Do not infer a local application command from the deployment guide. Add and review the source before documenting or running local setup.

The repository can still be inspected and documentation can be validated without deploying AWS resources.

## Security and publication checklist

- Never commit `.env`, populated environment files, AWS credentials, tokens or passwords.
- Never commit SQLite databases, backups, logs, TLS private keys or certificates.
- Sanitize screenshots and configuration files; remove personal financial information and deployment identifiers that should not be public.
- Keep monitoring and administrative endpoints private.
- Review IAM permissions for least privilege.
- Test database restoration on a separate test copy before relying on backups.
- If a secret is committed, revoke or rotate it immediately; deleting it in a later commit is not enough.

See [`SECURITY.md`](SECURITY.md) before publishing.

## Verification status

The project guide records successful checks at the time of its final QA, including application health endpoints, Nginx configuration syntax, SQLite integrity, Prometheus Agent health and the `node` / `sampleapp` scrape targets. These are recorded historical checks; rerun them in the current environment before claiming current operational status.

The guide also identifies unfinished checks, including a tested restore drill, full browser/API acceptance, multi-user isolation testing, alert-delivery verification and production security review. See [`docs/PROJECT_OVERVIEW.md`](docs/PROJECT_OVERVIEW.md).

## Testing and verification

No automated test suite or application source is present, so no application tests can be run from this repository. The following checks are available without changing production data:

- Verify every relative Markdown link and image reference.
- Validate Mermaid syntax with a Mermaid-capable renderer.
- Run repository-wide secret and identifier searches.
- Check shell syntax for `scripts/collect_project_from_ec2.sh`.
- Review any newly collected source and configuration before committing.

The recorded deployment guide reports historical health, Nginx, SQLite and Prometheus checks. Those checks are not evidence of current live status.

## Contributing

At this stage, contributions should focus on completing the source-code and configuration folders, documenting setup steps, and adding repeatable tests. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

No license has been selected yet. Add a `LICENSE` file before inviting others to reuse, modify or redistribute this project.

---

**Maintainer:** Add your GitHub profile here.
