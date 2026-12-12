# AWS Monitoring & Expense Manager

A genuine, audit-backed project combining a Flask personal-finance application with an AWS EC2 monitoring pipeline.

> **Publication status:** this repository preserves the available project evidence and complete source/configuration fragments. It is **not currently a reproducible application deployment** because the audit contains `[REDACTED]` markers in the current Flask factory, authentication module, and browser client. Those files are intentionally excluded rather than guessed.

## Project overview

The recorded deployment ran the Expense Manager and monitoring components on one Amazon Linux 2023 EC2 host:

- Browser traffic reached Nginx over HTTPS.
- Nginx proxied to Gunicorn on the loopback interface.
- Gunicorn served the Flask application.
- Flask used SQLAlchemy with SQLite.
- Node Exporter and a simulated SampleApp exposed local metrics.
- A Prometheus Agent scraped the targets and remote-wrote metrics to Amazon Managed Prometheus (AMP).
- Grafana queried AMP through the Amazon Prometheus data source plugin.

This repository does **not** claim that the live deployment is currently running. Screenshots and health checks are historical evidence from the supplied audit.

## Main features

The available source demonstrates:

- Registration, login, logout, and account-scoped access
- Expense creation, editing, deletion, filtering, categories, and budgets
- Income tracking
- Savings goals and contributions
- Recurring transaction schedule definitions
- Financial summaries and CSV export
- Integer-paise storage for financial amounts
- Flask-WTF CSRF handling and Flask-Login authentication
- Flask application metrics at `/metrics`

Recurring schedules are stored and managed; automatic execution was **not** verified.

## Technology stack

| Layer | Technology |
|---|---|
| Application | Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF |
| Database | SQLite through SQLAlchemy |
| Application server | Gunicorn |
| Reverse proxy/TLS | Nginx, Let's Encrypt/Certbot |
| Host metrics | Prometheus Node Exporter |
| Metrics collection | Prometheus Agent |
| Managed metrics | Amazon Managed Prometheus |
| Visualization | Grafana |
| Monitoring demo | Python SampleApp with `prometheus-client` |
| Host | Amazon Linux 2023 EC2 |
| Administration | AWS Systems Manager Session Manager |

## Architecture

```mermaid
flowchart LR
    Browser[Browser]

    subgraph Application["Application traffic"]
        Browser -->|HTTPS| Nginx[Nginx]
        Nginx -->|Loopback HTTP| Gunicorn[Gunicorn]
        Gunicorn --> Flask[Flask Expense Manager]
        Flask --> SQLite[(SQLite)]
    end

    subgraph EC2["Amazon EC2"]
        NodeExporter[Node Exporter]
        SampleApp[SampleApp]
        Agent[Prometheus Agent]
        NodeExporter -->|Scrape| Agent
        SampleApp -->|Scrape| Agent
    end

    subgraph Managed["AWS monitoring"]
        Agent -->|Remote write with SigV4| AMP[Amazon Managed Prometheus]
        AMP --> Grafana[Grafana]
    end

    Operator[Operator] -->|Dashboard access| Grafana
```

The standalone Mermaid source is at [diagrams/architecture/architecture.mmd](diagrams/architecture/architecture.mmd).

## Screenshots

These are historical, redacted evidence files. They do not prove current live status.

| Evidence | What it shows |
|---|---|
| ![AWS Console](screenshots/aws/aws-console.png) | Historical AWS Console context with account details redacted |
| ![Expense Manager dashboard](screenshots/application/expense-manager-dashboard.png) | Historical Expense Manager dashboard with personal details redacted |
| ![Grafana overview](screenshots/grafana/grafana-overview.png) | Historical monitoring overview |
| ![Grafana alert inventory](screenshots/grafana/additional-01.png) | Historical alert-rule inventory |

See [screenshots/README.md](screenshots/README.md) for evidence details and missing screenshots.

## Application architecture

The complete source fragments in `application/app/` show:

- `models.py` for `User`, `Category`, `Expense`, and `Budget`
- `models_extra.py` for income, savings, and recurring transaction models
- `api.py` for expense, category, and budget APIs
- `api_extra.py` for income, savings, recurring transaction, report, and CSV APIs
- `extensions.py` for SQLAlchemy, Flask-Login, and CSRF extensions
- `views.py` for the main page route
- `templates/` and `static/` for the browser UI

The current `app/__init__.py`, `app/auth.py`, and `app/static/js/app.js` contain `[REDACTED]` markers in the audit. They are excluded. The application cannot be rebuilt safely from the available evidence.

## Monitoring architecture

### Prometheus Agent

The audited `prometheus.yml` scrapes:

- `localhost:9100` for Node Exporter
- `localhost:8000` for SampleApp

It remote-writes to AMP using SigV4 and keeps selected metrics:

- `up`
- Node CPU, memory, filesystem, network, load, and disk metrics
- `sampleapp_.*`

