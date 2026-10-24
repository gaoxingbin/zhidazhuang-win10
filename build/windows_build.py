"""Windows-only candidate builder. No release approval is implied."""
import argparse,json,os,platform,shutil,struct,subprocess,sys,uuid
from pathlib import Path
from windows_acceptance import checked_report,assert_pe_x64,digest
def main():
    p=argparse.ArgumentParser();p.add_argument('--iscc',default='ISCC.exe');p.add_argument('--isolated-windows-vm',action='store_true');p.add_argument('--probe-only',action='store_true');a=p.parse_args()
    root=Path(__file__).resolve().parents[1];out=root/'build-output'/uuid.uuid4().hex;out.mkdir(parents=True)
    r={'status':'blocked','platform':platform.platform(),'installer_generated':False,'release_approved':False,'native_3m':'see preserved full-capacity report','long_duration_windows':'not_run'}
    def run(c,**kw):subprocess.run(list(map(str,c)),check=True,timeout=3600,**kw)
    try:
        if sys.platform!='win32':r['reason']='Requires native Windows Python/Tk, PyInstaller and Inno Setup';return 2
        if struct.calcsize('P')!=8 or sys.version_info[:2]!=(3,12):raise RuntimeError('Requires Windows x64 Python 3.12')
        import tkinter
        if not shutil.which(a.iscc):raise RuntimeError('ISCC unavailable')
        if not a.isolated_windows_vm:raise RuntimeError('Designate a clean isolated Windows VM')
        if a.probe_only:r['status']='prerequisites_available';return 0
        source=out/'source';source.mkdir()
        for name in ('core','tests','build','delivery_reports','docs'):shutil.copytree(root/name,source/name,ignore=shutil.ignore_patterns('__pycache__','*_audit','*.sqlite','*.zip','*.zdb-lock'))
        for name in ('desktop_app.py','desktop_acceptance.py','desktop_layout.py','desktop_history_ui.py','chart_render.py','native_capture.py','turnover_report.py','twenty_hand_target.py','weighted_loss_plan.py','test_weighted_loss_plan.py'):shutil.copy2(root/name,source/name)
        # The derivative UI imports this module at runtime; fail before packaging
        # if the isolated build snapshot omits it.
        target_module=source/'twenty_hand_target.py'
        if not target_module.is_file():
            raise RuntimeError('81858-1 twenty-hand target module missing from isolated build source')
        run([sys.executable,'-m','py_compile',target_module])
        progression_module=source/'core/target_progression.py'
        if not progression_module.is_file():raise RuntimeError('Reconstructed target progression module missing')
        run([sys.executable,'-m','py_compile',progression_module,source/'weighted_loss_plan.py'])
        r['source_sha256']={str(f.relative_to(source)):digest(f) for f in source.rglob('*') if f.is_file()}
        run([sys.executable,'-m','venv',out/'venv']);python=out/'venv/Scripts/python.exe'
        run([python,'-m','pip','install','-r',root/'build/requirements-build.txt'])
        env=dict(os.environ,PYTHONUTF8='1',ZDB_AUDIT_DIRECTORY=str(out/'audit'))
        run([python,source/'tests/run_candidate_checks.py'],cwd=source,env=env)
        checked_report([python,source/'desktop_app.py','--ui-smoke-test',out/'source-ui.json'],out/'source-ui.json',env)
        run([python,'-m','PyInstaller','--windowed','--onedir','--name','ZhiDaZhuang16','--paths',source/'core','--distpath',out/'dist','--workpath',out/'work','--specpath',out,source/'desktop_app.py'],cwd=source,env=env)
        exe=out/'dist/ZhiDaZhuang16/ZhiDaZhuang16.exe';assert_pe_x64(exe)
        checked_report([exe,'--application-check',out/'exe-application.json','--acceptance-root',out/'fixtures'],out/'exe-application.json',env)
        checked_report([exe,'--ui-smoke-test',out/'exe-ui.json'],out/'exe-ui.json',env)
        run([a.iscc,f'/DBuildRoot={out}',root/'build/installer.iss'])
        installers=list((out/'installer').glob('*.exe'))
        if len(installers)!=1:raise RuntimeError('Expected one installer')
        installer=installers[0];r.update(installer_generated=True,installer=str(installer),installer_sha256=digest(installer))
        run([sys.executable,root/'build/windows_acceptance.py','--installer',installer,'--output',out/'installation-test','--isolated-windows-vm'])
        previous=os.environ.get('ZDB_PREVIOUS_INSTALLER')
        if not previous:raise RuntimeError('Preserved previous installer required for cross-version acceptance')
        run([sys.executable,root/'build/windows_crossversion.py','--old',previous,'--new',installer,'--output',out/'cross-version-test','--current-test-install',out/'installation-test/安装目录 含中文'])
        r.update(status='candidate_checks_passed_not_release_approved',requires=['Windows 10 client verification','Windows long-duration stability']);return 0
    except Exception as error:r.update(status='failed',error=repr(error));return 1
    finally:
        with (out/'build-status.json').open('x',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
        print(out)
if __name__=='__main__':sys.exit(main())

