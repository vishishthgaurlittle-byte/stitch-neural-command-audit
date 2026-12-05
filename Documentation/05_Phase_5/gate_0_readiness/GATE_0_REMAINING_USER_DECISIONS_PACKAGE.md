# KAATYA Phase 5 — Gate 0 Consolidated User Decision Package (`DEC-5B-01`, `DEC-5B-02`, `DEC-5B-04`)

**Document ID:** `P5-GATE0-DEC-PKG-001`  
**Repository:** `vishishthgaurlittle-byte/stitch-neural-command-audit` (`main`)  
**Date:** `2026-12-05`  
**Gate 0 Status:** **`NOT PASSED`**  
**Gate 1 Status:** **`CLOSED — ACCEPTED WITH OBSERVATION`** (`62876853b6491bbdfdd3a3ec4f541871cd3e764e`, `OBS-G1-01`)  
**Gate 2 Status:** **`NOT PASSED`** *(Design-policy decisions `G2-DEC-01`–`07` are `USER APPROVED — DESIGN POLICY ONLY`)*  
**Work Packages `WP-5B-01` through `WP-5B-07`:** **`NOT AUTHORIZED`**  
**Document Scope:** Documentation and analysis only. **No proposed default in this document is user-approved, and nothing here authorizes implementation, runtime testing, model selection, or numeric memory-reserve selection.**

---

## 1. Purpose & Preserved Governance Baseline

Three Gate 0 user decisions remain unresolved (`USER DECISION REQUIRED`):
1. **`DEC-5B-01`** — SQLite anti-rollback / trust-anchor strategy (blocks `WP-5B-05`; indirectly affects `WP-5B-07` ledger claims).
2. **`DEC-5B-02`** — Cloud image-generation spending policy (scoped to `WP-5B-07` only).
3. **`DEC-5B-04`** — `EventRouter` deferred queue depth / TTL (blocks `WP-5B-05`).

All prior approved decisions remain preserved unchanged:
- **`DEC-5B-03`:** `90-day` retention, `25 MiB` max individual log file, `500 MiB` total quota (`400 MiB` operational + `100 MiB` security audit reserve).
- **`DEC-5B-05`:** `Option C` protected DACL (Current KAATYA user, `SYSTEM`, `Administrators`; inheritance disabled; explicit ACEs only; no broad-access ACEs).
- **`DEC-5B-06`:** All six security audit-reserve exhaustion safeguards.
- **`G2-DEC-01`–`07`:** All seven Gate 2 policies **`USER APPROVED — DESIGN POLICY ONLY`** (`75 MiB`/`90 MiB` warnings; Class M vs. Class O ordinary local chat without tools; fail-closed Class M + no `%TEMP%` fallback + `SCR-11`/Top Bar alerts; event-triggered recovery + DACL revalidation + `< 95 MiB`; `64`-entry redacted diagnostic buffer + serialized single-writer + single fixed overflow flag; `400 MiB` operational alert/throttle + archive-before-early-removal; explicit per-purge approval for `> 90-day` security audit records). *(Synthetic `AuditCapacityRestored` write remains a proposed engineering mechanic, not approved policy.)*
- **`UD-MP4B-001`–`005`:** Alternative B Coordinator residency approved (lifecycle validation `OUTSTANDING`); test-first memory policy approved (no numeric reserve approved); test-all-three Coordinator candidates approved (all 3 tested; final model not selected); review security plan before building; hybrid online-first / local-later image generation.

---

## 2. `DEC-5B-01` — SQLite Anti-Rollback & Trust-Anchor Strategy

### 2.1 Decision ID & Exact Question Requiring User Approval
- **Decision ID:** `DEC-5B-01`
- **Exact Question:** Which integrity, origin-authenticity, and anti-rollback trust-anchor tier should govern KAATYA's SQLite state store (`WP-5B-05` Alternative B checkpoints and `WP-5B-07` local budget ledger) for v1 on Windows 10?

### 2.2 Current Status & Why It Remains Unresolved
- **Status:** **`PENDING USER APPROVAL`** (`USER DECISION REQUIRED`).
- **Why Unresolved:** `SEC-SC-19-PROPOSED` is explicitly marked `ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN`, and TPM 2.0 feasibility (`DEP-5B-04`) is **`UNVERIFIED`**.

