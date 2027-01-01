from movie import *
from join import join,video
from pathlib import Path
import json
sheet=Image.new('RGB',(1100,650),'#f3f6f7')
d=ImageDraw.Draw(sheet)
d.text((32,16),'225°   /   首と襟の接続部     F225',font=font(29,6),fill='#152f40')
report={}
for k,(name,file) in enumerate([('v60','previous.mp4'),('v61','koyomi-v61-turn.mp4')]):
    data=[]
    for i,pic in enumerate(video(file)):
        if i==225:
            x=30+530*k
            sheet.paste(Image.fromarray(pic[218:331,75:243,::-1]).resize((504,339),Image.Resampling.BICUBIC),(x,63))
            d.rounded_rectangle((x+6,69,x+82,108),radius=5,fill="white")
            d.text((x+14,73),name,font=font(24,6),fill='#135871')
        data.append(float(join(pic).mean()))
    report[name]=dict(normal=data[:345],half=data[374:1064],whole_mean=float(np.mean(data)))
d.text((32,415),'接続部の平均輝度差   /   等速区間の各フレーム',font=font(21,6),fill='#152f40')
for v in [0,.05,.1,.15,.2]:
    y=603-700*v
    d.line((83,y,1050,y),fill='#cedadf')
    d.text((22,y-10),f'{v:.2f}',font=font(15),fill='#425967')
for t in [0,84,164,204,249,344]:
    x=83+t*967/344
    d.text((x-15,610),str(t),font=font(15),fill='#425967')
for k,(name,vals) in enumerate(report.items()):
    col=['#aa503b','#097a74'][k]
    d.text((806+122*k,416),name,font=font(20,6),fill=col)
    d.line([(83+i*967/344,603-700*v) for i,v in enumerate(vals['normal'])],fill=col,width=2)
    print(name, np.mean(vals['normal']),np.mean(vals['half']),vals['whole_mean'],max(vals['normal']))
sheet.save('join.png')
Path('steps.json').write_text(json.dumps(report,indent=2)+'\n')
