# Application source status

The repository includes complete source fragments from the audited Flask application:

- `app/api.py`
- `app/api_extra.py`
- `app/extensions.py`
- `app/models.py`
- `app/models_extra.py`
- `app/views.py`
- `app/templates/index.html`
- `app/static/css/style.css`
- `app/static/js/extended.js`
- `requirements.txt`
- `wsgi.py`

The following current files are intentionally excluded because the audit contains `[REDACTED]` markers:

- `app/__init__.py`
- `app/auth.py`
- `app/static/js/app.js`

Do not silently repair these files. Restore them from an authorized complete source copy and review them before publication.

The source fragments demonstrate:

- User-scoped expense and budget APIs
- Income, savings, recurring transaction, report, and CSV APIs
- Integer-paise financial storage
- Flask-Login and Flask-WTF integration
- SQLAlchemy models

The application cannot be run from this repository until the missing files are restored.
