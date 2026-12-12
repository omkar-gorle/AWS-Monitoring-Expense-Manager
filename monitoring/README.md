# Monitoring

The audit confirms:

- Node Exporter
- Prometheus Agent
- SampleApp
- Amazon Managed Prometheus
- Grafana

The repository includes:

- `prometheus/prometheus.yml.example`
- `sample-app/app.py.example`
- `sample-app/requirements.txt`
- `node-exporter/README.md`
- `grafana/README.md`

The Prometheus configuration uses local scrape targets and a placeholder AMP remote-write URL. SampleApp traffic is simulated.

The audit's `grafana.ini` and plugin example dashboards are excluded. No project-owned Grafana dashboard JSON was available.
