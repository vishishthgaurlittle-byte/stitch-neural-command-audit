# KAATYA — Phase 5 Gate 2 Decision Register

**Repository:** `vishishthgaurlittle-byte/stitch-neural-command-audit`  
**Branch:** `main`  
**Baseline Commit:** `62876853b6491bbdfdd3a3ec4f541871cd3e764e`  
**Gate 2 Status:** `NOT PASSED` (8 unresolved Gate 2 user decisions remain `PROPOSED`)

---

## 1. Purpose

This register separates **already user-approved design decisions** (`APPROVED — DESIGN ONLY`) from **unresolved Gate 2 engineering and policy choices** (`PROPOSED`) derived from `DEC5B06_ENGINEERING_SPECIFICATION.md` and Gate 0 planning documents.

No item marked `PROPOSED` may be treated as approved or implemented until explicitly confirmed by the user.

---

## 2. Previously Approved Decisions (`APPROVED — DESIGN ONLY`)

| Decision ID | Summary | Status | Implementation Status |
|---|---|---|---|
| `DEC-5B-03` | Storage quota allocation: `400 MiB` ordinary operational allocation + `100 MiB` reserved security audit allocation (`500 MiB` combined quota) | `APPROVED` (Design Only) | `NOT AUTHORIZED` |
| `DEC-5B-05` | Runtime directory & sidecar access model: **Option C** (restricted DACL isolating `RUN_DIR` and child artifacts to current user / `SYSTEM` / `Administrators` with protected DACL) | `APPROVED` (Design Only) | `NOT AUTHORIZED` |
| `DEC-5B-06` | Security-audit-reserve exhaustion policy: (1) warn before `100 MiB` reserve is full; (2) never silently delete security audit records; (3) temporarily block security-sensitive actions requiring unavailable audit recording; (4) continue safe ordinary functionality wherever possible; (5) alert user on logging failure or reserve exhaustion | `APPROVED` (Design Only) | `NOT AUTHORIZED` |

---

## 3. Unresolved Gate 2 User Decisions (`PROPOSED` — Awaiting User Approval)

All eight items below are `PROPOSED` in `DEC5B06_ENGINEERING_SPECIFICATION.md` and require explicit user decision before Gate 2 can pass or `WP-5B-01` / `WP-5B-06` implementation can be authorized:

| Gate 2 Choice ID | Topic | Proposed Specification | Status | Decision Required From User |
|---|---|---|---|---|
| `G2-DEC-01` | Pre-exhaustion warning thresholds | Tiered warnings at **`75%`** (`75 MiB`) and **`90%`** (`90 MiB`) of the `100 MiB` security audit reserve | `PROPOSED` | Confirm `75%` / `90%` thresholds or specify alternatives |
| `G2-DEC-02` | Action classification (Class M vs. Class O) | Classify security-sensitive operations as **Class M** (mandatory audit; temporarily blocked if audit unavailable) and safe ordinary features—specifically including **pure local chat**—as **Class O** (continues when audit reserve is full) | `PROPOSED` | Confirm Class M / Class O boundary and that pure local chat remains Class O |
| `G2-DEC-03` | Logger failure alerting & fallback behavior | Emit explicit user-visible alert on write/flush/rotation failure and transition Class M actions to temporarily blocked while preserving Class O where safe | `PROPOSED` | Confirm alerting surface and failure-mode fallback behavior |
| `G2-DEC-04` | Recovery hysteresis threshold | Require security audit reserve usage to drop to or below **`95 MiB`** (`95%`) before lifting temporary Class M blocks (prevents oscillation at `100 MiB`) | `PROPOSED` | Confirm `95 MiB` recovery hysteresis or specify alternative |
| `G2-DEC-05` | Emergency in-memory ring buffer | Maintain a bounded **`64–128`** entry in-memory emergency buffer for critical failure/exhaustion diagnostics when disk audit logging is unavailable | `PROPOSED` | Confirm `64–128` entry ring buffer sizing and non-persistence scope |
| `G2-DEC-06` | `90-day` retention vs. non-silent deletion | Enforce **`90-day`** minimum retention alignment without silent deletion inside the `100 MiB` reserve | `PROPOSED` | Confirm `90-day` retention window and non-silent deletion rule |
| `G2-DEC-07` | `>90-day` auto-purge authorization | Permit automatic purge of records older than **`90 days`** **only with explicit user approval** (never silent by default) | `PROPOSED` | Approve or reject optional `>90-day` auto-purge policy |
| `G2-DEC-08` | Remaining engineering specification details | Finalize remaining `DEC5B06_ENGINEERING_SPECIFICATION.md` implementation parameters (UI alert format, log rotation boundaries, and state-transition telemetry) | `PROPOSED` | Confirm remaining engineering details for implementation readiness |

---

## 4. Decision Rules for Gate 2

1. None of `G2-DEC-01` through `G2-DEC-08` may be assumed approved by default.
2. Approval of Gate 2 decisions remains **design-only** until a separate, explicitly scoped implementation authorization is granted by the user.
