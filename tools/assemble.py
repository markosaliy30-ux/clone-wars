import os,glob,shutil,cv2
T=open('roster/template.html').read();L=[]
im=cv2.imread('/tmp/claude-0/-home-user/294a9474-405b-57ed-97d2-69c1e2c02769/images/1.jpg');xs=[212,604,990,1377,1769]
C={'Hoodie by Elvaerwyn, CC BY','Trainers by culturalibre (original by yanix), CC BY','Face base: USC ICT FaceKit, MIT','Body and rig: MakeHuman, CC0','Jeans by punkduck, CC BY 4.0'}
for i in range(10):
    n=f'c{i+1:02d}'
    if n!='c09':
        g=glob.glob(f'chars/{n}/out/*.glb')
        if len(g)<4 or not os.path.exists(f'chars/{n}/credits.txt'):continue
        os.makedirs(f'roster/models/{n}',exist_ok=True);[shutil.copy(x,f'roster/models/{n}/') for x in g]
    x,y=xs[i%5],207 if i<5 else 588
    cv2.imwrite(f'roster/thumbs/{n}.jpg',cv2.resize(im[y-125:y+125,x-125:x+125],(160,160),interpolation=cv2.INTER_AREA));L.append(n)
T=T.replace('/*CAST*/[]/*END*/',str(L)).replace('<!--CREDITS-->','. '.join(sorted(C))+'.');open('roster/index.html','w').write(T);print(L)
