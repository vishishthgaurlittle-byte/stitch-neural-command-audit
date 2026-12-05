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

## 1. Purpose & Governance Context

Three Gate 0 user decisions remain unresolved (`USER DECISION REQUIRED`):
1. **`DEC-5B-01`** — SQLite anti-rollback / trust-anchor strategy (blocks `WP-5B-05`, and indirectly `WP-5B-07` hard-cap claim).
2. **`DEC-5B-02`** — Cloud image-generation spending policy (scoped to `WP-5B-07` only).
3. **`DEC-5B-04`** — `EventRouter` deferred queue depth / TTL (blocks `WP-5B-05`).

All prior approved decisions remain preserved unchanged: `DEC-5B-03` (`90-day` retention, `25 MiB` max file, `500 MiB` = `400 MiB` operational + `100 MiB` security audit reserve), `DEC-5B-05` (`Option C` DACL), `DEC-5B-06` (six safeguards), `G2-DEC-01` through `G2-DEC-07` (`USER APPROVED — DESIGN POLICY ONLY`), and `UD-MP4B-001`–`005` (Alternative B residency approved with lifecycle validation `OUTSTANDING`; test-first memory reserve with no numeric reserve approved; test-all-three Coordinator candidates with final selection pending; review security plan first; hybrid online-first image generation).

---

## 2. `DEC-5B-01` — SQLite Anti-Rollback & Trust-Anchor Strategy

### 2.1 Decision ID & Exact Question Requiring User Approval
- **Decision ID:** `DEC-5B-01`
- **Exact Question:** Which integrity, origin-authenticity, and anti-rollback trust-anchor tier should govern KAATYA's SQLite state store (`WP-5B-05` Alternative B checkpoints and `WP-5B-07` local budget ledger) for v1 on Windows 10?

### 2.2 Current Status & Why It Remains Unresolved
- **Status:** **`PENDING USER APPROVAL`** (`USER DECISION REQUIRED` in `GATE_0_USER_DECISIONS_AND_BLOCKERS.md`).
- **Why Unresolved:** `SEC-SC-19-PROPOSED` is explicitly marked `ANTI-ROLLBACK: NOT GUARANTEED — DESIGN DECISION / TRUST-ANCHOR DEPENDENCY OPEN` because SQLite alone cannot stop an attacker or user from restoring an older valid SQLite file, and hardware TPM 2.0 feasibility (`DEP-5B-04`) is **`UNVERIFIED`**.

### 2.3 Relevant Architecture & Evidence
- **Architecture (`MP5_SECURITY_REMEDIATION_MASTER_SPECIFICATION.md` Sec 5.2, `SEC-SC-19-PROPOSED`):** Alternative B (`UD-MP4B-001`) unloads and respawns the Coordinator (`~10–35s` on HDD) using an atomic SQLite WAL checkpoint (`BEGIN IMMEDIATE ... COMMIT` + `PRAGMA wal_checkpoint(TRUNCATE)`), `schema_version`, `generation_id`, and `idempotency_key` terminal task states (`QUEUED`, `RUNNING`, `COMPLETED`, `FAILED`, `CANCELLED`). `WP-5B-07` also relies on a local SQLite spending ledger.
- **Evidence:** Neither `src-tauri/` (`APP_SRC_TAURI_EXISTS=False`) nor the SQLite checkpoint layer (`NOT BUILT`) exists. Windows DPAPI (`CryptProtectData`) is documented design-target only; TPM 2.0 / Windows TBS / NV counter permissions (`DEP-5B-04`) are **`UNVERIFIED`**.
- **State Requiring Protection:** Conversation/task checkpoints (`task_id`, `idempotency_key`, terminal task state), `generation_id` monotonicity, deferred `EventRouter` state (if persisted), and `WP-5B-07` spending ledger counters. *(Ephemeral bearer tokens `K_G` and raw credentials are never stored in SQLite checkpoints.)*

