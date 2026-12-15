from pathlib import Path
t=Path("tmp/robe21")
s=(t/'before.py').read_text()
s=s[:s.index('    # Three curved')]+(t/'pleats').read_text()+s[s.index('def _surface'):]
s=s.replace('n=192','n=272').replace('steps=7','steps=9')
s=s.replace('trim=1-.15','trim=1-.25').replace('(-.69,h),(-.60,h*trim),','(-.74,h),(-.60,h*trim),').replace('(.71,h)','(.74,h)')
s=s.replace('w*=1-.61','w*=1-.32').replace('h=max(h,1.)','h=max(h,1.)-4.1*_ramp((abs(i-60)-54)/6)')
s=s.replace('    _ring(486','    _ring(486').replace('(566,590,180)','(573,590,175)').replace('(574,649,181)','(578,649,175)').replace('(570,710,164)','(585,710,174)').replace('(594,761,166)','(596,761,176)')
s=s.replace('(642,593,210)','(638,593,216)').replace('(634,540,210)','(630,540,209)').replace('(665,719,222)','(660,719,211)')
s=s.replace('(389,708,168)','(395,712,172)').replace('(395,735,161)','(397,735,175)').replace('(402,757,168)','(402,757,178)').replace('(408,782,174)','(405,782,177)').replace('(404,806,162)','(404,806,175)')
s=s.replace('(303,754,183)','(303,754,173)').replace('(314,696,156)','(307,696,161)').replace('(300,661,158)','(300,661,163)')
Path('08_精修/05_建模/geometry/robe.py').write_text(s)
