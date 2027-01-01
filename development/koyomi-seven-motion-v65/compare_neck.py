from wide import *
sheet=Image.new('RGB',(1240,616),'#f3f6f7')
d=ImageDraw.Draw(sheet)
d.text((32,16),'270°   /   あごの影と首の接続部',font=font(30,6),fill='#152f40')
keys=[0,42,84,204,232]
for k,(name,file) in enumerate([('v64','previous.mp4'),('v65','koyomi-v65-turn.mp4')]):
    y=102+k*245
    d.text((20,y+92),name,font=font(25,6),fill='#145960')
    for i,p in enumerate(decoded(file)):
        if i>max(keys):break
        if i not in keys:continue
        x=103+keys.index(i)*226
        d.text((x+32,65),f'F{i}  {angle(i):+.1f}°',font=font(19,6),fill='#145960')
        sheet.paste(Image.fromarray(p[213:329,97:209,::-1]).resize((216,224),Image.Resampling.BICUBIC),(x,y))
        for h in [264,290]:
            yy=y+round((h-213)*224/116)
            for a in (0,203):d.line((x+a,yy,x+a+13,yy),fill='#00877e',width=3)
d.text((103,581),'緑の目印は、隣接する行の明るさを比較した27行の上下端です。',font=font(18,5),fill='#145960')
sheet.save('neck.png')