### 2.3 Relevant Architecture & Evidence
- **Architecture (`SEC-SC-19-PROPOSED`):** Alternative B (`UD-MP4B-001`) unloads and respawns the Coordinator using an atomic SQLite WAL checkpoint (`BEGIN IMMEDIATE ... COMMIT` + `PRAGMA wal_checkpoint(TRUNCATE)`), `schema_version`, `generation_id`, and `idempotency_key` terminal task states (`QUEUED`, `RUNNING`, `COMPLETED`, `FAILED`, `CANCELLED`). `WP-5B-07` also uses a local SQLite spending ledger. *(Ephemeral bearer tokens `K_G` and raw credentials are never stored in SQLite checkpoints.)*
- **Evidence:** `src-tauri/` (`APP_SRC_TAURI_EXISTS=False`) and the SQLite checkpoint layer (`NOT BUILT`) do not exist; TPM 2.0 / Windows TBS / NV counter feasibility (`DEP-5B-04`) is **`UNVERIFIED`**.

### 2.4 Security Properties, Threat Classes & Crash/Recovery Semantics
1. **Four Distinct Properties (Never Conflated):**
   - **HMAC integrity:** Detects byte modification after write using a secret key; does **not** prove freshness if an older validly MAC'd database is substituted.
   - **Database authenticity:** Proves the checkpoint was produced by KAATYA's key-holding Rust Core rather than an external unprivileged process.
   - **Rollback detection:** Detects substitution of an older *validly authenticated* SQLite file (`checkpoint_seq < latest_committed_seq`). **SQLite WAL, a checksum, or a DB-stored counter cannot prevent rollback if the entire SQLite file is replaced.**
   - **Hardware-backed monotonic freshness:** Anchors `checkpoint_seq` in hardware (e.g., TPM NV) that cannot be decremented by user-mode code.
2. **Four Distinct Threat Classes:**
   - **Class 1 (Accidental corruption & crash consistency):** Power loss, process crash, torn write, storage corruption.
   - **Class 2 (Unprivileged external modification):** Another unprivileged local user or external process lacking access to user-scoped keys/ACLs.
   - **Class 3 (Same-user malware):** Malicious code executing under the same Windows user SID. **User-scoped DPAPI does NOT protect against malicious code executing as the same user, and a freshness counter stored in the same Windows user profile is NOT a strong independent trust anchor against same-user malware.**
   - **Class 4 (Administrator / `SYSTEM` compromise):** Privileged OS attacker with full control over user files, DPAPI, and local storage.
3. **Atomicity & Crash Behavior (DB + Separate Freshness Anchor):**
   - Updating SQLite and an external user-profile anchor is **not** a single atomic OS transaction: a crash between DB commit and anchor increment (or vice versa) creates a bounded `seq` mismatch (`anchor_seq` vs. `db_seq`).
   - Design must treat any mismatch, missing anchor, or corrupted anchor **fail closed** (refuse silent load; surface explicit recovery UI) rather than silently accepting potentially rolled-back state.
4. **Mandatory Failure & Recovery Matrix:**
   - **DB restored from older backup:** `db_seq < anchor_seq` -> fail closed, warn user of potential rollback/stale backup, require explicit user recovery confirmation before proceeding.
   - **Anchor missing:** Fail closed -> warn user (`AnchorMissing`), do not silently reset `anchor_seq = 0`, require explicit user recovery confirmation.
   - **Anchor corrupted:** Fail closed -> warn user (`AnchorCorrupt`), do not silently overwrite, require explicit user recovery confirmation.
   - **Anchor newer than DB:** `anchor_seq > db_seq` (crash window or DB rollback) -> fail closed, surface exact `db_seq` vs `anchor_seq`, require explicit user confirmation.
   - **User profile migrated / Windows reinstalled:** User-scoped DPAPI keys and profile anchor do not automatically roam; fail closed with explicit user re-initialization/recovery flow.
   - **TPM or motherboard replaced (Option 3 only):** Hardware NV anchor lost -> fail closed, require explicit user recovery/re-keying flow.
5. **Integrity/Recovery Strategy vs. Anti-Rollback Guarantee:** Options 1 and 2B provide **integrity and accidental-recovery protection** (Class 1 / Class 2), **not** a genuine `Class 3`/`Class 4` anti-rollback guarantee. A local SQLite spending ledger is **never tamper-proof** against same-user malware simply because it uses SQLite.

### 2.5 Viable Alternatives (At Least Three)

1. **Option 1 — Atomic SQLite WAL + Integrity Digest + Threat-Model Exclusion (Conservative, No TPM)**
   - Protects Class 1 (accidental corruption/crash) only; zero external anchor; seamless backup/restore; excludes Class 2/3/4 tampering and rollback defense.
