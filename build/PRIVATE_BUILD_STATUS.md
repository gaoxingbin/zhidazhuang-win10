# Private Windows candidate

2026-10-20: repository gaoxingbin/zhidazhuang-win10 verified private, with pull/push permission. Existing README and history are preserved. Only source/configuration/synthetic tests are submitted. No Excel, databases, personal backup files or real casino history.

The latest source continues the saved 3-million-hand program, retains 2500-hand batches and adds isolated virtual targets. Capacity remains 3 million. Synthetic feature tests passed; complete 3m schema2 migration and Windows10 client validation are not yet complete. Editing old hands after virtual targets exist is safely blocked until round ownership correction has been verified. Do not distribute as a final accepted release.

The workflow builds a candidate on Windows Server 2022, checks the executable, installs/uninstalls/reinstalls it using isolated generated data, and retains an actual Setup.exe only if compilation succeeds. Windows Server checks do not constitute Windows10 client acceptance.

Completed evidence: run 39463370124 on commit 1b59c3b4de42564394f74510418ad63247e8f1cd passed. Actual Setup SHA256: 5a166546ff141fa3f3193b767852a59f17830b0b28074cb323f91918918ceee2. The full known synthetic 3m schema1 fixture was subsequently migrated to schema2, fully replayed, backed up, restored and reopened in an independent Linux process; all 11 checks passed. Original fixture bytes remained identical. Full-scale Windows10 and long-duration validation remain outstanding. Existing-virtual-target old-hand correction remains blocked. These results supersede earlier pending-migration statements, without granting release approval.
