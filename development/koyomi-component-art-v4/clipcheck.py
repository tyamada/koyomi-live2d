from evaluate import *
def clip(img,d,z):
 x,y,r,yaw=d['head'];dx,dy=z['shift']
 a=crop(img,x+dx,y+dy,r*1.3,r*1.15)
 h,s,v=cv.split(cv.cvtColor(a,cv.COLOR_BGR2HSV))
 gold=((h>=12)&(h<=32)&(s>=135)&(v>135)).astype('uint8')
 n,l,stat,c=cv.connectedComponentsWithStats(cv.dilate(gold,np.ones((2,2),np.uint8)))
 return [(int(u),int(v),int(w),int(h),int(size)) for u,v,w,h,size in stat[1:] if size>14]
if __name__=='__main__':
 for r in table('views.csv'):
  if r[0]!='clip' or float(r[-1])<=.4:continue
  p,i,k,s=r[:4];d=D[i+'-'+k.zfill(3)];key='clip-'+i;idx=int(k)//45
  f={'v2':V,'A':v3/'raw','B':v3/'extra','C':v3/'fourthpng','D':v3/'finaltry'}[s]/'hair'/(key+'.png')
  img=tile(cv.imread(str(f)),idx);z=score(cv.resize(cv.imread(str(P/'koyomi-base-art-v1/art/000.png')),(362,543)) if i=='00' else tile(cv.imread(str(P/f'koyomi-base-motion-art-v2/art/{i}.png')),idx),img,d,p)
  print(key,k,round(d['head'][3]/45)%8,clip(img,d,z))
