# Environment

- Interpreter: Python 3.13.7 (`/opt/homebrew/bin/python3`), project-local venv at
  `neuroadapt/.venv`. System Python (3.9.6) was not used and nothing was installed
  system-wide.
- Resolved versions (also pinned in `requirements.txt`):

| Package | Version |
|---|---|
| numpy | 2.5.5 |
| scipy | 1.18.1 |
| PyYAML | 6.0.5 |
| pytest | 9.2.0 |
| SALib | 1.6.0 |
| matplotlib | 3.11.2 |

- Create/refresh: `/opt/homebrew/bin/python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
- Test: `.venv/bin/python -m pytest`
