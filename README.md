# CryptoFi LangGraph Orchestrator

This repository contains the Enterprise-grade LangGraph Orchestrator for CryptoFi. It acts as the central intelligence ("Dimagh") that controls various tools across the CryptoFi ecosystem.

## Architecture

This project follows a **Modular Monolith** pattern:
- `src/agent/`: Contains the LangGraph configuration, memory state (`state.py`), and the main workflow (`graph.py`).
- `src/tools/`: Contains modular, decoupled tool definitions for platform integrations (GCP, GitHub, ClickUp, Vercel, Firebase).
- `src/core/`: Contains environment and configuration management.
- `docs/`: Contains visual architectures and documentation.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Configure Environment:
   Copy `.env.example` to `.env` and fill in your `ARCADE_API_KEY` and LLM provider keys.
3. LangSmith:
   The project is configured for LangSmith tracing via `langgraph.json` and `.env` settings.

## Security

- All destructive actions are protected by a **Human-in-the-loop** breakpoint (`interrupt_before=["action"]`).
- Secrets are NEVER hardcoded. They are managed via environment variables.
