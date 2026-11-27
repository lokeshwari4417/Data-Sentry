# DataSentry – Database Schema & Architecture

## 1. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    USERS ||--o{ USER_SESSIONS : "authenticates"
    USERS ||--o{ DOCUMENTS : "owns"
    USERS ||--o| USER_SETTINGS : "configures"
    USERS ||--o{ AUDIT_LOGS : "generates"
    DOCUMENTS ||--o{ DOCUMENT_ANALYSES : "evaluated_by"
    DOCUMENTS ||--o{ REDACTION_JOBS : "protected_by"
    DOCUMENT_ANALYSES ||--o{ DETECTED_ENTITIES : "contains"
    REDACTION_JOBS ||--o{ REDACTION_SELECTIONS : "executes"
    REDACTION_JOBS ||--o{ VERIFICATION_RESULTS : "verified_by"

    USERS {
        string id PK "UUID"
        string email UK "Indexed, Normalized"
        string hashed_password "BCrypt Hash"
        string full_name "Nullable"
        string role "default: user"
        boolean is_active "default: true"
        datetime created_at
        datetime updated_at
    }

    USER_SESSIONS {
        string id PK "UUID"
        string user_id FK "Cascade Delete"
        string refresh_token UK "Indexed"
        datetime expires_at
        datetime created_at
    }

    DOCUMENTS {
        string id PK "UUID"
        string user_id FK "Cascade Delete"
        string original_filename "User filename"
        string stored_filename "UUID path on disk"
        string file_type "pdf, docx, png, jpg"
        int file_size "Bytes"
        string status "uploaded, analyzing, analyzed, redacted"
        datetime created_at
        datetime updated_at
    }

    DOCUMENT_ANALYSES {
        string id PK "UUID"
        string document_id FK "Cascade Delete"
        float risk_score "0.0 - 100.0"
        string risk_level "LOW, MEDIUM, HIGH, CRITICAL"
        int total_entities
        int processing_time_ms
        text extracted_text "Preview text"
        json category_breakdown "Key-value counts"
        json risk_breakdown "Scoring factors"
        int page_count
        json page_texts "Page index mapping"
        datetime created_at
    }

    DETECTED_ENTITIES {
        string id PK "UUID"
        string analysis_id FK "Cascade Delete"
        string entity_type "AADHAAR, PAN, CREDIT_CARD, etc."
        string category "Personal, Financial, Confidential, Other"
        string text "Raw detected value"
        string masked_value "Safe masked presentation"
        int start_char
        int end_char
        int page_number
        json bounding_box "{x0, y0, x1, y1}"
        float confidence "0.0 - 1.0"
        string severity "LOW, MEDIUM, HIGH, CRITICAL"
        string detection_method "VERHOEFF_REGEX, SPACY_NER, etc."
        text explanation "Explainability description"
        boolean is_custom "User added manually"
        datetime created_at
    }

    REDACTION_JOBS {
        string id PK "UUID"
        string document_id FK "Cascade Delete"
        string user_id FK "Cascade Delete"
        string output_filename "Protected file path"
        string redaction_style "SOLID_BLACK, CUSTOM_COLOR, etc."
        string custom_color "Hex code"
        string status "completed, failed"
        int entity_count
        datetime created_at
    }

    REDACTION_SELECTIONS {
        string id PK "UUID"
        string redaction_job_id FK "Cascade Delete"
        string entity_id "Optional DetectedEntity ID"
        json custom_box "Optional manual coords"
        string action "REDACT or IGNORE"
        datetime created_at
    }

    VERIFICATION_RESULTS {
        string id PK "UUID"
        string redaction_job_id FK "Cascade Delete"
        string document_id "Indexed"
        boolean passed "true if 0 remaining leaks"
        int remaining_leaks_count
        json checks_performed "List of verified checks"
        json details "Forensic extraction metadata"
        datetime verified_at
    }

    AUDIT_LOGS {
        string id PK "UUID"
        string user_id FK "Set Null on user deletion"
        string document_id "Optional document ID"
        string action "DOCUMENT_UPLOAD, REDACTION, etc."
        string status "SUCCESS, FAILURE"
        string ip_address
        json details "Sanitized action parameters"
        datetime timestamp "Indexed"
    }

    USER_SETTINGS {
        string id PK "UUID"
        string user_id FK "One-to-one, Cascade Delete"
        string theme "dark, light, system"
        string default_redaction_style "SOLID_BLACK"
        int data_retention_days "Default: 30"
        boolean auto_verify "Default: true"
        boolean mask_logs "Default: true"
        datetime created_at
        datetime updated_at
    }
```

---

## 2. Table Specifications & Index Strategy

1. **UUID Primary Keys**: All tables utilize RFC 4122 version 4 UUIDs (36 characters) to eliminate enumeration vulnerabilities.
2. **Referential Integrity**: Cascading deletes ensure that when a document or user is deleted, all temporary analyses, extracted tokens, and redaction records are purged automatically.
3. **Audit Log Isolation**: In accordance with cybersecurity principles, `AUDIT_LOGS.user_id` sets null on user deletion so the historical audit record is preserved while respecting the Right to Erasure.
4. **Performance Indexes**: High-cardinality foreign keys (`user_id`, `document_id`) and timestamps (`created_at`, `timestamp`) are indexed for fast sub-second querying on paginated dashboards.
