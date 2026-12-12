# Helper scripts

`scripts/collect_project_from_ec2.sh` collects selected files from the documented EC2 layout. It replaces IPv4 addresses, server names, certificate paths, and AMP workspace IDs with placeholders. Run it only on the intended host with authorization, then inspect every output file before committing.

The helper does not guarantee complete secret or identifier redaction. It excludes common database, environment, certificate, key, virtual-environment, and log files, but every generated file must be reviewed.
