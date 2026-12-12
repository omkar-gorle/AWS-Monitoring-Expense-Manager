# SampleApp

`app.py.example` is a sanitized copy of the audited SampleApp source. Private bind addresses were replaced with `127.0.0.1`.

The service generates simulated requests, latency, errors, and queue depth. It is not real customer traffic.

It exposes:

- Prometheus metrics on port 8000
- A browser dashboard on port 8080
- A JSON statistics endpoint at `/api/stats`
- A health endpoint at `/health`

The audit did not include a version-pinned dependency manifest. `requirements.txt` lists the imported `prometheus-client` dependency without a captured version.
