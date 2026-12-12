# Node Exporter

The audit confirms Node Exporter was run with:

- `--collector.cpu`
- `--collector.meminfo`
- `--collector.filesystem`
- `--collector.netdev`
- `--collector.loadavg`
- `--collector.diskstats`

The default collector set was disabled. The audit did not contain a separate Node Exporter configuration file; the command-line options are documented by the systemd unit template.
