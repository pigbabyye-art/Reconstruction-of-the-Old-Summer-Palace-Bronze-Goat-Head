from pathlib import Path
p=Path('05_模型/源码/robe.py')
s=Path('tmp/robe3/d4.py').read_text()
s=s.replace('u,p,h=_curve(control,(len(control)-1)*i/120)','t=9*i/60 if i<=60 else 9+10*(i-60)/60\n        u,p,h=_curve(control,t)').replace('(len(control)-1)*i/120-.16','t-.16').replace('(len(control)-1)*i/120+.16','t+.16')
s=s.replace('        ring=[]','        ring=[]\n        trim=1-.15*_ramp(min(i,120-i,abs(i-60))/4)')
s=s.replace('(-.60,h*.81)','(-.60,h*trim)').replace('(.60,h*.76)','(.60,h*trim)')
s=s.replace('    middle=[(400.,y,z) for x,y,z in sections[60]]','    middle=[(400.,y,z) for x,y,z in sections[60]]')
s=s.replace('h += fan(7.70,.98)*3.2','h += fan(7.70,.98)*2.8').replace('h += fan(-8.30,.98)*3.2','h += fan(-8.30,.98)*2.8')
p.write_text(s)
