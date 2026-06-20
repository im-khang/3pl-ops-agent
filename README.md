# 3PL Ops Agent

Prototype agent for logistics reporting using Google ADK 2.0 Workflow API.

## Setup

```bash
cd 3pl-ops-agent
agents-cli install
```

## Run interactively

```bash
agents-cli playground
```

Or one-shot:

```bash
agents-cli run "What are the on-time delivery rates per carrier?"
```

## Evaluate

```bash
agents-cli eval generate
agents-cli eval grade
```

## Notes
- Data source: `e13_excel_case_on_3pl_performance_management.xlsx` (must exist at the hardcoded path).
- Uses Vertex AI by default if `gcloud auth` is active; otherwise set `GOOGLE_API_KEY` for AI Studio.
