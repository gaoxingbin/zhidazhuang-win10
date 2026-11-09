from pathlib import Path
import os
side=os.environ.get('EDITION_DIRECTION','B')
assert side in ('B','P')
brand='只打庄' if side=='B' else '只打闲'
profile=('ZhiDaZhuang81858-B-42' if side=='B' else 'ZhiDaXian81858-P-42')
Path('edition.py').write_text(f"DIRECTION={side!r}\nNAME={brand+'81858-42'!r}\nPROFILE={profile!r}\n",encoding='utf-8')
p=Path('build/installer-42.iss');s=p.read_text(encoding='utf-8').replace('只打闲','只打庄').replace('ZhiDaXian81858-P-42','ZhiDaZhuang81858-B-42').replace('81858142-4858-4242-8042','81858042-4858-4242-8042')
if side=='P':s=s.replace('只打庄','只打闲').replace('ZhiDaZhuang81858-B-42',profile).replace('81858042-4858-4242-8042','81858142-4858-4242-8042')
p.write_text(s,encoding='utf-8')
