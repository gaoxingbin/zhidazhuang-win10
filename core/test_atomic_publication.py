from pathlib import Path
import tempfile,threading,time,json
from unittest.mock import patch
from backup_core import publish_new
from storage_policy import local_data_directory

def run():
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);source=root/'source';target=root/'destination'
        source.write_bytes(b'ABCD'*1024*1024)
        errors=[]
        def observe():
            while not done.is_set():
                if target.exists() and target.stat().st_size!=source.stat().st_size:errors.append('partial')
                time.sleep(.0001)
        done=threading.Event();watcher=threading.Thread(target=observe);watcher.start()
        try:publish_new(source,target)
        finally:done.set();watcher.join()
        assert not errors and target.read_bytes()==source.read_bytes()
        try:publish_new(source,target)
        except ValueError:pass
        else:raise AssertionError('overwrite accepted')
        denied=root/'unsupported'
        with patch('backup_core.os.link',side_effect=OSError('unsupported filesystem')):
            try:publish_new(source,denied)
            except OSError:pass
            else:raise AssertionError('unsupported publication accepted')
        assert not denied.exists()
        assert not list((root/'.rsync-tmp').iterdir())
        assert local_data_directory({'LOCALAPPDATA':str(root/'local')},'win32',root)==root/'local'/'ZhiDaZhuang16'
    result={'status':'passed','tests':['目标文件出现时大小完整','已存在目标拒绝覆盖','不支持原子发布时明确失败且目标不存在','中间文件清理','Windows本地用户目录路径选择'],
            'limits':['本环境支持硬链接','未在Windows或FAT/exFAT U盘测试','防护不代表既有故障根因已锁定或断电验证通过']}
    Path(__file__).with_name('原子发布测试结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':run()
