import sys
if len(sys.argv)<2:sys.argv.append("08_精修/05_建模/未羊坐像_A.glb")
exec(open('08_精修/04_复核/投影估算.py').read().split('varied=[]')[0])
