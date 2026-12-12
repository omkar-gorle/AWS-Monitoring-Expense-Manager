# Prometheus Agent

`prometheus.yml.example` is a sanitized copy of the audited configuration.

- Scrapes Node Exporter at `localhost:9100`.
- Scrapes SampleApp at `localhost:8000`.
- Uses a 30-second scrape interval.
- Remote-writes selected metrics to AMP using SigV4.
- Uses placeholders for the AWS region and AMP workspace ID.

The exact workspace URL and private endpoint are intentionally excluded.
