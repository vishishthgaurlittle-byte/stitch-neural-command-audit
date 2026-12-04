# KAATYA — Phase 5 Gate 2 Review Checklist

**Repository:** `vishishthgaurlittle-byte/stitch-neural-command-audit`  
**Branch:** `main`  
**Baseline Commit:** `62876853b6491bbdfdd3a3ec4f541871cd3e764e`  
**Gate 2 Status:** `NOT PASSED`

---

## 1. Gate 1 Closeout Verification

- [x] Gate 1 authorization baseline (`a2ffa28a9c6ae8a7da0b5ec4085ea77ed43e301f`) respected; no implementation code written (`APP_SRC_TAURI_EXISTS=False`).
- [x] Latest Gate 1 commit (`62876853b6491bbdfdd3a3ec4f541871cd3e764e`) verified on `main` with exact byte counts and SHA-256 hashes for all 3 Gate 1 files.
- [x] `DEP-5B-02` startup `--api-key-file` probe passed (`READ_ONCE_AT_STARTUP`) and `UNVERIFIED` subcomponents (`Host`-header, socket inheritance, `/shutdown`) explicitly documented.
- [x] `DEP-5B-03` probed subtests passed (`dacl_option_c`, `atomic_rename`, `flush_file_buffers` API-level) and `UNVERIFIED` subcomponents (`Win32 JobObject`, `GetExtendedTcpTable`, `FILE_FLAG_OPEN_REPARSE_POINT`, AV filter interference) explicitly documented.
- [x] `OBS-G1-01 — ACE parser header/size validation` logged as a bounded hardening observation (not a test failure).
- [x] Disposable probe root `%LOCALAPPDATA%\KAATYA_GATE1_PROBE\` removed (`PROBE_DIR_EXISTS=False`) and zero AI processes left running (`RUNNING_AI_PROCS=0`).

---

## 2. Gate 2 User Decision Sign-Off Required (`PROPOSED` -> `APPROVED`)

- [ ] `G2-DEC-01`: Approve `75%` and `90%` pre-exhaustion warning thresholds for the `100 MiB` security audit reserve.
- [ ] `G2-DEC-02`: Approve Class M (mandatory security-sensitive) vs. Class O (ordinary functionality, including pure local chat) action classification.
- [ ] `G2-DEC-03`: Approve logger failure alerting and temporary Class M fallback/blocking behavior.
- [ ] `G2-DEC-04`: Approve `95 MiB` recovery hysteresis threshold before lifting temporary Class M blocks.
- [ ] `G2-DEC-05`: Approve `64–128` entry emergency in-memory ring buffer behavior and sizing.
- [ ] `G2-DEC-06`: Approve `90-day` retention alignment and non-silent deletion policy.
- [ ] `G2-DEC-07`: Approve or reject `>90-day` auto-purge (allowed only with explicit user approval).
- [ ] `G2-DEC-08`: Approve remaining `DEC5B06_ENGINEERING_SPECIFICATION.md` engineering details.

---

## 3. Gate 2 Exit Criteria (Must All Be Satisfied Before Any Implementation Authorization)

- [ ] All 8 Gate 2 decisions (`G2-DEC-01` through `G2-DEC-08`) explicitly decided by the user and recorded in documentation.
- [ ] Any remaining `UNVERIFIED` dependencies required by the target work package are either validated via a separate authorized Gate 1/Gate 2 probe or explicitly scoped out of the target work package.
- [ ] Production ACE parsing requirement from `OBS-G1-01` (`ACE_HEADER.AceType` and `ACE_HEADER.AceSize` validation prior to struct cast) incorporated into implementation acceptance criteria.
- [ ] Separate, explicit user authorization issued defining the exact permitted paths, scope, and verification criteria for `WP-5B-01` (with `WP-5B-02` through `WP-5B-07` remaining `NOT AUTHORIZED` unless separately authorized).
