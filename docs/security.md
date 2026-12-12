# Security

This document supplements the root [SECURITY.md](../SECURITY.md) with project-specific controls and publication checks.

## Public exposure

- The browser-facing application endpoint should be the only public service.
- Keep Gunicorn, Prometheus, Node Exporter, SampleApp and Grafana private.
- Do not expose SSH publicly.
- Use AWS Systems Manager Session Manager for administrative access where possible.
- Restrict security-group ingress to the minimum required ports and sources.

## Secrets and configuration

Use environment variables or a managed secret store for:

- Flask session secret
- Database configuration
- API tokens
- Monitoring credentials
- TLS certificate or private-key references

Never commit populated `.env` files, AWS credentials, private keys, certificates, database files or backups.

The repository's `.env.example` contains variable names and placeholders only.

## AWS identifiers

Before publishing configuration or screenshots, remove or redact:

- AWS account IDs
- IAM principal identifiers
- EC2 instance IDs
- VPC, subnet and security-group IDs
- Public and private IP addresses
- Domain names and certificate paths
- Amazon Managed Prometheus workspace IDs
- Grafana organization, folder or datasource identifiers

The public AWS Console screenshot has the account identifier and account name redacted. The public application dashboard has the username and email address redacted.

## Application security

The repository does not contain the Flask source, so security controls cannot be verified. Before production use, review:

- Authentication and session configuration
- Password storage and reset flow
- CSRF protection
- Authorization and multi-user isolation
- Secure cookie settings
- SQLAlchemy query construction
- File upload or export behavior
- Dependency vulnerabilities
- Error handling and logging

Do not claim that these controls are implemented until the source is present and tested.

## Publication review

Before every commit:

1. Inspect `git status` and the staged diff.
2. Search for credentials, tokens, private keys and populated environment files.
3. Search for account IDs, resource IDs, IP addresses and workspace identifiers.
4. Review screenshots for personal information and financial data.
5. Confirm databases, backups, logs and TLS material are ignored.
6. Review the collection helper output before committing it.

If a secret is exposed, revoke or rotate it immediately. Deleting a secret in a later commit does not remove it from history.
