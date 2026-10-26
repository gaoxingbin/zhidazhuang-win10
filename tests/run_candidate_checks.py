from pathlib import Path
import argparse,json,platform,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description='Synthetic regressions; native Windows and real data acceptance remain separate')
parser.add_argument('--headless',action='store_true',help='Explicitly skip native widget tests; does not certify Windows or replace the default full suite')
args=parser.parse_args()
report_path=ROOT/('候选组合测试执行报告-headless.json' if args.headless else '候选组合测试执行报告.json')
native_tests={'tests/test_turnover_ui.py','tests/test_two_column_ui.py','tests/test_transfer_ui.py','tests/test_unified_native.py','tests/test_batch_delivery.py'}
results=[]
commands=[['tests/test_turnover.py'],['tests/test_turnover_ui.py'],['tests/test_two_column_ui.py'],['tests/test_complete_transfer.py'],['tests/test_transfer_compatibility.py'],['tests/test_transfer_ui.py'],['tests/test_asset_labels_user_scenario.py'],['tests/test_original_auxiliary.py'],['tests/test_chart_cash_continuity.py'],['tests/test_unified_boundaries.py'],['tests/test_schema3_migration.py'],['tests/test_unified_history.py'],['tests/test_unified_native.py'],['tests/test_upgrade.py'],['tests/test_controller.py'],['tests/test_profile_restore.py'],['tests/test_corrections.py'],['tests/test_correction_crash.py'],['tests/test_correction_backup_revision.py'],['tests/test_backup_space_and_validation.py'],['core/run_regressions.py','core/原版只读测试资料/庄16左右注码区改动(1).xlsx']]
source_fixture=ROOT/'core/原版只读测试资料/庄16左右注码区改动(1).xlsx'
if not source_fixture.exists():
    commands=[c for c in commands if c[0]!='core/run_regressions.py']
    results.append({'command':['core/run_regressions.py'],'status':'not_run','reason':'私有构建包不含个人Excel；原始文件导入回归须在本地授权副本另验'})
for command in [['tests/test_file_stamp.py'],['tests/test_windows_uninstaller_discovery.py']]+commands+[['tests/test_batch_delivery.py']]+[['tests/test_desktop_actions.py'],['tests/test_virtual_integration.py'],['tests/test_capacity_fail_closed.py'],['tests/test_ledger_request_id_guard.py'],['tests/test_virtual_money_input_guard.py'],['tests/test_weighted_average_carryover.py'],['tests/test_three_assets_example.py'],['tests/test_windows_delivery.py']]+[['test_weighted_loss_plan.py'],['tests/test_twenty_hand_table_columns.py']]+[['-m','unittest','discover','-s','tests','-p','test_*target*.py','-v']]:
    if args.headless and command[0] in native_tests:
        results.append({'command':command,'status':'not_run','reason':'Explicit headless mode; native widgets require a separate display/Windows run'})
        report_path.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
        continue
    started=time.perf_counter();result=subprocess.run([sys.executable]+command,cwd=ROOT,text=True,capture_output=True)
    results.append({'command':command,'status':'passed' if result.returncode==0 else 'failed','seconds':time.perf_counter()-started,'stdout':result.stdout[-3000:],'stderr':result.stderr[-3000:],'platform':sys.platform,'python':platform.python_version(),'windows10_client_verified':False,'headless':args.headless})
    print(command[0],results[-1]['status'],flush=True)
    if result.returncode:print(result.stdout,flush=True);print(result.stderr,flush=True)
    report_path.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    if result.returncode:
        print('STOP: candidate regression failed; do not waste resources on further packaging',flush=True)
        sys.exit(1)
if any(item['status']=='failed' for item in results):sys.exit(1)
print('candidate automated checks passed; UI/native Windows/3m separately required; headless='+str(args.headless))