The repository contains a sanitized `prometheus.yml.example` with placeholders for the AWS region and workspace ID.

### SampleApp

The audit's SampleApp is a simulated traffic generator, not real customer traffic. It creates:

- `sampleapp_requests_total`
- `sampleapp_request_duration_seconds`
- `sampleapp_queue_depth`

It exposes Prometheus metrics on port 8000 and a browser dashboard on port 8080. The source is provided as `app.py.example` with loopback bind addresses.

### Grafana

The audit shows Grafana running with the Amazon Prometheus data source plugin. The exact datasource configuration and project-owned dashboard JSON were not exported. The Grafana `grafana.ini` was excluded because it contains potential secret fields; plugin example dashboards were excluded as unrelated.

## Repository structure

```text
AWS-Monitoring-Expense-Manager/
├── application/
│   ├── app/
│   │   ├── api.py
│   │   ├── api_extra.py
│   │   ├── extensions.py
│   │   ├── models.py
│   │   ├── models_extra.py
│   │   ├── views.py
│   │   ├── templates/
│   │   └── static/
│   ├── requirements.txt
│   └── wsgi.py
├── monitoring/
│   ├── prometheus/
│   ├── node-exporter/
│   ├── sample-app/
│   └── grafana/
├── infrastructure/
│   ├── nginx/
│   ├── systemd/
│   └── deployment/
├── docs/
├── screenshots/
├── diagrams/architecture/
├── scripts/
├── README.md
├── SECURITY.md
├── LICENSE
└── .gitignore
```

## Local installation

A working local application cannot be installed from this repository yet. The current Flask factory, authentication module, and browser client are redacted in the audit.

Do not claim that the application runs until the missing files are restored from an authorized, complete source copy and reviewed.

For a future complete source copy, the normal sequence would be:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r application/requirements.txt
```

The exact Flask entry point and environment variable names remain unverified.

## Configuration

The repository includes `.env.example` with example variable names only:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=sqlite:////var/lib/expense-manager/expense.db
COOKIE_SECURE=true
```

The exact variable names in the redacted Flask factory are not verified. Use only reviewed source and never commit a populated `.env`.

## AWS deployment overview

The historical deployment used:

- EC2 `t3.small`
- Amazon Linux 2023
- Region `eu-north-1`
- Nginx HTTPS reverse proxy
- Gunicorn on loopback
- SQLite
- Prometheus Agent, Node Exporter, SampleApp, AMP, and Grafana
- Systems Manager Session Manager administration

These values are evidence, not templates to copy blindly. Use your own region, network, IAM role, domain, instance, and workspace values.

See [docs/deployment.md](docs/deployment.md) for the recorded deployment pattern and manual steps.

## Monitoring setup

The sanitized Prometheus configuration demonstrates:

1. Scrape Node Exporter and SampleApp every 30 seconds.
2. Keep selected host and SampleApp metrics.
3. Remote-write to AMP using SigV4.
4. Configure Grafana to use the AMP data source.

No Grafana project dashboard JSON was available in the audit. Dashboard JSON should be exported separately only after review.

## Security

- Never commit `.env`, database files, backups, private keys, certificates, credentials, logs, or virtual environments.
- Keep Gunicorn, Prometheus, Node Exporter, SampleApp, and Grafana private.
- Keep the browser-facing HTTPS endpoint as the only public application service.
- Use least-privilege IAM and Systems Manager Session Manager.
- Rotate any credential that was ever exposed.

The audit's `grafana.ini` was excluded because it contains potential secret fields. The current source files containing `[REDACTED]` markers were excluded. See [docs/security.md](docs/security.md).

## Known limitations

- The Flask application is incomplete in the audit.
- No application test suite was supplied.
- No project-owned Grafana dashboard JSON was exported.
- Exact Grafana datasource configuration was not collected.
- No Node Exporter configuration file was collected.
- No database backup or restore drill was verified.
- No multi-user isolation or full browser/API acceptance test was supplied.
- No alert notification delivery test was supplied.
- No current live deployment status was verified.

See [docs/limitations.md](docs/limitations.md).

## Future improvements

- Restore the complete Flask factory, authentication module, and browser client from an authorized source copy.
- Add focused authentication, ownership, CSRF, budget, report, and CSV tests.
- Export and sanitize project-owned Grafana dashboards.
- Add a minimal Grafana datasource template with placeholders.
- Add automated backup and restore verification.
- Add infrastructure-as-code for the reviewed EC2 deployment.
- Add dependency locking and vulnerability scanning.

## Verification

The audit recorded historical health checks for:

- Flask `/health`
- Prometheus Agent `/-/healthy`
- SampleApp `/metrics`
- Node Exporter `/metrics`

These checks are historical and were not rerun during repository work.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Never submit secrets, live databases, private keys, certificates, logs, or deployment-specific identifiers.

## License

This project is licensed under the [MIT License](LICENSE).
