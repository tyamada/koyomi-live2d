from movie import *
import json
def read_heads(file):
    cap=cv.VideoCapture(file)
    ok,frame=cap.read()
    assert ok
    return [frame[112+j//4*565:211+j//4*565,41+j%4*572:171+j%4*572] for j in range(8)]
def measure(views):
    # longest dark run at the iris midline in the lateral eye window, excluding profile
    widths=[]
    for j,l,r in [(2,31,46),(6,71,87)]:
        b=views[j][62,l:r,2]<145
        edges=np.flatnonzero(np.diff(np.r_[0,b.astype(int),0]))
        widths.append(int(max(edges[1::2]-edges[::2])))
    return widths
def compare(rows):
    sheet=Image.new('RGB',(1750,895),'#eff4f5')
    d=ImageDraw.Draw(sheet)
    d.text((30,20),'小坂こよみ    /    耳とうなじの比較',font=font(34,6),fill='#172f42')
    for k,j in enumerate([2,3,4,5,6]):
        x=178+310*k
        d.text((x+108,81),str(45*j)+'°',font=font(26),fill='#196970')
        for i,(tag,row) in enumerate(rows):
            y=126+i*252
            d.text((34,y+94),tag,font=font(26,6),fill='#126469')
            sheet.paste(Image.fromarray(row[j][:,:,::-1]).resize((300,229),Image.Resampling.BICUBIC),(x,y))
    sheet.save('compare.png')
im=cv.imread('exhale.png')
ref=[im[y:y+99,x+115:x+245] for y in [0,543] for x in range(0,1448,362)]
old=read_heads('previous.mp4')
new=read_heads('koyomi-v63-turn.mp4')
compare([('待機原画',ref),('v62',old),('v63',new)])
result={k:measure(v) for k,v in [('exhale',ref),('v62',old),('v63',new)]}
print(result)
open('profile.json','w').write(json.dumps(result,indent=2)+'\n')
# Original pixel rectangles: y0,y1,x0,x1. Include the surrounding boundary.
boxes=[[(56,81,62,78),(80,98,53,73)],[(56,79,34,50),(78,98,53,74)],[(60,84,27,42),(60,84,89,104),(78,98,54,77)],[(56,79,74,94),(75,98,48,70)],[(56,81,41,56),(80,98,45,66)]]
errors=[]
for j,rois in enumerate(boxes,2):
    for i,(y,b,x,r) in enumerate(rois):
        def error(v):
            return float(np.abs(v[j][y:b,x:r].astype(float)-ref[j][y:b,x:r]).mean())
        errors.append(dict(degrees=j*45,part='nape' if i==len(rois)-1 else 'ear',yx=[y,b,x,r],v62=error(old),v63=error(new)))
for group in ['ear','nape']:
    print(group,[(key,np.mean([row[key] for row in errors if row['part']==group])) for key in ('v62','v63')])
print([(r['degrees'],r['part'],round(r['v62'],2),round(r['v63'],2)) for r in errors])
open('regions.json','w').write(json.dumps(errors,indent=2)+'\n')
sheet=Image.new('RGB',(906,396),'#eff4f5')
d=ImageDraw.Draw(sheet)
for i,(tag,src) in enumerate([('待機原画',ref),('v62',old),('v63',new)]):
    x=15+298*i
    d.text((x,12),tag,font=font(24,6),fill='#126469')
    sheet.paste(Image.fromarray(src[4][52:90,20:51,::-1]).resize((279,342),Image.Resampling.BICUBIC),(x,46))
sheet.save('ear.png')
sheet=Image.new('RGB',(1240,590),'#eff4f5')
d=ImageDraw.Draw(sheet)
for col,j in enumerate(range(2,7)):
    x=124+222*col
    d.text((x+66,10),f'{j*45}°',font=font(24,6),fill='#126469')
    mid=sum(necks[j])//2
    for i,(tag,src) in enumerate([('原画',ref),('v62',old),('v63',new)]):
        y=54+i*177
        if col==0:d.text((28,y+65),tag,font=font(25,6),fill='#126469')
        sheet.paste(Image.fromarray(src[j][67:99,mid-21:mid+21,::-1]).resize((210,160),Image.Resampling.BICUBIC),(x,y))
sheet.save('nape.png')
sheet=Image.new('RGB',(990,580),'#eff4f5')
d=ImageDraw.Draw(sheet)
for i,(tag,src) in enumerate([('待機原画',ref),('v62',old),('v63',new)]):
    x=15+324*i
    d.text((x,10),tag,font=font(23,6),fill='#126469')
    for j,t,l,y in [(5,49,65,50),(2,84,44,326)]:
        if j==5:
            crop=src[j][t:t+31,l:l+36]
        elif i==0:
            crop=im[84:112,2*362+115+l:2*362+115+l+36]
        else:
            cap=cv.VideoCapture(['','previous.mp4','koyomi-v63-turn.mp4'][i])
            ok,img=cap.read()
            cap.release()
            assert ok
            x0=14+2*572+190
            crop=img[197+235:197+314,x0+123:x0+224]
        sheet.paste(Image.fromarray(crop[:,:,::-1]).resize((306,264 if j==5 else 238),Image.Resampling.BICUBIC),(x,y))
sheet.save('targets.png')
