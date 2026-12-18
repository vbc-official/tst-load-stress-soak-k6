import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
