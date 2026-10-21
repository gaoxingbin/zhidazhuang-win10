# 0.522 two-column UI — completed checkpoint

Base: original 0.521 `02c4cafa9053c2bd2f03071ea84b19c7a88ab9c0`.
Isolated branch: `v0522-two-column-20261021`.
Tested code: `d35a1ccd68c30f6e0429fbffdbea21a986a81346`.
Original 0.51, 0.52, 0.511 and 0.521 branches, releases and profiles preserved.

## Result

Default width is one third of the screen. Native edge resizing and an explicit maximize/restore button remain optional. Two aligned cards show current-round statistics and all seven original asset lines, separated by a vertical divider. Larger statistics, asset figures and B/P text. History, tools and window zoom are accessible from a fixed top toolbar. Historical values continue updating while the history popup is hidden.
All original financial labels and values remain. Account lines are displayed using StringVars traced from the original fund_text, without recalculating or reformatting amounts. Auxiliary next-round, tie, preview and save-tier controls remain in More Functions.
26 original core modules are byte-identical. version_policy.py changes APP_VERSION only. complete_transfer.py changes edition profile and prior-version source lookup paths only. desktop_app.py changes default profile folder only; every original action handler and numerical render expression remains unchanged. Schema 3 and the 3,000,000-hand limit are unchanged.

## Validation

Windows Actions run `39651662556`, job `119401288385`: success. 25 regression commands passed. One optional personal-Excel fixture comparison not run because that workbook is absent from the build; this task makes no formula changes. 20 original native checks and six new two-column checks passed. 12 transfer/crash tests and 10 interoperability directions using actual pinned 0.51/0.52/0.511/0.521 cores passed. Actual packaged EXE, installation, reinstall, uninstall/data retention and original 0.4.1 coexistence checks passed. Final 620x768 screenshot visually reviewed.
Environment: Windows Server 2022 automated runner. Windows 10 physical client verification remains with the user. No actual user records imported or changed remotely.

## Delivery and continuation

Release: https://github.com/gaoxingbin/zhidazhuang-win10/releases/tag/v0.522-complete-transfer-candidate
Installer: ZhiDaZhuang-v0522-Compact-Independent-Setup.exe
Size: 12,310,742 bytes.
SHA256: 0cc2243c6a7fde2f22caacee7f0d356dc0600979e99d11c83fe68ed0941cd6d6
Artifact: 12370468005, v0522-transfer-windows-evidence.
AppId: EBBF9809-C5E0-4C80-9279-6AF597F68DB2.
Data: %LOCALAPPDATA%/ZhiDaZhuang16-Compact-v0522.
Close 0.521 before choosing More Functions → automatic old-version import in 0.522. Its 0.521 source is preferred; complete ZIP import/export and pre-import safety backup remain unchanged. Import continues one complete history, without merging divergent histories or providing live synchronization.

Reports: delivery_reports/v0522-accounting-preservation.json, v0522-windows-final.json, v0522-windows-compatibility.json, v0522-installer-acceptance.json, v0522-cross-version-acceptance.json.
