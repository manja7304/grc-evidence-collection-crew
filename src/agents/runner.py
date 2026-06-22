"""GRC evidence collection crew pipeline."""

from __future__ import annotations

import json
from pathlib import Path

DEMO = Path(__file__).resolve().parent.parent.parent / "demo-data"


def _cloud_audit() -> dict:
    aws = json.loads((DEMO / "aws_fixture.json").read_text(encoding="utf-8"))
    return {"agent": "Cloud Auditor", "findings": aws.get("public_buckets", [])}


def _iam_review() -> dict:
    azure = json.loads((DEMO / "azure_fixture.json").read_text(encoding="utf-8"))
    return {"agent": "IAM Reviewer", "mfa_gaps": azure.get("users_without_mfa", [])}


def _evidence_compile(cloud: dict, iam: dict) -> dict:
    github = json.loads((DEMO / "github_fixture.json").read_text(encoding="utf-8"))
    return {
        "agent": "Evidence Compiler",
        "evidence_package": {
            "cloud": cloud,
            "iam": iam,
            "repo_branch_protection": github.get("branch_protection", {}),
            "schema_version": "1.0",
        },
    }


def run_agent(query: str, context: dict | None = None) -> dict:
    trace = []
    c = _cloud_audit()
    trace.append(c)
    i = _iam_review()
    trace.append(i)
    e = _evidence_compile(c, i)
    trace.append(e)
    return {"answer": "GRC evidence package compiled", "trace": trace, "metadata": e["evidence_package"]}
