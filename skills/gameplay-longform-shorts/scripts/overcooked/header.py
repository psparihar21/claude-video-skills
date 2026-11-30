# 2160x3840 transparent header for the Short: game name extruded + EP chip, brand v4 colours
from PIL import Image, ImageDraw, ImageFont
F=__import__('os').path.expanduser('~/.claude/skills/video-edit/brand/hf/fonts/')
W,H=2160,3840; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
ink,coral,shade,volt,cob=(250,250,245),(242,89,61),(11,11,42),(198,242,58),(31,46,160)
big=ImageFont.truetype(F+'Unbounded-var.ttf',190); big.set_variation_by_axes([900])
lab=ImageFont.truetype(F+'ChakraPetch-Bold.ttf',110)
def ext(txt,y):
    w=d.textlength(txt,font=big); x=(W-w)/2
    for k in range(22,0,-1): d.text((x+k,y+k),txt,font=big,fill=shade if k>16 else coral)
    d.text((x,y),txt,font=big,fill=ink)
ext('OVERCOOKED',430); ext('2',680)
chip='PLAYING WITH FRIENDS · EP 2'; w=d.textlength(chip,font=lab); x=(W-w)/2-50
d.rectangle([x,1010,x+w+100,1170],fill=volt); d.text((x+50,1025),chip,font=lab,fill=shade)
assert im.getbbox()[3] < 1200  # header must stay above the gameplay band (starts ~1308)
im.save('header_4k.png')
