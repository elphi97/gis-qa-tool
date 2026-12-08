```mermaid
erDiagram
    QA_RULES ||--o{ QA_RESULTS : "defines"
    QA_RUNS ||--o{ QA_RESULTS : "produces"

    QA_RULES {
        int rule_id PK
        varchar rule_name UK
        varchar description
        varchar severity
        varchar target_layer
    }

    QA_RUNS {
        int run_id PK
        varchar layer_name
        timestamp started_at
        timestamp finished_at
        varchar status
        varchar triggered_by
    }

    QA_RESULTS {
        int result_id PK
        int run_id FK
        int rule_id FK
        varchar feature_id
        varchar detail
        timestamp created_at
    }
```