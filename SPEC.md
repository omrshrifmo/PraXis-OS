# PraXis OS — Living System Specification (SPEC.md)
> **Tagline:** Intelligence, made real.  
> **Core Promise:** From intent to living software.  
> **Standard:** Behavior-Driven Functional Requirements (Given / When / Then)  
> **Version:** 2.0.0  

---

## 1. Functional Requirements (FR-001 — FR-012)

### FR-001: Autonomous Specification Compilation
- **Given** an operator or AI agent submits a mission intent or natural language prompt
- **When** `kernel_compile_mission` or `praxis build` is executed
- **Then** PraXis Mind shall compile a deterministic `MISSION.yaml`, `SPEC.md`, and `UX_CONTRACT.md` containing testable Given/When/Then scenarios and zero unresolvable constraints.

### FR-002: Decoupled Multi-Package Architecture
- **Given** the 8 core packages (`praxis_os`, `praxis_mind`, `praxis_forge`, `praxis_sentinel`, `praxis_aegis`, `praxis_genesis`, `praxis_command`, `praxis_silicon`)
- **When** the static AST dependency graph is evaluated
- **Then** the package decoupling score shall be $\ge 94/100$ and Tarjan's strongly connected components algorithm shall find 0 circular dependency cycles.

### FR-003: Deterministic Code Quality & Type Safety
- **Given** all Python modules across `src/` and `tests/`
- **When** static analysis is run via `ruff check` and type verification
- **Then** zero syntax errors, zero undefined variables (`F821`), and zero unused imports shall be reported, with docstring coverage across all public functions.

### FR-004: Z3 SMT Mathematical Verification
- **Given** finite state machine DAG transitions, financial balance transactions, and distributed offline sync queues
- **When** `Z3Verifier` runs formal theorem checks
- **Then** `deadlock_freedom`, `ledger_conservation`, and `sync_idempotency` shall be mathematically verified with solver status `UNSAT` on counterexample searches.

### FR-005: Chaos Resilience & Bounded Memory
- **Given** concurrent multi-worker load bursts (10 concurrent workers, 100 HTTP requests) and malformed inputs
- **When** `kernel_simulate` or Chaos Monkey load is applied to `http://127.0.0.1:8420`
- **Then** the process peak resident set size (RSS) shall remain $\le 64\text{ MB}$, recovery shall take $< 200\text{ ms}$, and zero data corruption shall occur in SQLite WAL.

### FR-006: Accessible Multi-Viewport Browser Substrate
- **Given** the 9 HTML web suite applications in `praxis_command/web_suite/`
- **When** rendered across mobile (`375x667`), laptop (`1366x768`), and desktop (`1920x1080`) viewports
- **Then** each payload shall be strictly between $20\text{ KB}$ and $100\text{ KB}$, adhere to WCAG 2.1 AA color contrast ($\ge 4.5:1$), support dynamic RTL (`ar-EG`)/LTR (`en-US`) toggles, and contain zero banned hype vocabulary.

### FR-007: Sub-100ms Latency & Resource Efficiency
- **Given** cold invocation of CLI commands and HTTP health queries
- **When** `praxis doctor` or `GET /api/status` is executed
- **Then** CLI startup latency shall remain $\le 100\text{ ms}$, daemon idle memory shall be $\le 35\text{ MB}$, and stdio MCP server idle memory shall be $0\text{ MB}$.

### FR-008: Zero-Leak Security & Pinned Supply Chain
- **Given** git commits, working tree files, and dependency manifests
- **When** `gitleaks detect` and dependency scanners execute
- **Then** zero plaintext credentials or private keys shall be discovered, and zero unpinned wildcard (`*`) dependencies shall be present in production manifests.

### FR-009: Reproducible Release & Verified Artifacts
- **Given** a tagged release candidate (`v2.0.0`)
- **When** release verification executes
- **Then** git tags shall be clean, `CHANGELOG.md` and `llms.txt` shall be up-to-date, and compiled Android binaries (`praxis-command.apk`) shall contain verified `classes.dex` and v2 signature blocks.

### FR-010: Cryptographic Monetization Integrity
- **Given** webhook events from payment gateways (Stripe, LemonSqueezy, Paymob `ar-EG`, Fawry)
- **When** HMAC-SHA256 signatures are validated
- **Then** authentic signatures shall be accepted, tampered payloads rejected, and license keys generated with strict idempotency.

### FR-011: Sovereign Legal & PDPL/GDPR Compliance
- **Given** global distribution and Egyptian deployment
- **When** legal audits scan repository documentation and source files
- **Then** Apache-2.0 SPDX headers shall exist across `src/`, and `PRIVACY_POLICY.md` shall satisfy both EU GDPR and Egyptian Personal Data Protection Law No. 151 of 2020.

### FR-012: 60-Second Autonomous Buyer Onboarding
- **Given** a new user or downstream agent initializing a project
- **When** `ProductSynthesizer.synthesize_product()` is triggered
- **Then** a fully working, tested application with `MISSION.yaml`, `SPEC.md`, `SCHEMA.json`, `app.py`, `tests/test_app.py`, and `index.html` shall be synthesized and certified in $< 60.0\text{ seconds}$.

---

## 2. Success Criteria (SC-001 — SC-012)

| Criteria | Metric Target | Verification Method |
| :--- | :--- | :--- |
| **SC-001** | 100% requirements closure | `ProofOfDone.gate_1_specification()` |
| **SC-002** | Decoupling score $\ge 94$, 0 circular cycles | AST Tarjan SCC traversal |
| **SC-003** | Zero ruff errors, type checks pass | `ruff check src/ tests/` |
| **SC-004** | 3/3 Z3 SMT theorems mathematically proven | `z3.Solver()` check == unsat |
| **SC-005** | Peak RAM $\le 64\text{ MB}$, 100% burst survival | Chaos HTTP burst + SQLite concurrency |
| **SC-006** | 9/9 HTML apps $20\text{ KB} - 100\text{ KB}$, WCAG AA | DOM, viewport, and brand linter audit |
| **SC-007** | Startup $< 100\text{ ms}$, idle daemon $< 35\text{ MB}$ | Python import timer + `/proc/self/status` |
| **SC-008** | 0 gitleaks findings, zero wildcard deps | `gitleaks detect --no-git` |
| **SC-009** | Valid APK, clean git tags, semver | Zip entry check (`classes.dex`) |
| **SC-010** | 4/4 payment webhooks cryptographically verified | HMAC-SHA256 roundtrip test |
| **SC-011** | SPDX headers present, GDPR + Egyptian PDPL valid | Legal doc parser |
| **SC-012** | Full synthesis and onboarding completed in $< 60.0\text{s}$ | Timed end-to-end synthesizer run |
