# Checkpoint installer attempt status

Source checked: 33f099ee0cdf0704918d80a0e77d8aee5c23a432.
Installer workflow checkpoint: ab7be4f51b3e7b9e51ee553fa7035ecef726d89a.
Branch: 81858-checkpoint-profit-20261025.

## Verified locally
- tests/test_checkpoint_profit_20261025.py: 5 tests passed.
- tests/test_desktop_actions.py: 10 desktop handler checks passed.
- Downloaded Python source snapshot compiles.
- Local tests use Linux and simulated widget interfaces; they are not Windows native UI or Windows 10 installation acceptance.

## Installer pipeline changes
The workflow now compiles a separate Inno Setup installer after packaged Tk smoke tests. Installer GUID, installation folder, shortcut names and application data folder are distinct from the original and weighted versions. It stages the existing installer acceptance script with the checkpoint identity, then checks installation, native startup, reinstall, uninstall data retention and reopening retained history. A successful run uploads Setup and a SHA256 verification report explicitly marked not Windows 10 verified.

## Actual remote result
Previous workflow run 40251362782, including retry attempt 2, failed before steps.
New installer workflow run 40254634296 also failed before steps.
Latest job 121353733757: completed/failure, steps null.
Job-log retrieval returned 404 BlobNotFound.
Artifacts list is empty.
The exact GitHub service/account error cannot be determined from available job data; billing, account permissions or quota must not be asserted without evidence.

## Remaining blocker
A working authorized native Windows build runner is required. No Setup.exe has been generated or delivered in this attempt. Do not call the source ZIP an installer, or mark Windows Server checks / Windows 10 real-machine acceptance as passed.
