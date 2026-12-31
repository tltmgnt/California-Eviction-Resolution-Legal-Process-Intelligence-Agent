# California Eviction Resolution Agent

Dual-party California tenant/landlord case-workflow MVP, initially scoped to Santa Barbara and Los Angeles Counties. Includes structured interviews, evidence registration, append-only event history, readiness checks, and review-only worksheets.

**Not legal advice, a law firm, or a filing service.** The app does not decide legal rights, calculate deadlines, authenticate documents, or file/serve documents. Verify current law, service, deadlines, and court requirements with official sources and qualified counsel.

## Run locally
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

Open http://127.0.0.1:8000. SQLite database defaults to ./data/cases.db.

## Configuration
- DATABASE_PATH: SQLite path (default ./data/cases.db).
- APP_ACCESS_TOKEN: optional shared bearer token for API access.
- APP_ENV=production: requires APP_ACCESS_TOKEN.
- PORT: serving port (default 8000).

The shared token is not per-user authentication or party-level authorization. Do not expose this MVP publicly with real case data until identity, authorization, encryption, backups, retention controls, privacy notice, and security review are implemented.

## Tests
pip install -r requirements-dev.txt
python -m unittest discover -s tests -v

See docs/ for architecture, safety controls, and interview templates.
