# Private Windows candidate

2026-10-20: repository gaoxingbin/zhidazhuang-win10 verified private, with pull/push permission. Existing README and history are preserved. Only source/configuration/synthetic tests are submitted. No Excel, databases, personal backup files or real casino history.

The latest source continues the saved 3-million-hand program, retains 2500-hand batches and adds isolated virtual targets. Capacity remains 3 million. Synthetic feature tests passed; complete 3m schema2 migration and Windows10 client validation are not yet complete. Editing old hands after virtual targets exist is safely blocked until round ownership correction has been verified. Do not distribute as a final accepted release.

The workflow builds a candidate on Windows Server 2022, checks the executable, installs/uninstalls/reinstalls it using isolated generated data, and retains an actual Setup.exe only if compilation succeeds. Windows Server checks do not constitute Windows10 client acceptance.
