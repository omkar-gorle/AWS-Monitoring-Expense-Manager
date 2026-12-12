# Nginx

`expense-manager.conf.example` preserves the audited site structure:

- HTTP to HTTPS redirect
- ACME challenge location
- TLS termination
- Loopback proxy to Gunicorn
- `/metrics` blocked
- Security headers

The domain and certificate path use `example.com`; the Gunicorn target uses `127.0.0.1:5000`.
