::: mermaid
flowchart TD
    %% Colorful node styling
    classDef start fill:#FF6B6B,stroke:#E55555,stroke-width:2px,color:#2d3436
    classDef process fill:#4ECDC4,stroke:#45B7B8,stroke-width:2px,color:#2d3436
    classDef search fill:#45B7D1,stroke:#3498DB,stroke-width:2px,color:#2d3436
    classDef research fill:#96CEB4,stroke:#74B9A0,stroke-width:2px,color:#2d3436
    classDef save fill:#FFEAA7,stroke:#FDCB6E,stroke-width:2px,color:#2d3436
    classDef decision fill:#FD79A8,stroke:#E84393,stroke-width:2px,color:#2d3436
    classDef followup fill:#A29BFE,stroke:#6C5CE7,stroke-width:2px,color:#2d3436
    classDef complete fill:#00B894,stroke:#00A085,stroke-width:2px,color:#2d3436

    A[🎯 Input Topic]:::start --> B[🔍 Generate Queries]:::process
    B --> C[🔎 Run Search Tool]:::search
    C --> D[📊 Research with Results]:::research
    D --> E[💾 Save in Journal]:::save
    E --> F{🤔 Do Follow Up?}:::decision

    F -->|✅ Yes| G[📖 Load from Journal]:::followup
    G --> H[🔍 Generate Follow-up Query]:::process
    H --> I[🔎 Run Search Tool]:::search
    I --> J[📊 Research with Result]:::research
    J --> K[💾 Save in Journal]:::save
    K --> L[🎉 Complete]:::complete

    F -->|❌ No| L[🎉 Complete]:::complete
:::