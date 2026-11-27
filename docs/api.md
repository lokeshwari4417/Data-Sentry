# DataSentry – REST API Specification

Interactive Swagger UI is accessible at `/docs` and ReDoc at `/redoc` when the application is running.

## 1. Authentication Endpoints

| Method | Path | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Register new user account with email, password, full name. | No |
| `POST` | `/api/auth/login` | Authenticate with email and password; returns JWT access & refresh tokens. | No |
| `POST` | `/api/auth/refresh` | Exchange valid refresh token for a fresh JWT access token. | No |
| `POST` | `/api/auth/logout` | Revoke current user session and refresh token. | Yes (Bearer) |
| `GET` | `/api/auth/me` | Retrieve profile information for authenticated user. | Yes (Bearer) |
| `POST` | `/api/auth/change-password` | Update account password by verifying current password. | Yes (Bearer) |
| `POST` | `/api/auth/forgot-password` | Initiate password recovery and receive reset authorization token. | No |
| `POST` | `/api/auth/reset-password` | Reset password using valid reset authorization token. | No |

---

## 2. Document Management Endpoints

| Method | Path | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/documents/upload` | Upload PDF, DOCX, PNG, JPG, TIFF file. Validates size (&le;25MB) and format. | Yes (Bearer) |
| `GET` | `/api/documents` | List uploaded documents with pagination (`skip`, `limit`) and search filter. | Yes (Bearer) |
| `GET` | `/api/documents/{id}` | Retrieve specific document metadata and processing status. | Yes (Bearer) |
| `DELETE` | `/api/documents/{id}` | Permanently delete document, files from disk, and all analysis records. | Yes (Bearer) |

---

## 3. Analysis & Detection Endpoints

| Method | Path | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/documents/{id}/analyze` | Execute OCR, hybrid sensitive data detection, and risk scoring. | Yes (Bearer) |
| `GET` | `/api/documents/{id}/analysis` | Retrieve analysis findings, explainable risk score, and page texts. | Yes (Bearer) |
| `POST` | `/api/documents/{id}/custom-entity` | Manually designate custom confidential string or area with live risk rescoring. | Yes (Bearer) |

---

## 4. Redaction & Verification Endpoints

| Method | Path | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/documents/{id}/redact` | Apply permanent, irreversible redaction to selected entities. | Yes (Bearer) |
| `GET` | `/api/documents/{id}/redaction` | Retrieve latest redaction job summary and download link. | Yes (Bearer) |
| `GET` | `/api/documents/{id}/download` | Download protected, permanently redacted document file. | Yes (Bearer) |
| `POST` | `/api/documents/{id}/verify` | Trigger forensic multi-layer verification suite on protected file against targets. | Yes (Bearer) |
| `GET` | `/api/documents/{id}/verification`| Retrieve verification check results, leak counts, and status. | Yes (Bearer) |

---

## 5. Reporting, Dashboard & Audit Endpoints

| Method | Path | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/documents/{id}/report` | Generate and download official PDF Privacy Audit Report. | Yes (Bearer) |
| `GET` | `/api/dashboard/overview` | Retrieve live KPI stats, risk distribution, category breakdown, recent activity. | Yes (Bearer) |
| `GET` | `/api/dashboard/activity` | Paginated audit trail stream of user security events. | Yes (Bearer) |
| `GET` | `/api/dashboard/risk-distribution` | Document risk distribution metrics across LOW, MEDIUM, HIGH, CRITICAL. | Yes (Bearer) |
| `GET` | `/api/audit/logs` | Query tamper-evident audit history for the authenticated user. | Yes (Bearer) |
| `GET` | `/api/settings` | Retrieve user preferences and retention policy configuration. | Yes (Bearer) |
| `PUT` | `/api/settings` | Update user settings (theme, default redaction style, data retention). | Yes (Bearer) |
| `DELETE` | `/api/settings/account` | Permanently delete user account, documents, and disk storage. | Yes (Bearer) |
| `GET` | `/api/health` | Service health status check. | No |
