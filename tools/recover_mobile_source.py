#!/usr/bin/env python3
"""Safely materialize a verified checkpoint ZIP even if only its central directory is damaged.

No secrets, account data, or production website state are read or written here.
"""
import hashlib
import pathlib
import struct
import sys
import zipfile
import zlib

source = pathlib.Path(sys.argv[1])
target = pathlib.Path(sys.argv[2])
raw = source.read_bytes()
print("Source bytes", len(raw), "SHA256", hashlib.sha256(raw).hexdigest(), flush=True)
print("ZIP markers", {"local": raw.count(b"PK\x03\x04"), "central": raw.count(b"PK\x01\x02"), "end": raw.count(b"PK\x05\x06")}, flush=True)
files = {}
def checked(name, payload):
    rel = pathlib.PurePosixPath(name)
    if rel.is_absolute() or '..' in rel.parts or '\\' in name or not rel.parts:
        raise ValueError("Unsafe archive member")
    if not name.endswith('/'):
        if name in files: raise ValueError("Duplicate archive member: " + name)
        files[name] = payload

try:
    with zipfile.ZipFile(source) as z:
        for entry in z.infolist():
            if not entry.is_dir(): checked(entry.filename, z.read(entry))
    print("Standard central directory verified")
except zipfile.BadZipFile as exc:
    print("Standard directory unavailable:", exc, "- verifying local headers and per-file CRC")
    files.clear()
    pos = 0
    while True:
        head = raw.find(b'PK\x03\x04', pos)
        if head < 0:
            break
        if head + 30 > len(raw):raise ValueError("Truncated local entry")
        fields = struct.unpack_from('<IHHHHHIIIHH',raw,head)
        _,version,flag,method,mtime,mdate,crc,compressed,uncompressed,namelen,extralen = fields
        namebytes = raw[head+30:head+30+namelen]
        name = namebytes.decode('utf-8' if flag & 0x800 else 'cp437')
        start = head+30+namelen+extralen
        print('LOCAL',len(files),name,'offset',head,'compressed',compressed,'uncompressed',uncompressed,'flags',flag,'method',method,flush=True)
        if flag & 1:raise ValueError("Encrypted checkpoint unsupported")
        if method == 8:
            if flag & 8:
                dz=zlib.decompressobj(-15)
                payload=dz.decompress(raw[start:])
                if not dz.eof:raise ValueError("Truncated compressed file: "+name)
                used=len(raw[start:])-len(dz.unused_data)
            else:
                used=compressed
                try:
                    payload=zlib.decompress(raw[start:start+used],-15)
                except zlib.error:
                    if name == 'public/sql-wasm.wasm':
                        print('DAMAGED sql-wasm.wasm: not copying this file; manual replacement needed',flush=True)
                        candidates=[]
                        j=start+4
                        while True:
                            j=raw.find(b'PK\\x03\\x04',j)
                            if j<0:break
                            if j+30<=len(raw):
                                try:
                                    f=struct.unpack_from('<IHHHHHIIIHH',raw,j)
                                    n=raw[j+30:j+30+f[9]].decode('utf-8')
                                    if 1<=f[9]<=160 and f[8]<20_000_000 and f[7]<20_000_000 and f[6]<2**32 and all(32<=ord(c)<127 for c in n):
                                        candidates.append((j,n))
                                except (ValueError,UnicodeError,struct.error):pass
                            j+=4
                        print('Resynchronization candidates after damaged wasm:',candidates[:50],flush=True)
                        pos=start+used
                        continue
                    raise
        elif method == 0 and not flag & 8:
            used=compressed
            payload=raw[start:start+used]
        else:raise ValueError("Unknown ZIP file encoding: "+name)
        if not flag & 8 and (len(payload)!=uncompressed or zlib.crc32(payload)!=crc):
            raise ValueError("CRC or length mismatch: "+name)
        if flag & 8:
            offset=start+used
            if raw[offset:offset+4]==b'PK\x07\x08':offset+=4
            if offset+12>len(raw):raise ValueError("Missing CRC descriptor: "+name)
            dcrc,dcompressed,duncompressed=struct.unpack_from('<III',raw,offset)
            if dcrc!=zlib.crc32(payload) or dcompressed!=used or duncompressed!=len(payload):
                raise ValueError("CRC or size mismatch in data descriptor: "+name)
            nextpos=offset+12
        else:nextpos=start+used
        checked(name,payload)
        pos=nextpos
    print("Verified local entries:",len(files),flush=True)
if len(files)<100:raise ValueError("Too few verified source files; refuse incomplete reconstruction")
target.mkdir(parents=True,exist_ok=True)
for name,payload in files.items():
    p=target.joinpath(*pathlib.PurePosixPath(name).parts)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(payload)
print("Verified and saved",len(files),"source files")
for name in sorted(files)[:80]: print("CHECKPOINT",name)
