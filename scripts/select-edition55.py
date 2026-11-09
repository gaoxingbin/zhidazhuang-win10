from pathlib import Path
import os
side=os.environ.get('EDITION_DIRECTION','B')
assert side in ('B','P')
brand='只打庄' if side=='B' else '只打闲'
profile=('ZhiDaZhuang81858-B-55' if side=='B' else 'ZhiDaXian81858-P-55')
Path('edition.py').write_text(f"DIRECTION={side!r}\nNAME={brand+'81858-55'!r}\nPROFILE={profile!r}\n",encoding='utf-8')
p=Path('build/installer-55.iss');s=p.read_text(encoding='utf-8').replace('只打闲','只打庄').replace('ZhiDaXian81858-P-55','ZhiDaZhuang81858-B-55').replace('81858155-5558-5555-8055','81858055-5558-5555-8055')
if side=='P':s=s.replace('只打庄','只打闲').replace('ZhiDaZhuang81858-B-55',profile).replace('81858055-5558-5555-8055','81858155-5558-5555-8055')
p.write_text(s,encoding='utf-8')