### 2.4 Threats & Operational Problems Addressed
- **4 Distinct Threat Classes (`SEC-SC-19-PROPOSED`):**
  1. **Class 1 (Accidental failure):** Power loss, process crash, torn write, storage corruption.
  2. **Class 2 (Unauthorized external modification):** Another unprivileged local user or external process without access to protected user/application keys.
  3. **Class 3 (Same-user compromise):** Malware running under the same Windows user SID (can read/overwrite user-owned files and invoke user-scoped DPAPI). **SQLite protections and user-scoped DPAPI alone CANNOT defeat Class 3 rollback.**
  4. **Class 4 (Privileged compromise):** Administrator or `SYSTEM` attacker.
- **Recovery / Lifecycle Edge Cases:** Backup restoration of an older SQLite file, app reinstall, hardware/OS profile replacement, or loss/corruption of an external freshness anchor must **fail closed** (surface an explicit warning and require user recovery confirmation) rather than silently accepting rolled-back state.

### 2.5 Viable Alternatives (At Least Three)

1. **Option 1 — Atomic SQLite WAL + Integrity Digest + Explicit Threat-Model Exclusion (Conservative, No TPM)**
   - Protects against Class 1 (accidental corruption/crash) via SQLite atomic WAL + checksum/digest + `schema_version`.
   - Explicitly excludes Class 2/3/4 tampering and rollback defense.
2. **Option 2B — User-Scoped DPAPI-Sealed HMAC Key + Separate Windows-Profile Freshness Counter (`PROPOSED — NOT USER APPROVED`)**
   - Protects against Class 1 (corruption) and Class 2 (unprivileged external tampering and accidental DB-only backup restore) using a user-scoped DPAPI HMAC key plus a separate freshness counter stored outside the SQLite file (user profile/registry).
   - Explicitly excludes Class 3 (same-user malware can call user DPAPI and reset the user-accessible counter) and Class 4.
