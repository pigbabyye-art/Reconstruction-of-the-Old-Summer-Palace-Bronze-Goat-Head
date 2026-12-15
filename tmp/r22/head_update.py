from pathlib import Path
p=Path("09_精修R2.2/05_建模/geometry/head.py")
s=Path("08_精修/05_建模/geometry/head.py").read_text().replace('Model revision R2.1','Model revision R2.2')
s=s[:s.index('def make_ear')]+'''# Angles refer to the engraving view. Anatomical left is the far ear.
# Positions are in the R2.0 three-view drawing frame, not traced depths.
FAR_EAR=[(48,146,378,7,7),(63,144,385,13,10),(78,141,390,17,11),
         (94,140,393,18.5,10.5),(110,142,393,15.5,8.6),
         (124,147.5,390,9.7,5),(135,155,386,1.05,.8)]
NEAR_EAR=[(47,145,378,7,7),(65,144,386,14,11),(82,149,395,20,12),
          (96,158,401,23.8,11.5),(105,175,405,21.5,10),
          (110,195,408,12.4,5.5),(114,214,412,.95,.86)]
def make_ear(s,side):
    guide=FAR_EAR if s==1 else NEAR_EAR
''' + s[s.index('    def pt(t,a):'):]
s=s.replace('400+s*(x-5.4*g((t-4.57)/1.18))','400+s*x')
s=s.replace('exterior=Vector((s*.58,.21,-.92)).normalized()', '''# Rotate the hollow with the leaf, avoiding a detached inner ridge.
        if s==1:
            f=smooth((t-1)/5)
            exterior=Vector((.30,.18+.47*f,-.96)).normalized()
        else:
            exterior=Vector((s*.58,.21,-.92)).normalized()''')
s=s.replace('def build(detail=True):','''def reshape():
    # Apply one monotone longitudinal remap to all facial surfaces, including
    # lid margins, nostril recesses, lip seam and philtrum. Hold the neck,
    # cheek rear and horn beds. The taper limits distortion of the nose pad.
    for obj in bpy.context.scene.objects:
        if not obj.name.startswith(('R01_','R04_')):continue
        for v in obj.data.vertices:
            x=v.co.x*500; y=1000-v.co.z*500; z=v.co.y*500+400
            u=smooth((327-z)/82)
            # easing across the orbital sidewall keeps the visible corner
            # close to the approved front projection
            temple=g((z-348)/23)*g((y-176)/23)
            dx=x*(1-.094*u-.054*temple)
            dy=y+5.7*u-.8*temple
            dz=z+27.6*u-2.5*temple
            v.co=world((400+dx,dy,dz))
        obj.data.update()
        obj['revision']='R2.2'

def build(detail=True):''')
s=s.rstrip()+'\n    reshape()\n'
p.write_text(s)

