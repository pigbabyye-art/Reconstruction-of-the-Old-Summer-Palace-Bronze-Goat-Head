from pathlib import Path
import re
f=Path('04_复核/斜视轮廓.svg')
s=f.read_text()
if 'id="vismask"' not in s:
 mask=s[s.index('<g id="plinth"'):s.index('</svg>')]
 mask=re.sub(r' id="[^"]+"','',mask)
 mask=re.sub(r'<path (?:fill="[^"]*"|stroke="none")[^>]*?/>','',mask)
 mask=re.sub(r'<circle[^>]*/>','',mask)
 mask=mask.replace('<g class="ink">','<g class="ink">')
 s=s.replace('</style>','''#vismask .ink{stroke:white;stroke-width:6}#vismask path:not([fill="none"]):not(.line):not(.gap):not(.fine){fill:black!important}#vismask .line,#vismask .gap{stroke:white;stroke-width:5}#vismask .gap{stroke-dasharray:none}</style>''').replace('</defs>','<mask id="vismask" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1085">'+mask+'</mask></defs><g mask="url(#vismask)">').replace('</svg>','</g></svg>')
 f.write_text(s)

