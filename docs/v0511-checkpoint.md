# 0.511 complete transfer development checkpoint — 2026-10-21

User-approved scope: preserve original 0.51, leave existing 0.52 alone. Copy 0.51, swap whole account/history groups, keep B/P record controls beneath center account group. Add complete export/import with automatic safety backup. No accounting engine, rounding, record schema or pre-existing data changes.

Exact base: gaoxingbin/zhidazhuang-win10, preserved 0.5.1 Dell three-assets candidate f10b027d2bbb3d99c7de1264f410a822bbe1e8ad. The later compact/table55 UI candidates and 0.52 are NOT adopted.

Independent branch: v0511-complete-transfer-20261021. Application version 0.511. Distinct installer AppId, program folder, shortcut and normal desktop default profile ZhiDaZhuang16-Import0511; original ZhiDaZhuang16 remains the detected legacy source. Core Controller's explicit directories and original default remain unchanged.

Full transfer accepts verified ZIP backup, closed SQLite file, or active.json/profile; rejects open cooperating writers and escaped paths. Raw database is captured through SQLite backup including WAL. Whole database is copied; all tables, settings, application metadata, database objects and sequences are fingerprinted before activating. Existing transactional restore handles safety backup, staged activation and rollback. Duplicate full import is a no-op. This is whole-profile continuation, not branch-history merge or real-time sync.

Local synthetic transfer tests: 12 passed, including extra unknown table/BLOB, independent tiers, preview settings, real funds, virtual targets, repeated import, corrupt input, live-source refusal disk-full backup refusal, actual killed-process recovery and failures before/after activation. Additional original regression results in delivery_reports/v0511-local-regressions.json once finished.

Native Windows source UI tests and original native regressions are required before installer. Workflow .github/workflows/v0511-import.yml builds on windows-2022 and publishes only a distinct prerelease after all builder checks pass. Windows Server testing must not be described as Windows10 client approval. Current host lacks display/Windows; do not claim UI or installer passed until CI evidence exists. Never push user's databases or local audit artifacts.

Validated after the initial checkpoint: native Windows 12 transfer cases passed, full transfer UI passed, three-window native UI checks passed after accounting for the moved account panel height without reducing fonts or changing calculations. Linux 2501-hand transfer retained both batches, all-table fingerprints, money/virtual/tiers and five chart series, then continued at 2502; report in delivery_reports/v0511-2501-transfer.json.

Build under verification: https://github.com/gaoxingbin/zhidazhuang-win10/actions/runs/39619910557 at commit bcd370c133edf39deb0dfa39c6321cb20281b82d. Full original regression and installer checks still running at this checkpoint; no final installer success is claimed here.

## Final automated candidate result

Run 39619910557 PASSED. Installer, installed EXE, full regression suite, native UI, reinstall/uninstall/data retention and preserved 0.4.1 cross-version checks passed. New v0.511 migration separately tested with the unchanged v0.5.1 engine, whole-table fingerprints and synthetic source profiles. 24 regression commands passed; the personal Excel fixture is not included in the build and its optional original-file import test was not rerun. The original accounting core remains byte-identical to the preserved v0.5.1 baseline.

Release: https://github.com/gaoxingbin/zhidazhuang-win10/releases/tag/v0.511-complete-transfer-candidate
Installer SHA256: 3514be01056543f247ebd09268a4718ae07673dd6258374f9a27c61e096794ca
Tested code commit: bcd370c133edf39deb0dfa39c6321cb20281b82d.

1366x768 screenshot visually inspected after build: center account block and right history block swapped, original fonts and reference values retained, B/P controls visible below center area. Only the control gap and minimum upper-pane height accommodate the moved block.

Remaining: user Windows10 physical computer verification and actual saved-data selection/import. No claim that user data was remotely imported or that client Windows10 has been tested. Keep the original 0.51 and all its data until user verifies counts, real funds, current round, virtual entries and settings after transfer.
