A fictional support-case digitalization initiative, connecting requirements, process models, API design, database design and executable acceptance tests. No real customer or banking transaction data is used.

Case study
Replace fragmented support notes with a traceable service-request lifecycle. The demo handles support requests only, not movements of money or actual account information.

| Deliverable | Location |
| Requirements and user stories | [docs/requirements.md](docs/requirements.md) |
| Process, state, sequence and ER diagrams | [docs/models.md](docs/models.md) |
| Requirements-to-test traceability | [docs/uat.csv](docs/uat.csv) |
| API specification and Postman collection | [docs/openapi.json](docs/openapi.json), [docs/postman_collection.json](docs/postman_collection.json) |
| Relational design | [sql/schema.sql](sql/schema.sql) |
| Prototype and tests | app.py, tests/ |

Run
Python 3.11+:
```bash
python -m venv .venv
# Activate: source .venv/bin/activate (macOS/Linux) or .venv\Scripts\activate (Windows)
pip install -r requirements.txt
python -m unittest discover -s tests -v
uvicorn app:app --reload
```
Open http://127.0.0.1:8000/docs for interactive Swagger documentation. Demo role headers: customer C001 or C002, agent A001. Import the Postman collection for a scripted workflow.

```bash
curl -X POST http://127.0.0.1:8000/requests -H "X-Role: customer" -H "X-Actor: C001" -H "Content-Type: application/json" -d '{"category":"statement","description":"Request a demo statement copy"}'
```

Key analyst decisions
Documented role boundaries, validated state transitions, atomic event logging and a traceability matrix. SQLite makes the prototype portable; API headers simulate roles only and are deliberately unsuitable for production authentication. No production or user-research claim is made.

Portfolio provenance
AI-assisted educational case study. Review the code, assumptions, and results before presenting it. No claim of client work or real deployment is made.
