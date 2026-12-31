# Architecture

FastAPI serves a browser UI and JSON API. SQLite stores case metadata, role-specific answers, evidence records, and case events. The event table is append-only, enforced by SQLite triggers. The workflow is deterministic; no external LLM, OCR, legal-research crawler, e-filing, or attorney-client relationship is included.

API: GET /health; GET /api/config; GET /api/questions/{tenant|landlord}; POST /api/cases; GET /api/cases; GET /api/cases/{id}; POST /api/cases/{id}/answers; POST /api/cases/{id}/evidence; POST /api/cases/{id}/events; GET /api/cases/{id}/readiness; GET /api/cases/{id}/worksheet.

Future work: per-user identity and case-level authorization; encrypted file storage and malware scanning; OCR with page citations; versioned primary-law retrieval; independently tested deadline engine; official-form field mapping; attorney review and consent workflows.
