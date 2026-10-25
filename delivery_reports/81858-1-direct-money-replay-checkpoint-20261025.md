# 81858-1 isolated checkpoint — 2026-10-25 10:27 America/New_York

**Release approval: NO.** Development branch only. No original branch, real database, backup or Setup.exe changed.

## Source audit and change
- Latest pre-work head was `c2a156bf1243e1e331a3f3a078179638a5eb6236`.
- Audited `core/application_core.py`, `core/ledger_engine.py`, `core/storage_core.py`, and direct ledger regression tests.
- Identified a replay/financial correctness gap: the direct `Ledger.record()` boundary accepted decimal-string modern B/P amounts such as `"0.01"`, but `ledger_engine.numeric()` ignores strings, so the entry could be recorded as a **zero-dollar hand**. Modern direct cash strings could similarly be silently ignored; invalid cash precision was not rejected at this boundary.
- New modern direct-entry records normalize valid cent-precise strings/Decimal values into replayable numeric payloads before saving; cash adjustments receive the same precision/range checks. Existing raw stored payloads are recognized first for idempotent retries and are not reinterpreted. Legacy event replay logic is unchanged.
- Added synthetic isolated regression coverage for string/Decimal cent stakes, direct cash cents and negative adjustments, malformed cash, persisted numeric payload replay and idempotent retry.
- Checkpoints: `38adb662`, `f477aa05`, `9ceb1ec0`, `e5c53a67`.

## Actual GitHub Actions evidence
- Latest native all-B 3M: run [40202244386](https://github.com/gaoxingbin/zhidazhuang-win10/actions/runs/40202244386) at commit `9ceb1ec0`: failed before runner steps (`steps=null`, `logs_url=null`).
- Latest native mixed 3M: run [40202244380](https://github.com/gaoxingbin/zhidazhuang-win10/actions/runs/40202244380): same pre-step failure.
- Latest Python validation: run [40202256378](https://github.com/gaoxingbin/zhidazhuang-win10/actions/runs/40202256378) at `e5c53a67`: same pre-step failure.
- Latest full synthetic regression: run [40202256499](https://github.com/gaoxingbin/zhidazhuang-win10/actions/runs/40202256499): same pre-step failure.
- Previous native run [40201134488](https://github.com/gaoxingbin/zhidazhuang-win10/actions/runs/40201134488) job logs returned 404 BlobNotFound. Do not attribute a 0-step failure to application arithmetic or treat it as a passing test.
- **New fixes have not passed CI or Windows tests.** Historical Windows Server 2022 all-B 3M and synthetic 0.4.1 cross-version successes remain evidence for older commits only.

## Preserved branch and remaining release gates
- Original `81858-daily-period-turnover-20261023` was read at `91b839a0c8928c0b6fec2884e61247b3fda195a8`, unchanged.
- Still require latest-head runnable Python regression, mixed and all-B 3M, complete backup/restore and virtual isolation, real 0.4.1 user archive migration, original formula reconciliation and Windows 10 physical machine install/recovery.
- Windows Server 2022 tests cannot substitute for Windows 10 physical validation; no verified formal Setup.exe delivered.
