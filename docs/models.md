# Process and system models

## AS-IS (hypothetical)
```mermaid
flowchart LR
  A[Customer contacts support] --> B[Agent records notes manually]
  B --> C[Agent searches earlier messages]
  C --> D[Agent replies]
  D --> E[Customer requests status again]
```

## TO-BE
```mermaid
flowchart LR
  A[Customer submits case] --> B{Input valid?}
  B -- No --> C[Explain validation error]
  B -- Yes --> D[Store OPEN case and event]
  D --> E[Agent reviews queue]
  E --> F[Move to IN_PROGRESS]
  F --> G[Add resolution note]
  G --> H[Resolve and record event]
  D --> I[Owner may cancel open case]
```

## State machine (UML-style)
```mermaid
stateDiagram-v2
    [*] --> OPEN
    OPEN --> IN_PROGRESS: agent
    OPEN --> CANCELLED: owner or agent
    IN_PROGRESS --> RESOLVED: agent + note
    IN_PROGRESS --> CANCELLED: agent
    RESOLVED --> [*]
    CANCELLED --> [*]
```

## Sequence
```mermaid
sequenceDiagram
    participant C as Customer
    participant API as Request API
    participant DB as SQLite
    C->>API: POST /requests
    API->>API: Validate demo actor and body
    API->>DB: Insert request + OPEN event in transaction
    DB-->>API: Request identifier
    API-->>C: 201 Created
```

## Entity relationship
```mermaid
erDiagram
    CUSTOMER ||--o{ SERVICE_REQUEST : owns
    SERVICE_REQUEST ||--|{ REQUEST_EVENT : records
    CUSTOMER {
        text customer_id PK
        text display_name
    }
    SERVICE_REQUEST {
        integer request_id PK
        text customer_id FK
        text category
        text status
    }
    REQUEST_EVENT {
        integer event_id PK
        integer request_id FK
        text actor
        text new_status
    }
```
