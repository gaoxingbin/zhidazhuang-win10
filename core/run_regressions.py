from pathlib import Path
import argparse,json,subprocess,sys,tempfile,shutil,time,os

ROOT=Path(__file__).resolve().parent

def run(source,only=None):
    source=Path(source).resolve()
    results=[]
    for test in sorted((ROOT/'checks').glob('test_*.py')):
        if only and test.stem.removeprefix('test_') not in only:continue
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary)
            for module in list(ROOT.glob('*.py'))+list(ROOT.glob('*.json')):
                if module.name!='run_regressions.py':shutil.copyfile(module,folder/module.name)
            shutil.copyfile(test,folder/test.name)
            command=[sys.executable,str(folder/test.name)]
            if test.name=='test_import.py':command.append(str(source))
            environment=os.environ.copy();environment['ZDB_AUDIT_DIRECTORY']=str(folder/'runtime-audit')
            result=subprocess.run(command,text=True,capture_output=True,env=environment)
            retained=ROOT/'regression_audit'/str(time.time_ns())/test.stem
            if (folder/'runtime-audit').exists():shutil.copytree(folder/'runtime-audit',retained)
            if result.returncode:
                failure={'status':'failed','test':test.name,'stdout':result.stdout,'stderr':result.stderr,'prior_results':results,'audit':str(retained)}
                (ROOT/('核心回归失败_'+str(time.time_ns())+'.json')).write_text(json.dumps(failure,ensure_ascii=False,indent=2),encoding='utf-8')
                raise RuntimeError(test.name+'\n'+result.stdout+'\n'+result.stderr)
            detail=json.loads((folder/'测试结果.json').read_text(encoding='utf-8'))
            assert detail['status']=='passed'
            results.append({'test':test.name,'result':detail})
            print(json.dumps({'test_passed':test.name}),flush=True)
    output={'status':'passed','suite_count':len(results),'results':results,
            'limits':['当前核心模块组合回归，不是完整程序验收','250万故障根因未定，不能据此宣布已解决','无Windows安装/图表视觉验证']}
    target=ROOT/('核心组合回归结果_候选_'+str(time.time_ns())+'.json')
    with target.open('x',encoding='utf-8') as f:json.dump(output,f,ensure_ascii=False,indent=2)
    print(json.dumps({'status':'passed','suite_count':len(results)}),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('source');parser.add_argument('--only',nargs='+');args=parser.parse_args();run(args.source,args.only)
