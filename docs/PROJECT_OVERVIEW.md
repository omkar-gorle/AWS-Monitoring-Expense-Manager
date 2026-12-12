# Project overview and implementation notes

This document summarizes the project guide supplied with the repository. It distinguishes recorded implementation details from work that still requires verification.

## Application architecture

The browser reaches the application through Nginx over HTTPS. Nginx proxies requests to Gunicorn, which serves the Flask application on the EC2 loopback interface. The application uses SQLAlchemy and SQLite. Financial amounts are stored as integer paise to avoid binary floating-point currency calculations.

The application includes account-based expense and budget management, income records, savings goals and contributions, recurring schedule definitions, and financial reports/CSV export.

## Monitoring architecture

Node Exporter provides host metrics and SampleApp exposes application/sample metrics. Prometheus Agent scrapes the local targets and forwards metrics to an Amazon Managed Prometheus workspace. Grafana is used for dashboards. Monitoring and administration ports are intended to remain private.

## Recorded deployment characteristics

- AWS Region: `eu-north-1` (recorded environment)
- Compute: EC2 `t3.small`
- Operating system: Amazon Linux 2023
- Application runtime: Flask + Gunicorn
- Reverse proxy and TLS: Nginx + Let's Encrypt/Certbot
- Database: SQLite
- Administration: AWS Systems Manager Session Manager

Treat these as the characteristics of the documented environment, not as universal deployment requirements. Re-check live AWS resources before making changes.

## Recorded checks

The supplied guide records successful application health checks, Nginx syntax validation, SQLite integrity validation, Prometheus Agent health, and `node` / `sampleapp` targets reporting as up during the documented QA session.

## Outstanding validation

The guide explicitly does not claim that all browser workflows and API edge cases passed automated tests. It also identifies the following items for further verification:

- A successful database restore drill on a separate test environment
- Full browser acceptance and multi-user data-isolation tests
- CSRF rejection and unauthenticated API checks
- Grafana dashboard/data-source and alert-notification testing
- IAM least-privilege and security-group review
- Dependency vulnerability review
- Backup off-instance storage and retention policy
- Automated execution of recurring transactions (not implemented/verified in the recorded state)

## Source completeness

The guide describes application modules and deployment paths, but it is not a substitute for the actual application source tree or dependency lockfile. Add and review the live source and monitoring assets before describing this repository as a complete reproducible implementation.
