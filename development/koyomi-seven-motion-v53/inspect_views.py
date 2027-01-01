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
    d.text((30,20),'小坂こよみ    /    側面の目と後頭部の比較',font=font(34,6),fill='#172f42')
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
new=read_heads('koyomi-v53-turn.mp4')
compare([('待機原画',ref),('v52',old),('v53',new)])
result={k:measure(v) for k,v in [('exhale',ref),('v52',old),('v53',new)]}
print(result)
open('profile.json','w').write(json.dumps(result,indent=2)+'\n')
