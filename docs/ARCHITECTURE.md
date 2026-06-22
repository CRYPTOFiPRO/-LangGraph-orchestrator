# Architecture Documentation

This document describes the flow and structure of the CryptoFi LangGraph Orchestrator.
It is auto-updated as the code evolves.

## Agent Brain (LangGraph Flow)

```mermaid
graph TD
    A[Start] --> B(Think Node)
    B --> C{Decision}
    C -->|Use GCP Tool| D[GCP Node]
    C -->|Use GitHub Tool| E[GitHub Node]
    C -->|Use ClickUp Tool| F[ClickUp Node]
    C -->|Dangerous Action| G[Human Approval Needed]
    G -->|Approved| H(Execute Action)
    G -->|Rejected| I(Abort)
    D --> B
    E --> B
    F --> B
    H --> B
    I --> B
```

## Folder Structure (Modular Monolith)
- `src/agent/`: Contains the LangGraph configuration, memory state, and main prompt.
- `src/tools/`: Contains modular files for each specific platform integration (e.g., ClickUp, GCP).
- `src/core/`: Contains environment loading and custom logger configurations.
