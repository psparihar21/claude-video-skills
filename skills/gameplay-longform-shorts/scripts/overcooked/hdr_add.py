exec(open('header.py',encoding='utf-8').read().replace("assert im.getbbox()[3] < 1200","pass").replace("im.save('header_4k.png')",""))
lab2=ImageFont.truetype(F+'ChakraPetch-Bold.ttf',120); sub=ImageFont.truetype(F+'ChakraPetch-SemiBold.ttf',96)
t='WATCH FULL EP ON YOUTUBE'; w=d.textlength(t,font=lab2); x=(W-w)/2-60
d.rectangle([x+16,2716,x+w+136,2896],fill=shade); d.rectangle([x,2700,x+w+120,2880],fill=coral); d.text((x+60,2722),t,font=lab2,fill=ink)
t2='PUSHPSTATION CHANNEL'; w2=d.textlength(t2,font=sub); d.text(((W-w2)/2,2930),t2,font=sub,fill=ink)
im.save('header_4k.png')