3. **Option 3 — Hardware-Backed TPM 2.0 Monotonic / NV Counter (Requires `DEP-5B-04` Probe First)**
   - Anchors freshness in TPM 2.0 NV storage. Feasibility, Windows 10 TBS permissions, and NV wear/quota on the `i3-6100T` host are **`UNVERIFIED`** (`DEP-5B-04`).
   - *(Note: Option 4, remote trusted authority, breaks KAATYA's offline-first requirement `NFR-006` and is excluded.)*

### 2.6 Comparison Table

| Criterion | Option 1 (SQLite WAL + Digest) | Option 2B (DPAPI-HMAC + Separate Profile Counter) — `PROPOSED` | Option 3 (TPM 2.0 Monotonic Counter) |
|---|---|---|---|
| **Security Properties** | Class 1 corruption/crash detection only | Class 1 + Class 2 origin auth & DB-only rollback detection | Class 1 + Class 2 + potential Class 3 (only if OS/ACL gates TPM NV) |
| **Not Protected** | Class 2 (if digest recomputed), Class 3, Class 4 | Class 3 (same-user malware), Class 4 (Admin/`SYSTEM`) | Class 4 (Admin/`SYSTEM`), hardware/OS reinstall loss |
| **Reliability / Win10 Compat** | High; standard SQLite on Win10 | High; standard Win10 DPAPI + user profile | **`UNVERIFIED`** (`DEP-5B-04` TPM/TBS permissions & NV wear unknown) |
| **Memory / Storage Impact** | Minimal (`< 1 ms` per checkpoint) | Minimal (`< 2 ms` + tiny anchor file/reg key) | Low RAM; slow/rate-limited TPM NV writes |
| **Operational Complexity** | Lowest | Moderate (anchor desync handling on backup/reinstall) | High (TPM provisioning, NV wear, hardware replacement recovery) |
| **Recovery / Backup Restore** | Seamless backup restore (no external anchor) | Desync blocks silent load; requires explicit user recovery confirmation | Hardware/TPM clear/reinstall breaks anchor; needs recovery flow |
| **Dependencies** | SQLite implementation (`WP-5B-05`) | Windows DPAPI + `DEC-5B-05` Option C ACLs (`WP-5B-01`) | **`DEP-5B-04` (`UNVERIFIED`)** |

### 2.7 Recommended Default & Rationale (`PROPOSED — NOT USER APPROVED`)
- **Recommended Default:** **Option 2B (DPAPI-Sealed HMAC + Separate Windows-Profile Freshness Anchor)** with explicit `Class 3`/`Class 4` rollback exclusion and fail-closed recovery UI on anchor desync.
- **Rationale:** Defends against accidental corruption (`Class 1`), unprivileged external tampering (`Class 2`), and accidental DB-only backup restoration without blocking `WP-5B-05` on unverified TPM hardware (`DEP-5B-04`) or breaking offline-first operation (`NFR-006`).

### 2.8 What the Recommendation Does NOT Guarantee
- Does **not** stop same-user malware (`Class 3`) or Administrator/`SYSTEM` (`Class 4`) from rolling back both SQLite and the user-profile anchor.
- Does **not** turn `WP-5B-07`'s local SQLite spending ledger into a guaranteed hard spending cap against same-user tampering or provider billing delays.

### 2.9 Consequences of Choosing Each Alternative
- **Option 1:** Simplest backup/restore and zero external-anchor lockouts, but cannot detect external tampering or DB-only snapshot restoration.
- **Option 2B:** Detects DB-only snapshot restoration and Class 2 tampering; requires explicit user recovery UX when restoring an old backup or migrating profiles.
- **Option 3:** Blocks `WP-5B-05` until a separate authorized `DEP-5B-04` TPM feasibility probe passes, and risks permanent anchor loss on motherboard/TPM replacement.

### 2.10 Exact Concise Approval Statement (For User Selection/Modification)
> *"I approve `DEC-5B-01` Option [1 / 2B / 3-after-DEP-5B-04-probe] as design policy only (implementation not authorized), preserving explicit threat-model exclusions and fail-closed recovery on state mismatch."*

### 2.11 Unverified Dependencies
- `DEP-5B-04` (TPM 2.0 monotonic-counter feasibility — **`UNVERIFIED`**; required only if Option 3 is chosen).
- `WP-5B-05` SQLite checkpoint implementation and `SEC-TEST-B03a`/`B03b` (`NOT EXECUTED`).

### 2.12 Gate 0 Exit Impact
- Blocks `WP-5B-05` readiness (and indirectly `WP-5B-07` ledger anti-rollback claims). Does **not** pass Gate 0 on its own.

---

## 3. `DEC-5B-02` — Cloud Image-Generation Spending Policy (`WP-5B-07` Only)

### 3.1 Decision ID & Exact Question Requiring User Approval
- **Decision ID:** `DEC-5B-02`
- **Exact Question:** What spending confirmation, budget-ceiling, and failure-handling policy should govern `WP-5B-07` online cloud image generation?

### 3.2 Current Status & Why It Remains Unresolved
- **Status:** **`PENDING USER APPROVAL`** (`USER DECISION REQUIRED` in `GATE_0_USER_DECISIONS_AND_BLOCKERS.md`).
- **Why Unresolved:** `SEC-SC-24-PROPOSED` requires user-defined spending controls and confirmation rules (`DEC-005`), and no spending caps or policy options have been selected by the user.

### 3.3 Relevant Architecture & Evidence
- **Architecture (`MP5_SECURITY_REMEDIATION_MASTER_SPECIFICATION.md` Sec 5.6, `SEC-SC-24-PROPOSED`; `UD-MP4B-005`):**
  - Product direction (`UD-MP4B-005`): online-first image generation, local later (`DEP-5B-06` local FLUX.2 is `OUT OF SCOPE` for MP-5B).
  - Provider API keys stored via user-scoped Windows DPAPI (`%LOCALAPPDATA%\KAATYA\secrets\`).
  - Pre-dispatch UI discloses provider identity, prompt text, attached reference image/metadata, and strips local paths, usernames, system specs, and EXIF unless explicitly approved.
  - Local SQLite budget ledger + single-flight lock + client `idempotency_key` + `G2-DEC-02` Class M mandatory audit logging (`WP-5B-01`).
- **Evidence:** `WP-5B-07` is `NOT BUILT` and `NOT AUTHORIZED`. Provider-specific pricing APIs, currency/tax reporting, and server-side hard caps are **`UNVERIFIED`**.

### 3.4 Threats & Operational Problems Addressed
- Unintended or runaway cloud charges (e.g., model-generated prompt loops, retries after network timeouts, concurrent requests, provider billing delays).
- Unknown/unavailable provider cost metadata (many image APIs do not return pre-flight or exact real-time cost including taxes/currency conversion).
- Unreadable/locked/corrupt local budget ledger state.
- Privacy leakage (prompts, reference images, local paths, EXIF sent to third-party cloud providers).

### 3.5 Viable Alternatives (At Least Three)

1. **Option A — Strict Per-Operation Explicit Approval Only (Conservative, No Auto-Spend)**
   - Every billable cloud image request (including retries) requires explicit user confirmation before dispatch.
   - Displays provider, prompt/attachment disclosure, and pre-dispatch cost estimate if exposed by the provider (or explicit `"Cost estimate unavailable from provider"` notice if not exposed), plus post-response actual cost if returned.
2. **Option B — Per-Operation Explicit Approval by Default + User-Configured Daily/Monthly Ceilings & Cooldown (`PROPOSED — NOT USER APPROVED`)**
   - Per-operation explicit user confirmation mandatory by default (`DEC-005`), paired with user-configured per-request, daily, and monthly ceilings (and optional lifetime ceiling / retry cooldown) tracked in the local SQLite ledger.
   - **No numeric spending amounts are pre-assigned here**; until the user configures numeric caps in settings, or if a provider does not expose reliable cost data, KAATYA requires explicit per-operation confirmation and clearly labels local limits as **best-effort accounting** (not a guaranteed hard cap).
   - Fail closed (deny dispatch) whenever the SQLite budget ledger is unreadable/locked/inconsistent, `G2-DEC-02` Class M audit logging is unavailable, or a concurrent/duplicate request lacks fresh confirmation.
3. **Option C — Revocable Per-Workspace Opt-In Within User-Defined Ceilings**
   - Allows the user to explicitly opt into auto-dispatching requests within user-configured per-op/daily/monthly limits without per-request prompts (revocable at any time).

### 3.6 Comparison Table

| Criterion | Option A (Per-Op Approval Only) | Option B (Per-Op Default + Best-Effort Ceilings) — `PROPOSED` | Option C (Revocable Workspace Auto-Opt-In) |
|---|---|---|---|
| **Security / Abuse Defense** | Highest; stops all model-loop & retry surprises | High; per-op consent + ceiling + cooldown + single-flight lock | Moderate; higher risk from billing lag or unverified cost estimates |
| **Reliability / Ledger Failure** | Fails closed if audit (`G2-DEC-02`) unavailable | Fails closed if SQLite budget ledger unreadable/locked or audit unavailable | Fails closed if ledger unreadable, but higher exposure between provider bills |
| **Cost Visibility & Unknown Cost** | Explicit `"estimate unavailable"` disclosure before every op | Pre-op disclosure + post-op actual/estimated ledger tracking | Reduced pre-op visibility during auto-approved runs |
| **Currency / Tax / Retries** | Each retry requires fresh explicit user confirmation | `idempotency_key` + single-flight lock + explicit retry confirmation | Retries/timeouts can consume budget before provider billing settles |
| **Privacy (`SEC-SC-24`)** | Full pre-dispatch prompt/image/EXIF-strip review every time | Full pre-dispatch prompt/image/EXIF-strip review every time | Less per-prompt friction; relies on upfront workspace disclosure |
| **Dependencies** | `WP-5B-01`, `04`, `05`, `06`, `G2-DEC-02` | `WP-5B-01`, `04`, `05`, `06`, `DEC-5B-01`, `G2-DEC-02` | Same as Option B + provider cost/cap verification |

### 3.7 Recommended Default & Rationale (`PROPOSED — NOT USER APPROVED`)
- **Recommended Default:** **Option B** (mandatory per-operation explicit user confirmation by default + user-configured daily/monthly/per-op ceilings + fail-closed unreadable-ledger handling + `idempotency_key` retry protection; **zero numeric amounts pre-assigned**).
- **Rationale:** Combines explicit per-operation consent (`DEC-005`) with structured best-effort budget guardrails, safely handles providers that omit cost APIs, and aligns with `UD-MP4B-005` (online-first now, local diffusion later).

### 3.8 What the Recommendation Does NOT Guarantee
- **Not a guaranteed hard financial cap:** Local SQLite accounting cannot prevent overspend caused by provider billing delays, taxes/FX differences, unexposed provider pricing, or `Class 3` same-user SQLite rollback. A true hard cap requires verified provider-side account limits (`UNVERIFIED`).
- Does **not** prevent cloud providers from retaining prompts/images under their own terms once transmitted.

### 3.9 Consequences of Choosing Each Alternative
- **Option A:** Zero unconfirmed charges, slightly more UI clicks if generating many images; no numeric ceilings tracked unless added later.
- **Option B:** Requires user to enter desired numeric caps (or leave at `0`/prompt-all) before enabling ceilings; enforces fail-closed ledger checks.
- **Option C:** Faster batch generation, but carries the highest risk of unintended charges if provider cost reporting lags or is unavailable.

### 3.10 Exact Concise Approval Statement (For User Selection/Modification)
> *"I approve `DEC-5B-02` Option [A / B / C] as design policy for `WP-5B-07` only (implementation not authorized), with fail-closed behavior on unreadable budget/audit state and no pre-assigned numeric spending limits."*

### 3.11 Unverified Dependencies
- Provider-specific pricing/cost-estimation APIs and server-side hard spending limits (**`UNVERIFIED`**).
- `DEC-5B-01` (governs rollback resistance of the local SQLite budget ledger).
- `WP-5B-01`, `04`, `05`, `06` prerequisites and `SEC-TEST-F01`–`F04` (`NOT EXECUTED`).

### 3.12 Gate 0 Exit Impact
- Blocks **`WP-5B-07` only**; does **not** block `WP-5B-01` through `WP-5B-06`.

---

## 4. `DEC-5B-04` — `EventRouter` Deferred Queue Depth & TTL

### 4.1 Decision ID & Exact Question Requiring User Approval
- **Decision ID:** `DEC-5B-04`
- **Exact Question:** What maximum queue depth, event expiry TTL, causation-depth bound, overflow behavior, and restart-persistence rule should govern `EventRouter`'s deferred queue during Alternative B Coordinator unload/reload cycles (`WP-5B-05`)?

### 4.2 Current Status & Why It Remains Unresolved
- **Status:** **`PENDING USER APPROVAL`** (`USER DECISION REQUIRED` in `GATE_0_USER_DECISIONS_AND_BLOCKERS.md`).
- **Why Unresolved:** `SEC-SC-20-PROPOSED` explicitly leaves deferred queue depth and age cap as `NUMERIC POLICY REQUIRES USER DECISION`, and `EventRouter` is `NOT BUILT`.

### 4.3 Relevant Architecture & Evidence
- **Architecture (`MP5_SECURITY_REMEDIATION_MASTER_SPECIFICATION.md` Sec 5.2, `SEC-SC-20-PROPOSED`; `P5-MP5A-002`):**
  - `EventRouter` is `NOT BUILT` (`DESIGN TARGET`). No pre-existing numeric broadcast or command queue limits exist in code.
  - **Four Distinct Event/Message Categories (Never Conflated):**
    1. *Broadcast events:* Non-blocking UI/telemetry state updates (e.g., Coordinator unload progress). May be coalesced or safely dropped if superseded.
    2. *Commands & command responses:* Direct IPC requests/responses carrying `(event_id [UUIDv4], command_id, correlation_id, causation_id, generation_id, idempotency_key, expires_at)`. Rejected immediately if `generation_id != active_generation` or duplicate `command_id`.
    3. *Deferred / temporarily undeliverable events:* Events explicitly marked `deferrable_across_unload` (e.g., scheduled background tasks or queued non-urgent turns) arriving during `COORDINATOR_SHUTDOWN .. STATE_RESTORATION` (`~10–35s` expected HDD reload window on `i3-6100T` / `16 GB` DDR4-2133).
    4. *Protected control/security events:* User cancellation (`ADM-06`) and `DEC-5B-06` security/audit alerts — must **never** be silently dropped due to low-priority deferred queue overflow.
- **Evidence:** Alternative B lifecycle timing (`~10–35s` on HDD) is an architectural estimate (`P5-MP5A-002`); lifecycle validation (`UD-MP4B-001`) remains **`OUTSTANDING`**, and `DEP-5B-02` (`/shutdown`) is **`UNVERIFIED`**.

### 4.4 Threats & Operational Problems Addressed
- **Unbounded memory/SQLite growth** during slow HDD reload cycles or Coordinator restart failure (`i3-6100T` / `16 GB` RAM constraint).
- **Stale/replayed event execution** across `generation_id` `G -> G + 1` transitions or after abnormal termination.
- **Runaway causation loops** (events spawning recursive follow-up events).
- **Silent loss of user cancellation or security events** if low-priority background work floods the queue.

### 4.5 Viable Alternatives (At Least Three)

1. **Option A — Conservative Minimal In-Memory Buffer (No Cross-Restart Persistence)**
   - Max deferred depth **`32` events**, **`60s` TTL**, max causation depth **`4`**, in-memory only (cleared on full app restart; persists only across in-process `G -> G + 1` unload if Rust Core stays alive).
   - Overflow rejects new deferrable events fail-closed with visible UI notice.
2. **Option B — Bounded SQLite-Backed Deferred Queue for `deferrable_across_unload` Events Only (`PROPOSED — NOT USER APPROVED`)**
   - Max deferred depth **`64` events**, **`120s` (`2 min`) TTL**, max causation depth **`8`**.
   - **Ordering & Idempotency:** Strict FIFO per `generation_id` with SQLite `idempotency_key` deduplication; duplicate `command_id`s rejected.
   - **Queue-Full / Backpressure:** Reject new low-priority background/automation events **fail-closed** with visible UI notice, without dropping user cancel or security events.
   - **Unload/Restart & Process Restart Semantics:** Survives `G -> G + 1` Coordinator unload/reload (`~10–35s` HDD window) and requires explicit `G + 1` policy revalidation (`SEC-SC-20-PROPOSED` Step 12). On **full app process restart** (crash/reboot), default to **expire/discard** un-dispatched deferred events (audited) rather than auto-replaying stale turns, while preserving SQLite terminal task states (`COMPLETED`/`FAILED`/`CANCELLED`) for duplicate prevention.
3. **Option C — Extended Cross-Restart Persistent Queue**
   - Max deferred depth **`256` events**, **`600s` (`10 min`) TTL**, max causation depth **`16`**, replayed across full app restarts after `G + 1` revalidation.

### 4.6 Comparison Table

| Criterion | Option A (`32` / `60s` In-Memory) | Option B (`64` / `120s` Bounded SQLite, Discard on Full Restart) — `PROPOSED` | Option C (`256` / `600s` Cross-Restart Replay) |
|---|---|---|---|
| **Security / Replay Risk** | Lowest stale-replay surface | Low; `G+1` revalidation + discard on full restart | Higher stale-replay risk after crash/reboot |
| **Reliability (`~10–35s` HDD)** | Tight `60s` margin if HDD reload stalls | Balanced `120s` margin for `~10–35s` reload + retry | High survival, but may replay outdated user intent |
| **Memory / Storage Impact** | Negligible RAM; `0` SQLite queue rows | Bounded (`<= 64` rows); prevents unbounded RAM/disk | Larger SQLite footprint & cleanup overhead |
| **Operational Complexity** | Lowest | Moderate (SQLite table + `G+1` revalidation) | Highest (cross-restart authorization & expiry audit) |
| **Recovery Behavior** | Lost on Rust Core crash | Terminal task state preserved; stale deferred events audited & dropped | Replays queued events after crash if `< 600s` |
| **Dependencies** | `WP-5B-05` | `WP-5B-05`, `DEC-5B-01`, `DEP-5B-02` (`/shutdown`) | Same as Option B |

### 4.7 Recommended Default & Rationale (`PROPOSED — NOT USER APPROVED`)
- **Recommended Default:** **Option B** (`64` max deferred events, `120s` TTL, max causation depth `8`, fail-closed overflow rejecting low-priority work while preserving cancel/security events, `G + 1` revalidation, and discard+audit on full app restart).
- **Rationale:** Matches the `~10–35s` HDD Alternative B reload window with safe margin, strictly bounds memory/storage on `16 GB` RAM / HDD hardware, and avoids surprising post-crash auto-execution while preserving SQLite idempotency.

### 4.8 What the Recommendation Does NOT Guarantee
- Does **not** guarantee delivery if an HDD reload stalls beyond `120s` (events expire visibly rather than executing stale).
- Does **not** validate Alternative B lifecycle timing (`UD-MP4B-001` `OUTSTANDING` and `DEP-5B-02` `/shutdown` `UNVERIFIED`).

### 4.9 Consequences of Choosing Each Alternative
- **Option A:** Lowest complexity and memory, but `60s` TTL may expire legitimate deferred work if HDD reload + heavy worker exceeds `60s`.
- **Option B:** Balanced reload margin and bounded footprint; full app restarts drop pending deferred events cleanly with audit visibility.
- **Option C:** Preserves queued automation across app restarts, but increases stale-action and post-crash authorization risk.

### 4.10 Exact Concise Approval Statement (For User Selection/Modification)
> *"I approve `DEC-5B-04` Option [A / B / C] as design policy for `WP-5B-05` only (implementation not authorized), preserving fail-closed overflow and `G + 1` revalidation."*

### 4.11 Unverified Dependencies
- `UD-MP4B-001` Alternative B lifecycle validation (**`OUTSTANDING`**) and actual HDD reload latency.
- `DEP-5B-02` (`llama-server.exe` `/shutdown` endpoint — **`UNVERIFIED`**).
- `DEC-5B-01` (SQLite checkpoint/state trust anchor).

### 4.12 Gate 0 Exit Impact
- Blocks **`WP-5B-05` only**; does **not** block `WP-5B-01`–`04`, `06`, `07`.

---

## 5. Cross-Decision Consistency Review

1. **SQLite Rollback (`DEC-5B-01`) vs. Backup/Recovery & `WP-5B-07` (`DEC-5B-02`):** If `DEC-5B-01` selects Option 1 or Option 2B, `DEC-5B-02` must continue to disclose that local SQLite spending limits are **best-effort accounting only** (not tamper-proof against `Class 3` same-user rollback). Under Option 2B, backup restoration must fail closed and prompt the user rather than silently accepting an older ledger/checkpoint.
2. **Cloud Spending (`DEC-5B-02`) vs. Offline Operation & Provider Failures:** `DEC-5B-02` applies to `WP-5B-07` online cloud calls only; offline local chat (`G2-DEC-02` Class O) and future local diffusion (`UD-MP4B-005` / `DEP-5B-06` `OUT OF SCOPE`) remain unaffected by cloud provider outages or unreadable cloud budget ledgers.
3. **`EventRouter` Retention (`DEC-5B-04`) vs. Memory Limits & Alternative B (`UD-MP4B-001`):** Bounding deferred events (`64` / `120s` in Option B) prevents unbounded growth on the `16 GB` / `i3-6100T` / HDD host without assigning an unapproved numeric Coordinator memory reserve (`UD-MP4B-002`). Actual `~10–35s` reload timing remains unverified until `UD-MP4B-001` lifecycle validation is authorized.
4. **Interaction with `G2-DEC-01`–`07` & `DEC-5B-06`:**
   - Under `G2-DEC-02` (`USER APPROVED — DESIGN POLICY ONLY`), `WP-5B-05` lifecycle transitions and `WP-5B-07` cloud image-gen consent/dispatch are **Class M** (blocked fail-closed if durable security audit logging is unavailable under `DEC-5B-06`).
   - `DEC-5B-04` queue-full rejection and `G2-DEC-05` (`64`-entry emergency diagnostic buffer) both enforce bounded capacity and preserve security/cancellation visibility without replacing durable audit logs.
5. **Windows 10 Compatibility & Unverified Dependencies:** `DEC-5B-01` Option 3 depends on `DEP-5B-04` (TPM `UNVERIFIED`), `DEC-5B-04` depends on `DEP-5B-02` (`/shutdown` `UNVERIFIED`), and `WP-5B-06`/`07` depend on `DEP-5B-01`/`05` (`UNVERIFIED`). None of these unverified dependencies are claimed validated here.
