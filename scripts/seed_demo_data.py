#!/usr/bin/env python3
import json
from pathlib import Path
DEMO = Path(__file__).resolve().parent.parent / "demo-data"
DEMO.mkdir(parents=True, exist_ok=True)
(DEMO / "aws_fixture.json").write_text(json.dumps({"public_buckets": ["demo-logs-bucket"]}, indent=2))
(DEMO / "azure_fixture.json").write_text(json.dumps({"users_without_mfa": ["user.demo@contoso.com"]}, indent=2))
(DEMO / "github_fixture.json").write_text(json.dumps({"branch_protection": {"main": {"required_reviews": 1}}}, indent=2))
print("Seeded GRC fixtures")
