# 0.5.1 UI-only independent installation candidate
Base: v0.5.1 original business logic / core, no change to financial calculations or record schema.
Default: 38% desktop width at right, resizable; stable dashboard layout.
Compact presentation: current round | assets | history, draggable dividers.
Lower record pane: at least 55%, targeted 60%; native 390 x 700 test measured 10 rows.
Independent installer: separate AppId A27B2BF4-491E-47B7-B9C8-A49BCE1EED61, installation folder, shortcuts; keep original v0.4.1/v0.5.1 intact.
The editions share user data stored in LOCALAPPDATA/ZhiDaZhuang16. NEVER launch both concurrently. Back up real user data before client installation.
Validation: Windows native workflow 39556996183 passed (includes deterministic synthetic last30 chart run).
No Windows10 physical computer approval yet.

Build continuation: changed ONLY the legacy installer identity assertion in the synthetic 5001-hand test; the original identity must remain unused by this independent installer.
