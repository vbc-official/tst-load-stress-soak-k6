#!/usr/bin/env python3
"""Python runner and input validator for tst-load-stress-soak-k6."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "108",
  "slug": "tst-load-stress-soak-k6",
  "title": "Performance, Load, Stress, and Soak Testing with k6",
  "description": "Designs and executes k6 load, stress, spike, and soak tests with realistic traffic mixes, explicit SLO thresholds, think times, and bottleneck correlation against server metrics.",
  "category": "Testing, Debugging & Quality",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Target Environment",
      "detail": "Dedicated staging base URL, auth tokens/pool, and confirmation it is safe to load."
    },
    {
      "field": "SLOs and Thresholds",
      "detail": "Target RPS, p95/p99 latency limits (ms), and maximum allowed error rate (%)."
    },
    {
      "field": "Traffic Profile",
      "detail": "Test type (smoke, load, stress, spike, or soak), stages, and endpoint distribution."
    },
    {
      "field": "Test Data",
      "detail": "CSV/JSON pool of valid user IDs, SKUs, or queries to avoid unrealistically hitting a single cached row."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Verify Safety and Run a 1-VU Smoke Check",
      "actions": [
        "Confirm the target URL is an isolated non-production environment and server metrics dashboards are open.",
        "Run k6 with 1 VU for 30 seconds to verify scripts, auth headers, and assertions succeed with 0% errors."
      ]
    },
    {
      "stepTitle": "Model Realistic Scenarios and Thresholds",
      "actions": [
        "Configure `stages` or `ramping-arrival-rate` executors for ramp-up, steady state, and ramp-down.",
        "Set `thresholds` such as `http_req_failed: ['rate<0.01']` and `http_req_duration: ['p(95)<300']`, plus `check()` assertions on response bodies."
      ]
    },
    {
      "stepTitle": "Parameterize Inputs and Add Think Time",
      "actions": [
        "Load varied test records via `SharedArray` so DB/Redis caches experience realistic cardinality.",
        "Include `sleep(random)` think time between user steps unless intentionally testing raw arrival-rate saturation."
      ]
    },
    {
      "stepTitle": "Execute Load/Stress/Soak and Correlate Bottlenecks",
      "actions": [
        "Run the load profile while watching DB active connections, GC pauses, CPU saturation, and pod autoscaling.",
        "For soak tests, run at moderate load for an extended window to detect memory leaks or connection-pool drift."
      ]
    },
    {
      "stepTitle": "Produce Performance Report and Actionable Findings",
      "actions": [
        "Record achieved RPS, p50/p95/p99 latencies, error breakdown, and the exact saturation bottleneck.",
        "Verify k6 exits with code 0 when all SLO thresholds pass, or non-zero when thresholds are breached."
      ]
    }
  ],
  "rules": [
    "Little's Law Sanity Check: `Concurrency (VUs) = Throughput (RPS) * (ResponseTime + ThinkTime)`.",
    "Threshold Gate: Every k6 script must define explicit `thresholds` so CI/CLI fails automatically on SLO breach.",
    "Body Check Rule: Always validate response status AND expected payload fields; a fast 200 with an error JSON is still a failure."
  ],
  "pitfalls": [
    "Using `constant-vus` without `sleep()`, accidentally DoSing the server with 10x expected RPS.",
    "Hitting the same single ID in a loop, measuring only CDN/Redis cache hits instead of real DB queries.",
    "Running k6 from an underpowered client machine that saturates its own CPU/ephemeral ports and misreports server latency."
  ],
  "checklist": [
    "Versioned k6 script with `thresholds`, `check()` assertions, and `SharedArray` test data.",
    "Clean 1-VU smoke run before full load execution.",
    "Summary report with p50/p95/p99 latency, RPS, error rate, and server resource observations.",
    "Identified bottleneck and concrete tuning or scaling recommendation."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
