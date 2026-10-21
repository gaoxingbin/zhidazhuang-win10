# 0.521 compact complete-transfer checkpoint — 2026-10-21

User scope: copy original 0.52, add complete import/export and automatic safety backup. Preserve its compact layout, popup history, fonts, recording controls, accounting algorithms and all original releases/user data. Do not apply the 0.511 layout swap to this compact edition.

Exact source: 136c415075ea244b7d01ae742d2f0cdc92f7cf7c; tree 8900aa8044468357ba01d2cfc89f12656a41687d. Version 0.521, new installation identity and ZhiDaZhuang16-Compact-v0521 data directory. Original 0.52 is stored in ZhiDaZhuang16-Compact-v052, separately from classic 0.51 and 0.511.

Original source SHA blobs matched before editing. Six accounting/storage engine files remain byte-identical to original 0.52 and equivalent to 0.51/0.511. Existing backup/restore plus the verified 0.511 complete-transfer implementation are reused. The only restore extension is the optional whole-table validator before activation.

Added operations are in existing More Functions popup. Default import prefers original compact 0.52 profile; explicit file import supports 0.51/0.511/0.52 full ZIPs, active.json or closed SQLite. Does not merge diverged record histories or provide live sync. Source version/path is shown before confirmation. Duplicate input is a no-op; target safety backup and transaction recovery retained.

Local tests: 12 transfer/crash/disk-full tests passed. Actual peer core sources for 0.51, 0.52, 0.511 and 0.521 used in isolated subprocesses: eight complete-transfer directions to 0.511/0.521 passed, including all tables/BLOBs, real/virtual funds, settings, charts and next global hand. Windows workflow repeats these against pinned GitHub source checkouts, original compact native UI and full original regression/build/install tests.

No user database or actual Windows10 client was accessed. Installer must be built and verified before delivery. Original 0.52, 0.51 and 0.511 releases must not be overwritten. Branch: v0521-complete-transfer-20261021.
