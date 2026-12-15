exec(open('tmp/spatial22/base.py').read())
names=['R03_Pinna_L','R03_Pinna_R','R01_Face','R02_Horn_Left']
for x,y,z in [[523,214,456],[522,160,415],[535,158,386],[537,154,374],[538,162,373],[547,150,359],[544,156,360],[546,156,352],[552,158,340],[556,158,332],[523,145,340],[514,146,340]]:
    t=proj(n.array([x,y,z]),p)
    print('xyz',x,y,z, '→',n.round(t,2), 'minus eye',n.round(t-[2511.4,3029.5],2),'minus near',n.round(t-[2474,3042],2))
for k in names:
    d=proj(D[k],p)
    print(k)
    for y in range(3002,3033,2):
        a=d[n.abs(d[:,1]-y)<1]
        if len(a):print(y,n.round(a[:,0].min(),1),n.round(a[:,0].max(),1))
