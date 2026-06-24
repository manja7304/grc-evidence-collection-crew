# Demo Walkthrough — GRC Evidence Collection Crew

**Pattern:** CrewAI Compliance Crew  
**Captured:** 2026-06-24 with `USE_MOCK_LLM=true` (no Docker/Ollama required)

---

## Prerequisites

```bash
cp .env.example .env   # optional for mock demo
pip install -r requirements.txt
```

---

## Step 1 — One-command demo

```bash
export USE_MOCK_LLM=true
python scripts/run_demo.py
```

This runs the same FastAPI `TestClient` path as CI — real code, real JSON output.

### Step 2 — Agent API call

```bash
curl -X POST http://localhost:8080/api/v1/agent/run \
  -H "Content-Type: application/json" \
  -d '{"query": "collect evidence for SOC2 CC6.1"}'
```

Or offline (no server):

```bash
USE_MOCK_LLM=true python scripts/run_demo.py
```

**Request (`demos/captured/request.json`):**

```json
{
  "query": "collect evidence for SOC2 CC6.1"
}
```

**Response (`demos/captured/response.json`):**

```json
{
  "answer": "GRC evidence package compiled",
  "trace": [
    {
      "agent": "Cloud Auditor",
      "findings": [
        "demo-logs-bucket"
      ]
    },
    {
      "agent": "IAM Reviewer",
      "mfa_gaps": [
        "user.demo@contoso.com"
      ]
    },
    {
      "agent": "Evidence Compiler",
      "evidence_package": {
        "cloud": {
          "agent": "Cloud Auditor",
          "findings": [
            "demo-logs-bucket"
          ]
        },
        "iam": {
          "agent": "IAM Reviewer",
          "mfa_gaps": [
            "user.demo@contoso.com"
          ]
        },
        "repo_branch_protection": {
          "main": {
            "required_reviews": 1
          }
        },
        "schema_version": "1.0"
      }
    }
  ],
  "metadata": {
    "cloud": {
      "agent": "Cloud Auditor",
      "findings": [
        "demo-logs-bucket"
      ]
    },
    "iam": {
      "agent": "IAM Reviewer",
      "mfa_gaps": [
        "user.demo@contoso.com"
      ]
    },
    "repo_branch_protection": {
      "main": {
        "required_reviews": 1
      }
    },
    "schema_version": "1.0"
  }
}
```

### Step 3 — Agent trace excerpt

```json
[
  {
    "agent": "Cloud Auditor",
    "findings": [
      "demo-logs-bucket"
    ]
  },
  {
    "agent": "IAM Reviewer",
    "mfa_gaps": [
      "user.demo@contoso.com"
    ]
  }
]
```

---

## Architecture callout (2-min video)

> CrewAI 3-agent compliance crew collecting multi-cloud audit evidence (AWS/Azure/GCP fixtures) with structured evidence bundle.

Highlight in your recording:

1. **Problem → pattern** — why this agent architecture fits the security domain
2. **Tool/trace output** — show structured JSON, not just the final answer
3. **`docs/architecture.md`** — Mermaid diagram for the close

---

## Artifacts

| File | Description |
|------|-------------|
| [`demos/captured/request.json`](captured/request.json) | API request payload |
| [`demos/captured/response.json`](captured/response.json) | Live captured response |
| [`demos/captured/trace.json`](captured/trace.json) | Agent trace array |
| [`demos/captured/terminal-session.txt`](captured/terminal-session.txt) | Terminal replay for Loom |

---

## Record your video

```bash
python scripts/run_demo.py
```

Use [`demos/RECORDING_SCRIPT.md`](RECORDING_SCRIPT.md) for shot list and narration cues.
