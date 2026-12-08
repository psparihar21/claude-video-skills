"""Picture card for the secret myth (user: "add a pic of the Fast and Furious car from the internet"): 4K alpha ProRes overlay.
Photo: Wikimedia Commons "Toyota Supra (A80) ver.the Fast and the Furious.jpg", Tokumeigakarinoaoshima, CC BY-SA 4.0 (credit on card + description)."""
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 3840, 2160
ph = Image.open('ext_img/supra.jpg').convert('RGB').crop((0, 260, 1920, 1440))      # car only, no crowd
pw = 1640; ph = ph.resize((pw, round(ph.height * pw / ph.width)), Image.LANCZOS)
x0, y0 = W - pw - 170, 330
c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 - 10, y0 - 10, x0 + pw + 40, y0 + ph.height + 300), 40, fill=(0, 0, 0, 170))
c = Image.alpha_composite(c, sh.filter(ImageFilter.GaussianBlur(30))); d = ImageDraw.Draw(c)
d.rounded_rectangle((x0 - 24, y0 - 24, x0 + pw + 24, y0 + ph.height + 250), 34, fill=(255, 255, 255, 255))
m = Image.new('L', ph.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw, ph.height), 22, fill=255); c.paste(ph, (x0, y0), m)
F = lambda s: ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', s)
d.text((x0 + 10, y0 + ph.height + 34), "PAUL WALKER'S CAR", font=F(104), fill=(230, 40, 60, 255))
d.text((x0 + 12, y0 + ph.height + 150), 'Toyota Supra  |  The Fast and the Furious', font=F(54), fill=(25, 25, 25, 255))
d.text((x0 + pw - 10, y0 + ph.height + 212), 'Photo: Tokumeigakarinoaoshima / Wikimedia Commons, CC BY-SA 4.0', font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 30), fill=(110, 110, 110, 255), anchor='ra')
c.save('gfx/supra_card.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', 'gfx/supra_card.png', '-t', '6.5', '-r', '30', '-vf',
                "format=yuva444p,fade=t=in:st=0:d=0.3:alpha=1,fade=t=out:st=6.1:d=0.4:alpha=1",
                '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', 'gfx/supra_card.mov'], check=True)
print('ok')
