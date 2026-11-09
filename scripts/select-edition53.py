from pathlib import Path
import os
side=os.environ.get('EDITION_DIRECTION','B')
assert side in ('B','P')
brand='只打庄' if side=='B' else '只打闲'
profile=('ZhiDaZhuang81858-B-53' if side=='B' else 'ZhiDaXian81858-P-53')
Path('edition.py').write_text(f"DIRECTION={side!r}\nNAME={brand+'81858-53'!r}\nPROFILE={profile!r}\n",encoding='utf-8')
p=Path('build/installer-53.iss');s=p.read_text(encoding='utf-8').replace('只打闲','只打庄').replace('ZhiDaXian81858-P-53','ZhiDaZhuang81858-B-53').replace('81858153-5358-5353-8053','81858053-5358-5353-8053')
if side=='P':s=s.replace('只打庄','只打闲').replace('ZhiDaZhuang81858-B-53',profile).replace('81858053-5358-5353-8053','81858153-5358-5353-8053')
p.write_text(s,encoding='utf-8')