2. **Option 2B — User-Scoped DPAPI-Sealed HMAC Key + Separate Windows-Profile Freshness Counter (`PROPOSED — NOT USER APPROVED`)**
   - Protects Class 1 (corruption) and Class 2 (unprivileged external tampering and accidental DB-only backup restore).
   - Explicitly excludes Class 3 (same-user malware can call user DPAPI and reset the profile counter) and Class 4.
3. **Option 3 — Hardware-Backed TPM 2.0 Monotonic / NV Counter (Requires `DEP-5B-04` Probe First)**
   - Hardware-backed monotonic freshness; feasibility on Windows 10 `i3-6100T` (`DEP-5B-04`) is **`UNVERIFIED`**.
   - *(Option 4, remote authority, breaks offline-first `NFR-006` and is excluded.)*

### 2.6 Comparison Table

| Criterion | Option 1 (SQLite WAL + Digest) | Option 2B (DPAPI-HMAC + Profile Counter) — `PROPOSED` | Option 3 (TPM 2.0 Monotonic Counter) |
|---|---|---|---|
| **Security Properties** | Class 1 corruption/crash only | Class 1 + Class 2 authenticity & DB-only rollback detection | Class 1 + Class 2 + potential Class 3 (if OS/ACL gates TPM NV) |
| **Not Protected** | Class 2 (recomputed digest), Class 3, Class 4 | Class 3 (same-user malware), Class 4 (Admin/`SYSTEM`) | Class 4 (Admin/`SYSTEM`), hardware/TPM loss |
| **Reliability / Win10 Compat** | High | High (standard Win10 DPAPI + profile) | **`UNVERIFIED`** (`DEP-5B-04`) |
| **Memory / Storage Impact** | Minimal | Minimal (tiny anchor file/reg key) | Low RAM; TPM NV write latency/wear |
| **Operational Complexity** | Lowest | Moderate (fail-closed desync recovery UX) | High (TPM provisioning, NV wear, mobo/TPM replacement) |
| **Recovery / Backup Restore** | Seamless | Fail-closed prompt on desync/missing/corrupt | Fail-closed prompt; permanent anchor loss on TPM/mobo swap |
| **Dependencies** | `WP-5B-05` SQLite | Win10 DPAPI + `DEC-5B-05` Option C (`WP-5B-01`) | **`DEP-5B-04` (`UNVERIFIED`)** |

### 2.7 Recommended Default & Rationale (`PROPOSED — NOT USER APPROVED`)
- **Recommended Default:** **Option 2B** (DPAPI-sealed HMAC + separate Windows-profile freshness counter, explicit `Class 3`/`Class 4` exclusion, fail-closed recovery UI on any mismatch/missing/corrupt state).
- **Rationale:** Covers Class 1 and Class 2 (including accidental DB-only backup restore) without blocking `WP-5B-05` on unverified TPM (`DEP-5B-04`) or breaking offline-first operation.

### 2.8 What the Recommendation Does NOT Guarantee
- Does **not** prevent `Class 3` (same-user malware) or `Class 4` (Admin/`SYSTEM`) rollback of both SQLite and the profile counter.
- Does **not** make `WP-5B-07`'s local spending ledger tamper-proof.

### 2.9 Consequences of Choosing Each Alternative
- **Option 1:** Zero anchor-desync lockouts on backup/reinstall, but zero defense against external tampering or stale DB substitution.
- **Option 2B:** Catches DB-only backup restoration and Class 2 tampering; requires user recovery confirmation on backup restore/profile migration/crash desync.
- **Option 3:** Blocks `WP-5B-05` until a separate authorized `DEP-5B-04` probe validates TPM feasibility, and complicates hardware/OS migration.

### 2.10 Exact Concise Approval Statement
> *"I approve `DEC-5B-01` Option [1 / 2B / 3-after-DEP-5B-04-probe] as design policy only (implementation not authorized), preserving explicit Class 3/4 threat-model exclusions and fail-closed recovery on mismatch."*

### 2.11 Unverified Dependencies
- `DEP-5B-04` (TPM 2.0 monotonic-counter feasibility — **`UNVERIFIED`**).
- `WP-5B-05` SQLite implementation and `SEC-TEST-B03a`/`B03b` (`NOT EXECUTED`).

