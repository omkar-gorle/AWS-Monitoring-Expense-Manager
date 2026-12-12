# Screenshot Evidence

This folder contains public, redacted copies of genuine project screenshots. The original evidence files were not modified. The captures are historical and do not prove that the referenced resources are currently live.

## AWS Infrastructure

| File | Demonstrates | Technical information | Relevance |
|---|---|---|---|
| [aws/aws-console.png](aws/aws-console.png) | AWS Console Home | Recently visited AWS services and cost/usage widgets. The account identifier and account name were redacted from the public copy. | Documents the AWS Console context and the services used by the project. |

An infrastructure-specific EC2, VPC or security-group screenshot was not supplied. No placeholder file is included.

## Expense Manager Application

| File | Demonstrates | Technical information | Relevance |
|---|---|---|---|
| [application/expense-manager-dashboard.png](application/expense-manager-dashboard.png) | Expense Manager dashboard | Expense totals, current-month spending, transaction count, category spending, quick insights and recent transactions. The username and email address were redacted. | Provides historical evidence of the deployed application interface and dashboard behavior. |

## Grafana Monitoring Dashboard

| File | Demonstrates | Technical information | Relevance |
|---|---|---|---|
| [grafana/grafana-overview.png](grafana/grafana-overview.png) | Grafana monitoring overview | CPU utilization, memory utilization, disk utilization, network incoming/outgoing traffic, application P95 latency, request rate, HTTP status counts and application queue depth in one capture. | Shows the monitoring panels recorded together in the project dashboard. |
| [grafana/additional-01.png](grafana/additional-01.png) | Alert-rule inventory | EC2 disk, SampleApp availability, EC2 CPU and EC2 memory alert rules with folders and the Grafana-managed data source. | Documents the alert rules configured in the recorded Grafana environment. |
| [grafana/additional-02.png](grafana/additional-02.png) | Filtered alert-rule view | Alert-rule search with the `state:inactive` filter and the resulting rule list. | Documents Grafana alert-rule filtering and the recorded rule inventory. |
| [grafana/additional-03.png](grafana/additional-03.png) | Disk-utilization panel editor | A 19.8% gauge plus Node Exporter filesystem PromQL expressions for available and total bytes. | Shows how Grafana calculates and renders the disk utilization panel. |

## Missing evidence

The following exact files are not present because the corresponding screenshots were not supplied:

- `aws/infrastructure.png` — infrastructure-specific AWS resource view.
- `grafana/cpu-memory-disk.png` — separate CPU, memory and disk capture.
- `grafana/network-traffic.png` — separate network traffic capture.
- `grafana/application-latency.png` — separate application P95 latency capture.
- `grafana/request-rate.png` — separate request-rate capture.
- `grafana/http-status.png` — separate HTTP status capture.
- `grafana/queue-depth.png` — separate queue-depth capture.

The Grafana overview capture contains the metric panels listed above in one image. Separate panel captures should be added only when genuine source images are available.

## Duplicate captures omitted

- The second application dashboard capture was omitted because it was a duplicate of the selected dashboard evidence.
- The second AWS Console capture was omitted because it was a duplicate of the selected Console evidence.
