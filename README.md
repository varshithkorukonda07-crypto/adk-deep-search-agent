# ADK Deep Search Agent

A multi-agent **deep research / prospect search** system built with the **Google Agent Development Kit (ADK)** and Gemini, designed to be deployed on **Vertex AI Agent Engine**. It takes a research question, plans the work, searches multiple sources **in parallel**, then synthesizes and validates a grounded, cited answer through a **sequential** pipeline.

> Portfolio project demonstrating agentic architecture patterns (sequential vs parallel orchestration, tool calling, grounding, and evaluation).

## Architecture

```
                 ┌──────────────────────────────────────────────┐
                 │            SequentialAgent (pipeline)          │
                 │                                                │
  query ─▶  QueryPlanner ─▶  ParallelAgent ─▶ Synthesizer ─▶ Validator ─▶ report
                 │            (fan-out)                           │
                 │        ┌───────────────┐                       │
                 │        │  WebSearcher   │                      │
                 │        │  DocSearcher   │  (run concurrently)  │
                 │        │  KBSearcher    │                      │
                 │        └───────────────┘                       │
                 └──────────────────────────────────────────────┘
```

### Why sequential AND parallel?

The core design decision in this project is **when to run agents sequentially vs in parallel**:

- **Sequential** (`SequentialAgent`) is used where each step *depends on the previous one*: the planner must run before retrieval, retrieval must finish before synthesis, and synthesis must finish before validation. State is passed forward through `output_key` so each agent builds on the last, which keeps the final answer grounded and citable.
- **Parallel** (`ParallelAgent`) is used for the *independent* retrieval subtasks: searching the web, internal documents, and the knowledge base have no dependency on each other, so running them concurrently cuts latency significantly without hurting accuracy.

Getting this balance right is what makes the system production-ready instead of a slow, brittle demo.

## Components

| Agent | Type | Role |
|---|---|---|
| `QueryPlanner` | LlmAgent | Breaks the question into sub-queries and a search plan |
| `WebSearcher` / `DocSearcher` / `KBSearcher` | LlmAgent (tool-using) | Retrieve from independent sources, run in parallel |
| `ParallelResearch` | ParallelAgent | Fan-out wrapper over the three searchers |
| `Synthesizer` | LlmAgent | Combines all retrieved context into a draft answer |
| `Validator` | LlmAgent | Checks grounding, flags unsupported claims, adds citations |
| `DeepSearchPipeline` | SequentialAgent | Orchestrates the full flow |

## Setup

```bash
pip install -r requirements.txt
export GOOGLE_API_KEY="your-gemini-api-key"      # or configure Vertex AI creds
python main.py "Find recent funding rounds for AI-native fintech startups"
```

To run against **Vertex AI** instead of the public Gemini API:

```bash
export GOOGLE_GENAI_USE_VERTEXAI=TRUE
export GOOGLE_CLOUD_PROJECT="your-gcp-project"
export GOOGLE_CLOUD_LOCATION="us-central1"
```

## Deploying to Vertex AI Agent Engine

The `DeepSearchPipeline` agent is a standard ADK agent and can be packaged and deployed to **Vertex AI Agent Engine** (managed runtime) or **Cloud Run**. See `deploy.md` for notes. In production you would swap the mock tools in `tools.py` for real connectors (e.g., an MCP tool server to **BigQuery**, **Vertex AI Vector Search** for grounding) and wire monitoring (Prometheus / Grafana) around the runner.

## Notes

- The search tools in `tools.py` are **mocked** so the pipeline runs end to end out of the box. Replace them with real retrieval (web search API, vector DB, BigQuery via MCP) for real use.
- Models default to `gemini-2.0-flash`; change `GEMINI_MODEL` in `agents.py`.