### 2.12 Gate 0 Exit Impact
- Blocks `WP-5B-05` (and indirectly `WP-5B-07` ledger anti-rollback claims).

---

## 3. `DEC-5B-02` — Cloud Image-Generation Spending Policy (`WP-5B-07` Only)

### 3.1 Decision ID & Exact Question Requiring User Approval
- **Decision ID:** `DEC-5B-02`
- **Exact Question:** What spending confirmation, budget-tracking, unknown-cost, and failure-handling policy should govern `WP-5B-07` online cloud image generation?

### 3.2 Current Status & Why It Remains Unresolved
- **Status:** **`PENDING USER APPROVAL`** (`USER DECISION REQUIRED`).
- **Why Unresolved:** `SEC-SC-24-PROPOSED` leaves confirmation rules and spending limits as `REQUIRES USER DECISION`.

### 3.3 Relevant Architecture & Evidence
- **Architecture (`SEC-SC-24-PROPOSED`, `UD-MP4B-005`):** Online-first image generation, local later (`DEP-5B-06` local FLUX.2 is `OUT OF SCOPE` for MP-5B). User-scoped DPAPI keys in `%LOCALAPPDATA%\KAATYA\secrets\`; mandatory pre-dispatch disclosure of provider identity, prompt text, reference image attachments, and EXIF/local-path/username/system-spec stripping; `G2-DEC-02` Class M mandatory audit logging (`WP-5B-01`).
- **Evidence:** `WP-5B-07` is `NOT BUILT` and `NOT AUTHORIZED`. Provider pricing APIs, currency/tax details, deduplication support, and server-side hard caps are **`UNVERIFIED`**.

### 3.4 Consent vs. Financial Enforcement & Threat/Operational Problems
1. **Consent vs. Financial Enforcement (Never Conflated):**
   - Per-operation user confirmation enforces **local user consent**, not a hard financial cap.
   - **A local SQLite ledger CANNOT guarantee a hard financial cap** against same-user tampering (`Class 3`), delayed provider billing, provider-side retries, taxes, or foreign-exchange (FX) differences.
2. **Four Distinct Cost States:**
   - *Pre-request estimated cost* (if exposed; never represented as a guaranteed maximum).
   - *Provider-returned cost* (immediate response metadata, if any).
   - *Actual billed cost* (provider invoice/billing feed, may differ due to taxes/FX/rounding).
   - *Delayed or unavailable billing information* (provider omits cost APIs or settles asynchronously).
3. **Conservative Behavior When Cost Is Unknown:**
   - **No silent auto-spend.**
   - **Explicit confirmation for each billable operation.**
   - **Clearly display that the cost is unknown** before dispatch.
   - **Never represent an estimate as a guaranteed maximum.**
4. **Retries, Duplicates, Timeouts, Partial Failures & Concurrency:**
   - A client-generated `idempotency_key` does **not** guarantee deduplication unless the selected provider explicitly supports and documents that behavior.
   - On network timeout, partial failure, or uncertain provider completion: do **not** auto-retry; record uncertain/pending state in local ledger, surface explicit status to user, and require fresh explicit user confirmation before any retry.
   - Concurrent operations are serialized by a single-flight lock; model-generated repeated requests cannot auto-dispatch.
5. **Unreadable Budget Ledger or Unavailable Class M Audit:**
   - If the local SQLite budget ledger is unreadable/locked/corrupt, or if `G2-DEC-02` Class M mandatory audit logging is unavailable (`DEC-5B-06`), **fail closed** and deny cloud dispatch.
6. **Privacy Disclosure:** Preserve mandatory disclosure of prompt, attached images, metadata, EXIF stripping, and local-path stripping prior to transmission.

### 3.5 Viable Alternatives (At Least Three)

1. **Option A — Strict Per-Operation Explicit Approval Only (Conservative, No Auto-Spend)**
   - Every billable request (including retries) requires explicit user confirmation; displays unknown-cost warning whenever provider cost is unavailable; no auto-spend ceilings.
2. **Option B — Per-Operation Explicit Approval by Default + User-Configured Soft Ceilings & Cooldown (`PROPOSED — NOT USER APPROVED`)**
   - Per-operation explicit user confirmation mandatory by default (`DEC-005`), paired with user-configured per-request, daily, monthly, and optional lifetime ceilings + retry cooldown tracked in the local SQLite ledger.
   - **No numeric spending amounts are pre-assigned**; whenever cost is unknown, falls back strictly to unknown-cost explicit confirmation; explicitly labels local limits as **best-effort tracking only**.
3. **Option C — Revocable Per-Workspace Opt-In Within User-Configured Ceilings**
   - Allows revocable workspace-level auto-approval up to user-defined ceilings (only when provider cost estimation is verified available; still requires explicit confirmation if cost is unknown).

### 3.6 Comparison Table

| Criterion | Option A (Per-Op Approval Only) | Option B (Per-Op Default + Best-Effort Ceilings) — `PROPOSED` | Option C (Revocable Workspace Auto-Opt-In) |
|---|---|---|---|
| **Consent & Abuse Defense** | Highest; explicit approval on every op & retry | High; per-op consent + ceiling + cooldown + single-flight lock | Moderate; higher risk from billing lag/FX/taxes |
| **Unknown-Cost Handling** | Explicit unknown-cost prompt every time | Explicit unknown-cost prompt; no silent auto-spend | Must fall back to explicit prompt when cost unknown |
| **Ledger / Audit Failure** | Fails closed if Class M audit unavailable | Fails closed if SQLite ledger unreadable or Class M audit unavailable | Same as Option B |
| **Financial Hard-Cap Claim** | None (consent only) | Explicitly **best-effort only** (no hard cap claim) | Explicitly **best-effort only** |
| **Dependencies** | `WP-5B-01`, `04`, `05`, `06`, `G2-DEC-02` | `WP-5B-01`, `04`, `05`, `06`, `DEC-5B-01`, `G2-DEC-02` | Same as Option B + provider cost API verification |

### 3.7 Recommended Default & Rationale (`PROPOSED — NOT USER APPROVED`)
- **Recommended Default:** **Option B** (mandatory per-op confirmation by default, user-configured best-effort ceilings with **no pre-assigned numeric limits**, unknown-cost explicit confirmation, fail-closed on unreadable ledger/audit, single-flight lock + explicit retry confirmation).
- **Rationale:** Enforces `DEC-005` consent, handles unknown/delayed provider pricing honestly without inventing provider capabilities, and aligns with `UD-MP4B-005` online-first direction.

### 3.8 What the Recommendation Does NOT Guarantee
- Does **not** guarantee a hard financial cap against `Class 3` same-user tampering, provider billing delays, taxes, FX differences, or provider-side retries.
- Does **not** guarantee provider deduplication unless the chosen provider documents `idempotency_key` support.

### 3.9 Consequences of Choosing Each Alternative
- **Option A:** Zero unconfirmed ops, no local ceiling tracking.
- **Option B:** Combines per-op consent with user-set best-effort ceilings; requires user to configure numeric limits later if desired.
- **Option C:** Convenience for batch runs, higher exposure to billing lag and FX/tax drift.

### 3.10 Exact Concise Approval Statement
> *"I approve `DEC-5B-02` Option [A / B / C] as design policy for `WP-5B-07` only (implementation not authorized), with fail-closed behavior on unreadable budget/audit state, explicit unknown-cost disclosure, and no pre-assigned numeric spending limits."*

### 3.11 Unverified Dependencies
- Provider pricing/cost APIs, `idempotency_key` support, and server-side hard caps (**`UNVERIFIED`**).
- `DEC-5B-01` (governs SQLite ledger rollback resistance) and `SEC-TEST-F01`–`F04` (`NOT EXECUTED`).

### 3.12 Gate 0 Exit Impact
- Blocks **`WP-5B-07` only**.

---

## 4. `DEC-5B-04` — `EventRouter` Deferred Queue Depth & TTL

### 4.1 Decision ID & Exact Question Requiring User Approval
- **Decision ID:** `DEC-5B-04`
- **Exact Question:** What bounded queue depth, TTL, causation-depth bound, priority/overflow behavior, protected control handling, and restart/expiry semantics should govern `EventRouter`'s deferred queue across Alternative B Coordinator unload/reload cycles (`WP-5B-05`)?

### 4.2 Current Status & Why It Remains Unresolved
- **Status:** **`PENDING USER APPROVAL`** (`USER DECISION REQUIRED`).
- **Why Unresolved:** `SEC-SC-20-PROPOSED` marks deferred queue depth and age cap as `NUMERIC POLICY REQUIRES USER DECISION`, and `EventRouter` is `NOT BUILT`.

### 4.3 Relevant Architecture & Evidence
- **Four Distinct Channels/Categories (Never Conflated):**
  1. **Broadcast events:** Non-blocking UI/telemetry updates (e.g., reload progress). Coalesced or safely dropped if superseded; not counted in the deferred queue.
  2. **Commands & command responses:** Direct turn/IPC requests carrying `(event_id [UUIDv4], command_id, correlation_id, causation_id, generation_id, idempotency_key, expires_at)`. Rejected immediately if `generation_id != active_generation` or duplicate `command_id`.
  3. **Deferred work:** Only events explicitly marked `deferrable_across_unload` arriving during `COORDINATOR_SHUTDOWN .. STATE_RESTORATION` (`~10–35s` is an **unvalidated architectural estimate** on HDD, not measured runtime evidence). *Note: Any `1024` broadcast or `64` command queue figures from other architecture designs do NOT define or prove the deferred queue.*
  4. **Protected cancellation/security control events:** User cancellation (`ADM-06`) and `DEC-5B-06` security/audit controls.
- **Evidence:** `EventRouter` is `NOT BUILT`. `UD-MP4B-001` Alternative B lifecycle validation is **`OUTSTANDING`**, and `DEP-5B-02` (`/shutdown`) is **`UNVERIFIED`**.

### 4.4 Queue Semantics, Protected Control Handling & Failure Rules
1. **What Counts Toward the `64`-Entry Deferred Queue (Recommended Option B):** Only `deferrable_across_unload` work items awaiting Coordinator `G + 1` restoration. Broadcast telemetry, active in-flight commands, and protected control/security events do **not** consume these `64` slots.
2. **Protected Cancellation/Security Control Handling:**
   - Handled via a **separate bounded control channel / immediate direct Rust Core handling** (e.g., direct JobObject termination for `ADM-06` cancel, atomic `AuditSinkState` transition for `DEC-5B-06`).
   - Protected events must **never** silently disappear because the ordinary deferred queue is full, and must **never** use an unbounded emergency queue or unbounded memory fallback.
   - **If the protected control mechanism itself fails:** Fail closed immediately — terminate child JobObject, transition Coordinator state to `Failed`, surface persistent `SCR-11` + Top Bar alert, and block new Class M admission.
3. **Ordering, Priority, Deduplication & Generation Transitions:**
   - Priority classes: (1) Protected control/security (separate immediate channel), (2) User-initiated deferrable turns, (3) Scheduled background automations (`P5-MP5A-002`).
   - Strict **FIFO within priority class**; duplicate detection via `command_id` and SQLite `idempotency_key` terminal state (`COMPLETED`, `FAILED`, `CANCELLED`).
4. **TTL Start, Expiration & Revalidation:**
   - **TTL starts at enqueue (`enqueued_at`)**; effective deadline is `min(expires_at, enqueued_at + TTL)`.
   - **Expired during shutdown/reload:** Dropped prior to dispatch; never executed under `G + 1`.
   - **During `G -> G + 1` revalidation (`SEC-SC-20-PROPOSED` Step 12):** Remaining non-expired `deferrable_across_unload` items must pass fresh `G + 1` capability/policy and `G2-DEC-02` Class M audit checks before dispatch.
5. **Audit Behavior When Mandatory Audit Recording Is Unavailable (`G2-DEC-02`/`03`/`05`):**
   - **Do NOT promise a durable audit record when mandatory audit recording is unavailable.** If disk audit logging is unavailable when a deferred event expires or is rejected, record the redacted failure/drop metadata in `G2-DEC-05`'s `64`-entry bounded emergency diagnostic buffer (respecting the single fixed overflow flag) and surface UI notice — never block cancellation/cleanup waiting for unavailable disk audit.
6. **Full Application Restart & Crash Recovery vs. In-Process Unload/Reload:**
   - *In-process `G -> G + 1` unload/reload:* Bounded deferred queue survives while Rust Core remains alive (or in SQLite across the unload window) and revalidates against `G + 1`.
   - *Full application restart / crash recovery:* **Never automatically replay stale AI turns, tool calls, or background automations across a full process restart.** On startup after restart/crash, discard any un-dispatched deferred work (auditing if durable audit is available, else diagnostic buffer/UI notice) while preserving SQLite terminal task states (`COMPLETED`/`FAILED`/`CANCELLED`) for idempotency.
7. **Bounded Memory & Storage Impact:** Bounding deferred depth (`64` entries), TTL (`120s`), and causation depth (`8`) prevents unbounded RAM/SQLite growth on `16 GB` RAM / HDD without claiming unmeasured memory figures. These numbers are **proposed policy values, not measured capacities**.

### 4.5 Viable Alternatives (At Least Three)

1. **Option A — Minimal In-Memory Unload Buffer (`32` entries, `60s` TTL, Causation Depth `4`, No Restart Persistence)**
   - Lowest footprint; `60s` TTL risks expiring legitimate work if HDD reload + heavy worker exceeds `60s`.
2. **Option B — Bounded SQLite-Backed Deferred Queue for `deferrable_across_unload` (`64` entries, `120s` TTL, Causation Depth `8`, Discard on Full App Restart) (`PROPOSED — NOT USER APPROVED`)**
   - Separate immediate/bounded control channel for cancellation/security; FIFO per priority; `idempotency_key` dedup; fail-closed overflow rejecting low-priority background work with UI notice; `G + 1` revalidation; no auto-replay across full app restarts.
3. **Option C — Extended Cross-Restart Replay Queue (`256` entries, `600s` TTL, Causation Depth `16`, Revalidate Across Full App Restarts)**
   - Higher stale-action and post-crash authorization risk; larger SQLite footprint.

### 4.6 Comparison Table

| Criterion | Option A (`32` / `60s` In-Memory) | Option B (`64` / `120s` Bounded SQLite, Discard on Full Restart) — `PROPOSED` | Option C (`256` / `600s` Cross-Restart Replay) |
|---|---|---|---|
| **Security / Replay Risk** | Lowest | Low (`G+1` revalidation + discard on full restart) | Higher post-crash stale-replay risk |
| **Reliability (Unvalidated `~10–35s` HDD Est.)** | Tight `60s` margin | Balanced `120s` proposed margin | High survival, high stale-intent risk |
| **Memory / Storage Impact** | Minimal RAM; `0` DB rows | Bounded (`<= 64` entries; proposed policy bound) | Larger DB footprint |
| **Protected Control Isolation** | Separate direct channel | Separate bounded/immediate channel (never dropped by overflow) | Same |
| **Dependencies** | `WP-5B-05` | `WP-5B-05`, `DEC-5B-01`, `DEP-5B-02` (`/shutdown`), `UD-MP4B-001` | Same as Option B |

### 4.7 Recommended Default & Rationale (`PROPOSED — NOT USER APPROVED`)
- **Recommended Default:** **Option B** (`64`-entry deferred queue for `deferrable_across_unload` work, `120s` TTL from enqueue, causation depth `8`, separate protected control channel, fail-closed overflow, `G + 1` revalidation, no auto-replay across full app restart).
- **Rationale:** Provides a practical proposed margin over the unvalidated `~10–35s` HDD estimate while strictly bounding memory/storage and preventing post-crash stale execution.

### 4.8 What the Recommendation Does NOT Guarantee
- Does **not** guarantee delivery if an HDD reload stalls beyond `120s`, and does **not** validate Alternative B timing (`UD-MP4B-001` `OUTSTANDING`).

### 4.9 Consequences of Choosing Each Alternative
- **Option A:** Simplest, tighter `60s` expiry risk.
- **Option B:** Balanced reload margin, clean crash/restart boundary.
- **Option C:** Cross-restart persistence, higher stale-execution risk.

### 4.10 Exact Concise Approval Statement
> *"I approve `DEC-5B-04` Option [A / B / C] as design policy for `WP-5B-05` only (implementation not authorized), preserving separate protected control handling, fail-closed overflow, and no auto-replay across full app restarts."*

### 4.11 Unverified Dependencies
- `UD-MP4B-001` Alternative B lifecycle validation (**`OUTSTANDING`**) and actual HDD reload timing.
- `DEP-5B-02` (`/shutdown` endpoint — **`UNVERIFIED`**) and `DEC-5B-01`.

### 4.12 Gate 0 Exit Impact
- Blocks **`WP-5B-05` only**.

---

## 5. Cross-Decision Security & Reliability Reconciliation (10-Point Audit)

1. **`DEC-5B-01` & `DEC-5B-02` (SQLite Ledger):** Under `DEC-5B-01` Option 1 or 2B, `DEC-5B-02` local spending limits remain **best-effort only** (not tamper-proof against `Class 3` same-user malware).
2. **`DEC-5B-01` Backup/Recovery & `DEC-5B-04` Persistence:** Because `DEC-5B-04` Option B discards deferred AI turns across full app restarts (preserving only terminal task state for idempotency), restoring an older backup triggers `DEC-5B-01` fail-closed recovery without replaying stale deferred work.
3. **`DEC-5B-02` Provider Failure & Offline Operation:** Cloud failures or unreadable `WP-5B-07` ledgers fail closed on cloud dispatch only; offline local chat (`G2-DEC-02` Class O) and future local diffusion (`UD-MP4B-005` / `DEP-5B-06` `OUT OF SCOPE`) remain unaffected.
4. **`DEC-5B-04` Overflow & `G2-DEC-05` Diagnostic Buffer:** Both enforce fixed upper bounds (`64` deferred entries / `64` redacted diagnostic entries + single fixed overflow flag) with zero unbounded queues.
5. **`DEC-5B-04` Audit Behavior & `G2-DEC-02`/`03`/`04`:** Deferred lifecycle/tool dispatches are Class M under `G2-DEC-02`; if durable audit is unavailable (`G2-DEC-03`), Class M stays blocked until `G2-DEC-04` recovery (`< 95 MiB` + Option C DACL revalidation), and discard/expiry events fall back to `G2-DEC-05`'s bounded diagnostic buffer rather than promising an impossible durable write. *(Synthetic `AuditCapacityRestored` write remains a proposed engineering mechanic, not approved policy.)*
6. **`DEC-5B-04` Protected Cancellation & `ADM-06`:** User cancellation uses a separate immediate/bounded control path (direct JobObject termination), never blocked by deferred queue overflow or unavailable disk audit.
7. **`DEC-5B-03` Retention/Quota & `G2-DEC-06`/`07`:** `90-day` retention, `25 MiB` max file, and `500 MiB` (`400 MiB` operational + `100 MiB` audit reserve) remain intact; `G2-DEC-06` throttles/archives `< 90-day` operational logs without unarchived deletion, and `G2-DEC-07` requires explicit per-purge user approval for `> 90-day` audit records.
8. **`DEC-5B-06` & `G2-DEC-01`–`07`:** All six `DEC-5B-06` safeguards align cleanly with `G2-DEC-01` (`75 MiB`/`90 MiB`) through `G2-DEC-07`.
9. **Alternative B Unload/Reload (`UD-MP4B-001`):** Approved as direction; lifecycle validation (`~10–35s` HDD estimate) remains `OUTSTANDING`.
10. **Windows 10 & Constrained Hardware (`i3-6100T`, `16 GB`, `150 GiB` HDD):** Bounded queues, no busy polling (`G2-DEC-04`), and `Option C` DACLs align with host constraints; `DEP-5B-01`–`05` unverified subcomponents remain `UNVERIFIED`.

---

## 6. Single-Response User Decision Acceptance Sheet (`DEC-5B-01`, `DEC-5B-02`, `DEC-5B-04`)

The user may approve or modify all three remaining Gate 0 decisions together in one response (design policy only — does not authorize implementation or pass Gate 0 without remaining exit criteria):

| Decision | Recommended Default (`PROPOSED — NOT USER APPROVED`) | Alternatives | Key Consequence | Concise Approval Statement |
|---|---|---|---|---|
| **`DEC-5B-01`** (Blocks `WP-5B-05`) | **Option 2B:** DPAPI-HMAC + separate Windows-profile counter, fail-closed desync recovery | **Opt 1** (WAL+digest only); **Opt 3** (TPM probe `DEP-5B-04` first) | Stops Class 1+2 & DB-only backup restore; does **not** stop Class 3 same-user malware | *"Approve `DEC-5B-01` Option [1 / 2B / 3-after-probe] (design policy only)."* |
| **`DEC-5B-02`** (Blocks `WP-5B-07` only) | **Option B:** Per-op approval default + user-set best-effort ceilings, unknown-cost prompt, fail-closed ledger | **Opt A** (per-op approval only); **Opt C** (workspace auto-opt-in) | Enforces `DEC-005` consent; local ledger is **best-effort only** (no hard cap claim) | *"Approve `DEC-5B-02` Option [A / B / C] for `WP-5B-07` (design policy only)."* |
| **`DEC-5B-04`** (Blocks `WP-5B-05`) | **Option B:** `64` deferred entries, `120s` TTL, causation `8`, separate control channel, discard on full restart | **Opt A** (`32`/`60s` in-mem); **Opt C** (`256`/`600s` cross-restart) | Bounds RAM/disk on HDD; no auto-replay across full app restart | *"Approve `DEC-5B-04` Option [A / B / C] for `WP-5B-05` (design policy only)."* |
