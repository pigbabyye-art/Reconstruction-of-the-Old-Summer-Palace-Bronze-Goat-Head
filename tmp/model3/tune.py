from pathlib import Path
D=Path('05_模型/源码')
p=D/'head.py'
s=p.read_text().replace('337+20*u','332+19.1*u').replace('4.2+.91*(sin(tau*j/36)**2)','5.03+.37*(sin(tau*j/36)**2)').replace('2.65*sin(tau*j/36)','3.1*sin(tau*j/36)').replace('5.98','6.18')
s=s.replace('rads.append(.1+1.03*(1-f**3))','rads.append(.08+1.13*(1-f**3))').replace('tube(\'R04_Mouth_',"""path.insert(0,Vector((400,267.05,247.88)))
    rads.insert(0,.94)
    path[1].x=400+s*1.35
    tube('R04_Mouth_""")
s=s.replace('1.62*g((u+2)/4)-1.15*g((u-2)/2)','1.03*g((u+2)/4)-.73*g((u-2)/2.1)').replace('smooth((c+.3)/.95)','smooth((c+.08)/.88)').replace('17*(1-c)+.9*sin','25*(1-c)+1.15*sin')
s=s.replace('p=Vector((400+s*x,y,z))','p=Vector((400+s*(x-8.5*g((t-4.34)/1.02)),y,z))').replace('(.69+f*4.95','(.69+f*4.95')
s=s.replace('for s,side in ((1,',"""if detail:
        tube('R04_Philtrum',[(400,253.4,243.07),(400,257,243),(400,260,243.3),(400,263,244),(400,266,246.68),(400,267,248)],[.11,.63,.8,.83,.87,.72],'shade',8,1)
    for s,side in ((1,""")
p.write_text(s)
p=D/'geometry.py'
s=p.read_text().replace('(.435,.185,.075),.8,.356','(.31,.113,.047),.81,.415').replace('(.40,.155,.055),.75,.358','(.302,.117,.041),.78,.4').replace('(.52,.247,.096),.82,.31','(.391,.159,.063),.82,.39').replace('(.545,.563,.507),.008,.59','(.452,.484,.443),.008,.59').replace('(.49,.525,.468),.005,.60','(.418,.452,.41),.005,.60').replace('(.515,.56,.508),.01,.53','(.461,.496,.461),.01,.53').replace('(.043,.062,.066),.01,.77','(.016,.027,.030),.01,.81')
s=s.replace('use_nodes=True','use_nodes=True')
p.write_text(s)
p=D/'build.py'
s=p.read_text().replace('(-d).to_track_quat(\'-Z\',\'Y\').to_euler()','(math.pi*.5-e,0,a)').replace('-.27','-.45').replace('2,354','2,307').replace('1.72,138','1.72,98').replace('1.13,330','1.13,244').replace('2.45,(1400','2.49,(1400').replace('(-29,12','(-29,15').replace('(-30,12','(-30,15').replace('(-33,10,(0,0,.95),2.39','(-31,15,(0,0,.955),2.5')
s=s.replace('-.1,1.658),.826','-.036,1.676),.94').replace('-.08,1.655),.846','-.038,1.676),.973')
s=s.replace('shot(-30,15,(0,0,.945),2.47','shot(-30,15,(0,0,.955),2.50')
p.write_text(s)

