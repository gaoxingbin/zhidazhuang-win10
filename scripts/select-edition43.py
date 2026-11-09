from pathlib import Path
import os
side=os.environ.get('EDITION_DIRECTION','B')
assert side in ('B','P')
brand='只打庄' if side=='B' else '只打闲'
profile=('ZhiDaZhuang81858-B-43' if side=='B' else 'ZhiDaXian81858-P-43')
Path('edition.py').write_text(f"DIRECTION={side!r}\nNAME={brand+'81858-43'!r}\nPROFILE={profile!r}\n",encoding='utf-8')
p=Path('build/installer-43.iss');s=p.read_text(encoding='utf-8').replace('只打闲','只打庄').replace('ZhiDaXian81858-P-43','ZhiDaZhuang81858-B-43').replace('81858143-4858-4343-8043','81858043-4858-4343-8043')
if side=='P':s=s.replace('只打庄','只打闲').replace('ZhiDaZhuang81858-B-43',profile).replace('81858043-4858-4343-8043','81858143-4858-4343-8043')
p.write_text(s,encoding='utf-8')
