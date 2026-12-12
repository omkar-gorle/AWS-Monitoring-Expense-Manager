# Monitoring

The audit confirms a Prometheus Agent pipeline on the EC2 host.

## Components

| Component | Evidence |
|---|---|
| Node Exporter | Systemd unit uses CPU, memory, filesystem, network, load, and disk collectors |
| SampleApp | Python service exposes simulated request, latency, and queue metrics |
| Prometheus Agent | Scrapes local targets and remote-writes to AMP |
| Amazon Managed Prometheus | Remote-write destination with a workspace-specific URL |
| Grafana | Amazon Prometheus datasource plugin present; exact datasource config absent |

## Scrape configuration

The audited `prometheus.yml` uses a 30-second scrape interval:

```yaml
scrape_configs:
  - job_name: node
    static_configs:
      - targets: ['localhost:9100']
  - job_name: sampleapp
    static_configs:
      - targets: ['localhost:8000']
```

The repository provides a sanitized example with placeholders for the AWS region and AMP workspace ID.

## Metrics

The remote-write relabel rule keeps:

- `up`
- `node_cpu_seconds_total`
- `node_memory_MemTotal_bytes`
- `node_memory_MemAvailable_bytes`
- `node_filesystem_size_bytes`
- `node_filesystem_avail_bytes`
- `node_network_receive_bytes_total`
- `node_network_transmit_bytes_total`
- `node_load1`
- `node_load5`
- `node_load15`
- `sampleapp_.*`

SampleApp generates:

- `sampleapp_requests_total{status="200|500"}`
- `sampleapp_request_duration_seconds`
- `sampleapp_queue_depth`

SampleApp traffic is simulated and must not be described as real customer traffic.

## Remote write

The audited Prometheus Agent uses a workspace URL and SigV4 configuration:

```yaml
remote_write:
  - url: https://aps-workspaces.<AWS_REGION>.amazonaws.com/workspaces/<AMP_WORKSPACE_ID>/api/v1/remote_write
    sigv4:
      region: <AWS_REGION>
```

The exact workspace ID is excluded.

## Grafana

The audit shows Grafana running with the Amazon Prometheus datasource plugin. It does not include:

- Project-owned dashboard JSON
- A datasource provisioning file
- Grafana database contents
- A complete `grafana.ini`

Do not publish plugin example dashboards as project-owned dashboards.

## Historical evidence

The audit recorded health checks for Prometheus Agent and both scrape targets. The screenshots show CPU, memory, disk, network, P95 latency, request rate, HTTP status, and queue depth panels. These are historical evidence and were not revalidated.
