# Performance, Load, Stress, and Soak Testing with k6 (Kiểm thử hiệu năng, tải, chịu tải và bền bỉ với k6)

> **Category / Danh mục:** Testing, Debugging & Quality | **Repository:** `vbc-official/tst-load-stress-soak-k6` | **License:** MIT

- **EN:** Designs and executes k6 load, stress, spike, and soak tests with realistic traffic mixes, explicit SLO thresholds, think times, and bottleneck correlation against server metrics.
- **VI:** **Kiểm thử hiệu năng, tải, chịu tải và bền bỉ với k6** - Thiết kế và chạy bài test tải, stress, spike và soak bằng k6 với lưu lượng thực tế, ngưỡng SLO rõ ràng và đối chiếu điểm nghẽn cùng chỉ số máy chủ.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Performance, Load, Stress, and Soak Testing with k6** (**Kiểm thử hiệu năng, tải, chịu tải và bền bỉ với k6**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Validating that an API or service meets latency (p95/p99) and error-rate SLOs before a major launch.
- Finding breaking points, connection-pool exhaustion, or memory leaks under sustained or burst traffic.
- Comparing performance before and after a database index, caching, or architecture change.

**Sample Prompts (EN / VI):**
- *"Use `tst-load-stress-soak-k6` to execute Performance, Load, Stress, and Soak Testing with k6 for my current project."*
- *"Áp dụng skill `tst-load-stress-soak-k6` (Kiểm thử hiệu năng, tải, chịu tải và bền bỉ với k6) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Performance, Load, Stress, and Soak Testing with k6."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Never run load tests against shared production without explicit authorization; use an isolated staging environment.
- Always define pass/fail `thresholds` (p95 latency, p99 latency, HTTP error rate) in the k6 script.
- Model realistic user behavior with randomized think times, parameterized payloads, and weighted endpoint mixes.
- Monitor server-side CPU, memory, DB connections, and queue depth alongside k6 client metrics.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Target Environment** | Dedicated staging base URL, auth tokens/pool, and confirmation it is safe to load. |
| **SLOs and Thresholds** | Target RPS, p95/p99 latency limits (ms), and maximum allowed error rate (%). |
| **Traffic Profile** | Test type (smoke, load, stress, spike, or soak), stages, and endpoint distribution. |
| **Test Data** | CSV/JSON pool of valid user IDs, SKUs, or queries to avoid unrealistically hitting a single cached row. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Target Environment": "<Dedicated staging base URL, auth tokens/pool, an>",
  "SLOs and Thresholds": "<Target RPS, p95/p99 latency limits (ms), and max>",
  "Traffic Profile": "<Test type (smoke, load, stress, spike, or soak),>",
  "Test Data": "<CSV/JSON pool of valid user IDs, SKUs, or querie>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Verify Safety and Run a 1-VU Smoke Check
  - Confirm the target URL is an isolated non-production environment and server metrics dashboards are open.
  - Run k6 with 1 VU for 30 seconds to verify scripts, auth headers, and assertions succeed with 0% errors.

### Step 2: Model Realistic Scenarios and Thresholds
  - Configure `stages` or `ramping-arrival-rate` executors for ramp-up, steady state, and ramp-down.
  - Set `thresholds` such as `http_req_failed: ['rate<0.01']` and `http_req_duration: ['p(95)<300']`, plus `check()` assertions on response bodies.

### Step 3: Parameterize Inputs and Add Think Time
  - Load varied test records via `SharedArray` so DB/Redis caches experience realistic cardinality.
  - Include `sleep(random)` think time between user steps unless intentionally testing raw arrival-rate saturation.

### Step 4: Execute Load/Stress/Soak and Correlate Bottlenecks
  - Run the load profile while watching DB active connections, GC pauses, CPU saturation, and pod autoscaling.
  - For soak tests, run at moderate load for an extended window to detect memory leaks or connection-pool drift.

### Step 5: Produce Performance Report and Actionable Findings
  - Record achieved RPS, p50/p95/p99 latencies, error breakdown, and the exact saturation bottleneck.
  - Verify k6 exits with code 0 when all SLO thresholds pass, or non-zero when thresholds are breached.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Little's Law Sanity Check: `Concurrency (VUs) = Throughput (RPS) * (ResponseTime + ThinkTime)`.
- Threshold Gate: Every k6 script must define explicit `thresholds` so CI/CLI fails automatically on SLO breach.
- Body Check Rule: Always validate response status AND expected payload fields; a fast 200 with an error JSON is still a failure.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Using `constant-vus` without `sleep()`, accidentally DoSing the server with 10x expected RPS.
- [!] Hitting the same single ID in a loop, measuring only CDN/Redis cache hits instead of real DB queries.
- [!] Running k6 from an underpowered client machine that saturates its own CPU/ephemeral ports and misreports server latency.

### Verification Checklist
- [ ] Versioned k6 script with `thresholds`, `check()` assertions, and `SharedArray` test data.
- [ ] Clean 1-VU smoke run before full load execution.
- [ ] Summary report with p50/p95/p99 latency, RPS, error rate, and server resource observations.
- [ ] Identified bottleneck and concrete tuning or scaling recommendation.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/tst-load-stress-soak-k6.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\tst-load-stress-soak-k6` (Windows) or `~/.gemini/config/plugins/tst-load-stress-soak-k6` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/tst-load-stress-soak-k6/` into `.agents/skills/tst-load-stress-soak-k6` or `.claude/skills/tst-load-stress-soak-k6`.

### Repository Layout / Cấu trúc tệp
```text
tst-load-stress-soak-k6/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/tst-load-stress-soak-k6/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
