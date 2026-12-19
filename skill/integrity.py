from pathlib import Path
from hashlib import sha256
import sys
root=Path(__file__).resolve().parents[1]
path=root/'SHA256SUMS'
def digest(p):return sha256(p.read_bytes()).hexdigest()
if '--freeze' in sys.argv:
 files=[p for folder in ('experiment','skill','.opencode','report') for p in (root/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and not p.name.startswith('~') and p.name!='replay.json']
 path.write_bytes(''.join(digest(p)+'  '+p.relative_to(root).as_posix()+'\n' for p in sorted(files,key=lambda f:f.as_posix())).encode())
lines=path.read_text(encoding='utf8').splitlines()
for line in lines:
 h,n=line.split('  ',1)
 assert h==digest(root/n),n
print('verified',len(lines),'files')
