"""Durable audit with identity/length/tail checks and a verifiable hash chain."""
from datetime import datetime,timezone
import hashlib,json,os,time,uuid
from pathlib import Path
from storage_policy import local_data_directory
def hash_file(path):
    digest=hashlib.sha256()
    with open(path,'rb') as source:
        for block in iter(lambda:source.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()
def file_info(path):
    path=Path(path).resolve()
    try:
        stat=path.stat();return {'path':str(path),'size':stat.st_size,'device':stat.st_dev,'inode':stat.st_ino,'mtime_ns':stat.st_mtime_ns,'ctime_ns':stat.st_ctime_ns}
    except FileNotFoundError:return {'path':str(path),'exists':False}
def encoded(item):return json.dumps(item,ensure_ascii=False,sort_keys=True).encode()
class AuditLog:
    def __init__(self,directory=None):
        directory=Path(directory or os.environ.get('ZDB_AUDIT_DIRECTORY') or local_data_directory()/'audit');directory.mkdir(parents=True,exist_ok=True)
        self.operation_id=uuid.uuid4().hex;self.path=directory/(str(time.time_ns())+'_'+self.operation_id+'.jsonl')
        self.handle=self.path.open('x+b',buffering=0);self.handle.flush();os.fsync(self.handle.fileno())
        stat=os.fstat(self.handle.fileno());self.identity=(stat.st_dev,stat.st_ino)
        self.expected_size=0;self.last_line=b'';self.sequence=0;self.previous_hash='0'*64
    def _check(self):
        opened=os.fstat(self.handle.fileno())
        try:linked=self.path.stat()
        except FileNotFoundError:linked=None
        valid=linked is not None and (linked.st_dev,linked.st_ino)==self.identity and (opened.st_dev,opened.st_ino)==self.identity and opened.st_size==self.expected_size
        if valid and self.last_line:
            self.handle.seek(-len(self.last_line),os.SEEK_END);valid=self.handle.read(len(self.last_line))==self.last_line
        if valid:return
        evidence={'event':'audit_identity_or_content_changed','audit_path':str(self.path),'expected_identity':self.identity,'opened_identity':[opened.st_dev,opened.st_ino],
                  'linked_identity':[linked.st_dev,linked.st_ino] if linked else None,'expected_size':self.expected_size,'observed_size':opened.st_size,'sequence':self.sequence,'pid':os.getpid(),'time_ns':time.time_ns()}
        try:
            directory=self.path.parent/'diagnostics';directory.mkdir(exist_ok=True)
            with (directory/(self.operation_id+'-'+str(time.time_ns())+'.json')).open('xb') as output:
                output.write(encoded(evidence));output.flush();os.fsync(output.fileno())
        except OSError:pass
        raise RuntimeError('审计日志身份、长度或内容异常，停止操作；'+encoded(evidence).decode())
    def record(self,event,path,sha256=None,**details):
        self._check()
        item={'utc':datetime.now(timezone.utc).isoformat(),'time_ns':time.time_ns(),'pid':os.getpid(),'operation_id':self.operation_id,
              'event':event,'file':file_info(path),'sha256':sha256,'details':details,'sequence':self.sequence+1,'previous_hash':self.previous_hash,'audit_identity':list(self.identity)}
        digest=hashlib.sha256(encoded(item)).hexdigest();item['entry_hash']=digest;line=encoded(item)+b'\n';self.handle.seek(0,os.SEEK_END)
        if self.handle.write(line)!=len(line):raise OSError('审计日志未完整写入')
        self.handle.flush();os.fsync(self.handle.fileno());self.expected_size+=len(line);self.last_line=line;self.sequence+=1;self.previous_hash=digest;self._check()
    def close(self):
        if hasattr(self,'handle') and not self.handle.closed:self.handle.close()
    def __del__(self):self.close()
def verify_audit(path):
    previous='0'*64;count=0
    with Path(path).open('rb') as source:
        for raw in source:
            if not raw.endswith(b'\n'):raise ValueError('审计末行未完整保存')
            item=json.loads(raw)
            if 'entry_hash' not in item:raise ValueError('旧格式日志无链校验')
            digest=item.pop('entry_hash')
            if item['sequence']!=count+1 or item['previous_hash']!=previous or hashlib.sha256(encoded(item)).hexdigest()!=digest:raise ValueError('审计链校验失败')
            previous=digest;count+=1
    return {'status':'passed','entries':count,'last_hash':previous}
