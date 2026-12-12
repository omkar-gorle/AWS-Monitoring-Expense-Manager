# Grafana

The audit confirms Grafana ran with the Amazon Prometheus datasource plugin. It does not include:

- A project-owned dashboard export
- A datasource provisioning file
- Grafana database contents
- A complete `grafana.ini`

The audit's `grafana.ini` was excluded because it contains potential secret fields. Plugin example dashboards were excluded as unrelated default content.

Project-owned dashboards should be exported separately after review and sanitized before publication.
