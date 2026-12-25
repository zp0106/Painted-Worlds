"""Content-defined pack chunks; same byte boundaries across updates.
The entire original pack remains available as a compatibility fallback.
"""
import hashlib
from pathlib import Path
MIN=128*1024; MAX=1024*1024; MASK=(1<<18)-1
GEAR=[((i+1)*0x9e3779b1 & 0xffffffff)^(((i+1)*0x85ebca6b & 0xffffffff)>>13) for i in range(256)]
def ranges(data):
    start=h=0
    for i,b in enumerate(data):
        h=((h<<1)+GEAR[b])&0xffffffff
        n=i+1-start
        if n>=MIN and ((h&MASK)==0 or n>=MAX):
            yield start,i+1
            start=i+1;h=0
    if start<len(data):yield start,len(data)
def create(pack:Path,folder:Path):
    data=pack.read_bytes();folder.mkdir(parents=True,exist_ok=True)
    chunks=[]
    for a,b in ranges(data):
        part=data[a:b];sha=hashlib.sha256(part).hexdigest()
        (folder/(sha+'.bin')).write_bytes(part)
        chunks.append({'hash':sha,'size':len(part)})
    return {'name':pack.name,'size':len(data),'hash':hashlib.sha256(data).hexdigest(),'chunks':chunks}
