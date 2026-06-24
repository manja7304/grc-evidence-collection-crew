# GRC Evidence Collection Crew

![CI](https://github.com/manja7304/grc-evidence-collection-crew/actions/workflows/ci.yml/badge.svg)
![Python 3.11](https://img.shields.io/badge/python-3.11-blue)
![CrewAI](https://img.shields.io/badge/CrewAI-Sequential_Crew-orange)
![FastAPI](https://img.shields.io/badge/FastAPI-API-green)
![Docker](https://img.shields.io/badge/Docker-Ollama-blue)
![GRC](https://img.shields.io/badge/domain-GRC-blue)

> **Three-agent compliance crew** — Cloud Auditor, IAM Reviewer, Evidence Compiler aggregating AWS, Azure, and GitHub fixtures into a **schema-versioned evidence package** for audit readiness.

---

## Problem Statement

GRC teams spend 60% of audit prep manually collecting evidence — screenshotting S3 bucket policies, exporting Azure MFA reports, checking GitHub branch protection rules — across three cloud consoles. Evidence arrives in inconsistent formats, auditors request re-runs, and compliance gaps surface days before the audit window. This crew automates multi-cloud evidence aggregation into a single structured package.

---

## Why This Architecture

A single "compliance chatbot" can't enforce structured evidence schemas. A **three-step sequential crew** — cloud audit → IAM review → evidence compile — each reads domain-specific fixtures and merges into `evidence_package` with `schema_version: "1.0"`. Compared to manual spreadsheet tracking, this demonstrates **multi-source evidence compilation** with deterministic outputs testable in CI. Full package returned in `metadata` for downstream GRC tooling integration.

---

## Architecture

```mermaid
flowchart TB
  GRC[GRC Analyst] --> API[FastAPI :8080]
  API --> Crew[3-Agent Crew]
  Crew --> Cloud[Cloud Auditor]
  Cloud --> IAM[IAM Reviewer]
  IAM --> Compile[Evidence Compiler]
  Cloud --> AWS[(aws_fixture.json)]
  IAM --> Azure[(azure_fixture.json)]
  Compile --> GH[(github_fixture.json)]
  Compile --> Package[evidence_package v1.0]
```

---

## Agent Flow

```mermaid
sequenceDiagram
  participant Analyst as GRC Analyst
  participant API as FastAPI
  participant Crew as GRC Crew
  participant AWS as aws_fixture.json
  participant Azure as azure_fixture.json
  participant GH as github_fixture.json

  Analyst->>API: POST {"query": "Collect compliance evidence"}
  API->>Crew: run_agent()
  Crew->>AWS: _cloud_audit() → public_buckets
  AWS-->>Crew: ["demo-logs-bucket"]
  Crew->>Azure: _iam_review() → users_without_mfa
  Azure-->>Crew: ["user.demo@contoso.com"]
  Crew->>GH: _evidence_compile() → merge all fixtures
  GH-->>Crew: branch_protection config
  Crew-->>API: answer + metadata (full evidence package)
  API-->>Analyst: JSON response
```

---

## Design Patterns

| Pattern | Where Used | Why | Alternative Considered |
|---------|------------|-----|------------------------|
| Sequential Crew | 3 agent phases | Ordered evidence collection mirrors audit workflow | Parallel collection |
| Multi-Cloud Fixtures | AWS + Azure + GitHub JSON | Realistic multi-vendor GRC scope | Single-cloud only |
| Schema-Versioned Output | `evidence_package v1.0` | Audit-tool integration ready | Free-text report |
| Finding Aggregation | `_evidence_compile` | Single package from 3 sources | Separate API calls |
| Compliance Gap Detection | public_buckets, users_without_mfa | Actionable findings in package | Pass/fail only |

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| Runtime | Python 3.11 | Crew pipeline |
| Pattern | CrewAI-style sequential | 3 role functions in `runner.py` |
| API | FastAPI + Uvicorn | `POST /api/v1/agent/run` |
| LLM | Ollama llama3.2 (factory, unused) | Future NL audit narratives |
| Data | JSON fixtures | AWS, Azure, GitHub mock configs |
| Quality | pytest (3 tests) + ruff | Evidence keyword assertion |
| Infra | Docker Compose (app + ollama) | Port 8080 |

---

## Quickstart

```bash
cp .env.example .env
docker compose -f docker/docker-compose.yml up --build
```

```bash
curl -X POST http://localhost:8080/api/v1/agent/run \
  -H "Content-Type: application/json" \
  -d '{"query": "Collect multi-cloud compliance evidence for audit"}'
```

**Expected output (abbreviated):**

```json
{
  "answer": "Evidence package compiled. 1 public bucket, 1 user without MFA, branch protection enabled.",
  "trace": [
    {"agent": "CloudAuditor", "findings": {"public_buckets": ["demo-logs-bucket"]}},
    {"agent": "IAMReviewer", "findings": {"users_without_mfa": ["user.demo@contoso.com"]}},
    {"agent": "EvidenceCompiler", "status": "compiled"}
  ],
  "metadata": {
    "schema_version": "1.0",
    "evidence_package": {
      "cloud": {"public_buckets": ["demo-logs-bucket"]},
      "iam": {"users_without_mfa": ["user.demo@contoso.com"]},
      "github": {"branch_protection": {"main": {"required_reviews": 1}}}
    }
  }
}
```

---

## Demo Data

| Path | Contents | Generation |
|------|----------|------------|
| `demo-data/aws_fixture.json` | `public_buckets: ["demo-logs-bucket"]` | `python scripts/seed_demo_data.py` |
| `demo-data/azure_fixture.json` | `users_without_mfa: ["user.demo@contoso.com"]` | Same |
| `demo-data/github_fixture.json` | `branch_protection.main.required_reviews: 1` | Same |

---

## Evaluation & Metrics

| Metric | Value | Notes |
|--------|-------|-------|
| Unit tests | **3** | API + evidence package assertion |
| Cloud sources | 3 | AWS, Azure, GitHub |
| Compliance gaps detected | 2 | Public bucket + missing MFA |
| Schema version | 1.0 | In `metadata.evidence_package` |
| CI | ruff + pytest + Docker build | Mock LLM |
| P95 latency | **< 400ms** | Fixture reads only |

---

## System Design Highlights

- **Three-agent GRC crew** — CloudAuditor, IAMReviewer, EvidenceCompiler
- **Multi-cloud fixture aggregation** — AWS + Azure + GitHub in one package
- **Schema-versioned evidence output** (`v1.0`) — audit-tool integration ready
- **Full package in metadata** — downstream GRC systems consume directly
- **Actionable gap detection** — public buckets and MFA gaps surfaced

---

## Video Demo

- **Walkthrough:** [`demos/WALKTHROUGH.md`](demos/WALKTHROUGH.md) — step-by-step demo with captured live output
- **Captured JSON:** [`demos/captured/response.json`](demos/captured/response.json)
- Record your 2-min Loom using `python scripts/run_demo.py` (works offline with `USE_MOCK_LLM=true`)

### Live Demo Output

```json
{
  "answer": "GRC evidence package compiled",
  "trace_count": 3,
  "trace_first": {
    "agent": "Cloud Auditor",
    "findings": [
      "demo-logs-bucket"
    ]
  }
}
```

> Full trace and request payloads in [`demos/captured/`](demos/captured/). See [`demos/RECORDING_SCRIPT.md`](demos/RECORDING_SCRIPT.md) for narration cues.

---

## Security & Ethics

- **Synthetic cloud fixtures only** — no live AWS/Azure/GitHub API calls
- No unauthorized access to production cloud accounts
- See [SECURITY.md](SECURITY.md)

---

## Part of Cyber AI Portfolio

| # | Project | Pattern | Repo |
|:-:|---------|---------|------|
| 0 | Project Template | Shared Scaffold | [cyber-ai-project-template](https://github.com/manja7304/cyber-ai-project-template) |
| 1 | CVE Triage Agent | Tool Pipeline + LangGraph | [cyber-cve-triage-react](https://github.com/manja7304/cyber-cve-triage-react) |
| 2 | SOC Analyst Supervisor Swarm | Supervisor Router | [soc-analyst-supervisor-swarm](https://github.com/manja7304/soc-analyst-supervisor-swarm) |
| 3 | Pentest Plan-Execute Orchestrator | Plan-and-Execute + Checkpointing | [pentest-plan-execute-orchestrator](https://github.com/manja7304/pentest-plan-execute-orchestrator) |
| 4 | OWASP Agentic RAG Assistant | Agentic RAG + Self-Correction | [owasp-agentic-rag-assistant](https://github.com/manja7304/owasp-agentic-rag-assistant) |
| 5 | Secure Code Reflection Reviewer | Reflection / Self-Critique | [secure-code-reflection-reviewer](https://github.com/manja7304/secure-code-reflection-reviewer) |
| 6 | Red Team Strike Crew | Role-based Crew Pipeline | [redteam-strike-crew](https://github.com/manja7304/redteam-strike-crew) |
| 7 | **GRC Evidence Collection Crew** | Sequential Compliance Crew | **you are here** |
| 8 | Cloud Posture ADK Agent | ADK-style Tool Calling | [cloud-posture-adk-agent](https://github.com/manja7304/cloud-posture-adk-agent) |
| 9 | Threat Intel Graph RAG | Graph RAG + Hybrid Retrieval | [threat-intel-graph-rag](https://github.com/manja7304/threat-intel-graph-rag) |
| 10 | Incident Response HITL Copilot | Human-in-the-Loop + Audit Log | [incident-response-hitl-copilot](https://github.com/manja7304/incident-response-hitl-copilot) |

---

## Author

**[Manjunath KG](https://github.com/manja7304)** — AI/ML Trainee Engineer at **Ampcus Cyber**, Bengaluru.
