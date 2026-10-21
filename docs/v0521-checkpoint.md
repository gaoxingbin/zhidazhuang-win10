# 0.521 compact complete-transfer checkpoint — 2026-10-21

User scope: copy original 0.52, add complete import/export and automatic safety backup. Preserve its compact layout, popup history, fonts, recording controls, accounting algorithms and all original releases/user data. Do not apply the 0.511 layout swap to this compact edition.

Exact source: 136c415075ea244b7d01ae742d2f0cdc92f7cf7c; tree 8900aa8044468357ba01d2cfc89f12656a41687d. Version 0.521, new installation identity and ZhiDaZhuang16-Compact-v0521 data directory. Original 0.52 is stored in ZhiDaZhuang16-Compact-v052, separately from classic 0.51 and 0.511.

Original source SHA blobs matched before editing. Six accounting/storage engine files remain byte-identical to original 0.52 and equivalent to 0.51/0.511. Existing backup/restore plus the verified 0.511 complete-transfer implementation are reused. The only restore extension is the optional whole-table validator before activation.

Added operations are in existing More Functions popup. Default import prefers original compact 0.52 profile; explicit file import supports 0.51/0.511/0.52 full ZIPs, active.json or closed SQLite. Does not merge diverged record histories or provide live sync. Source version/path is shown before confirmation. Duplicate input is a no-op; target safety backup and transaction recovery retained.

Local tests: 12 transfer/crash/disk-full tests passed. Actual peer core sources for 0.51, 0.52, 0.511 and 0.521 used in isolated subprocesses: eight complete-transfer directions to 0.511/0.521 passed, including all tables/BLOBs, real/virtual funds, settings, charts and next global hand. Windows workflow repeats these against pinned GitHub source checkouts, original compact native UI and full original regression/build/install tests.

No user database or actual Windows10 client was accessed. Installer must be built and verified before delivery. Original 0.52, 0.51 and 0.511 releases must not be overwritten. Branch: v0521-complete-transfer-20261021.

## Final automated candidate result

Windows run 39623520881 passed on commit 2854e69fb20f14aae179c7f40be887a74467b188. Actual pinned peer-source matrix: eight transfer directions passed. Twelve transfer/crash cases, twenty compact native UI checks, twenty-four regression commands, installed EXE, installation/reinstall/uninstall/data retention and preserved older installer coexistence checks passed. One optional personal Excel fixture import test was not rerun because the private source workbook is not included in the build. Existing accounting algorithms were not changed.

Release: https://github.com/gaoxingbin/zhidazhuang-win10/releases/tag/v0.521-complete-transfer-candidate
Installer SHA256: 092c80a9efc7c00e0590d851fa34b0c5d0264664006e8826dccb9a123853b54d

Original compact layout was checked against pinned 0.52 source: only transfer entries in the existing operations list changed. Screenshot 1366x768 visually inspected after build. No layout swap from 0.511 was applied.

Remaining: user's Windows10 physical computer verification and actual saved-data selection/import. No user database has been remotely migrated. Preserve originals and validate counts/funds/current round/virtual entries/tiers before continuing real recording in the imported edition.
