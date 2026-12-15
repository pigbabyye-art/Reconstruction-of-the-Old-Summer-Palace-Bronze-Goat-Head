from pathlib import Path
p=Path('05_模型/源码/robe.py')
s=Path('tmp/robe3/d3.py').read_text()
s=s.replace('3.8*_ridge((p-10.53-.42*(u-1.65)**2)/.33)','1.2*_ridge((p-11.93-.42*(u-1.65)**2)/.64)').replace('band(12.3,1.9)*5.2','band(12.8,1.7)*3.45')
s=s.replace('    _closed(name,sections)','''    # Split at the back seam so the two overlapping front flaps stay
    # separate solids. A shared planar scarf prevents a notch at the nape.
    middle=[(400.,y,z) for x,y,z in sections[60]]
    sections[60]=middle
    _closed('R06_inner_facing',sections[:61])
    _closed('R06_outer_facing',sections[60:])''')
s=s.replace('def _lapel(name,control):','def _lapel(control):').replace("_lapel('R06_crossed_lapel',","_lapel(")
s=s.replace('z+dz*r/d+5*exp(-((z-155)/33)**2)','z+dz*r/d+7.8*exp(-((z-155)/38)**2)')
s=s.replace('h += fan(-1.46,.9)*5.4','h += fan(-1.46,.9)*3.0').replace('h += fan(-.89,.94)*3.6','h += fan(-.89,.94)*2.5')
s=s.replace('h += fan(-1.20,1.06)*5.9','h += fan(-1.20,1.06)*4.0').replace('h += fan(-.66,1.02)*5.8','h += fan(-.66,1.02)*3.8')
s=s.replace('h += fan(-1.81,1.60)*(8.2','h += fan(-1.81,1.60)*(7.3')
s=s.replace('    return (x+dx*r/d','    return (x+dx*r/d')
s=s.replace('(568,471,238)','(565,474,238)').replace('(562,482,239)','(566,480,239)').replace('(582,464,198)','(579,464,202)').replace('(617,481,233)','(621,486,237)')
s=s.replace('(.65,h),','(.50,h),(.60,h*.76),(.71,h),')
s=s.replace('(.9,h*.93),','(.9,h*.93),')
p.write_text(s)
