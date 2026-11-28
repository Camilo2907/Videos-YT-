"""Pega la página de "Grand Theft Auto VI" dentro de cada cuadro de la grabación (sobre la hoja de
"99 noches en el bosque"), siguiendo el borde de la hoja cuadro a cuadro. Uso:
python3 -I pegar_pagina.py ENTRADA.mp4 SALIDA.mp4 ICONO.jpg GAMEPLAY.mp4 SEG_GAMEPLAY"""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
ENT, SAL, ICONO, GP, GP0 = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])
W, H, REPOSO = 1080, 1920, 606
raw = subprocess.run(["ffmpeg","-v","error","-i",ENT,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); N = len(F)
gp = subprocess.run(["ffmpeg","-v","error","-ss",str(GP0),"-i",GP,"-t","4","-vf","scale=980:548:force_original_aspect_ratio=increase,crop=980:548",
                     "-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
GPF = np.frombuffer(gp, np.uint8).reshape(-1, 548, 980, 3)
def tope(f):
    col = f[:, 20].mean(axis=1)
    for y in range(300, H - 30):
        if all(col[y + k] > 238 for k in range(0, 24, 3)): return y
    return None
def redondo(img, r):
    m = Image.new("L", (img.width * 4, img.height * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width * 4 - 1, img.height * 4 - 1), radius=r * 4, fill=255)
    return m.resize(img.size, Image.LANCZOS)
ic = Image.open(ICONO).convert("RGB").resize((142, 142), Image.LANCZOS); icm = redondo(ic, 13)
fb = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 50)
fr_ = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 38)
cab = Image.new("RGB", (860, 140), (246, 245, 247)); d = ImageDraw.Draw(cab)
d.text((9, 8), "Grand Theft Auto VI", font=fb, fill=(24, 24, 28)); d.text((9, 82), "xNeonVice", font=fr_, fill=(60, 60, 67))
vm = redondo(Image.new("RGB", (980, 548)), 18)
out = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-",
    "-c:v","libx264","-crf","17","-preset","medium","-g","15","-pix_fmt","yuv420p","-movflags","+faststart",SAL], stdin=subprocess.PIPE)
k = 0
for i in range(N):
    img = Image.fromarray(F[i]); t = tope(F[i]) if i >= 70 else None   # la hoja empieza a subir en el cuadro 70 (2,333 s)
    if t is not None and t < 1500:
        dy = t - REPOSO
        lay = Image.new("RGB", (W, H)); msk = Image.new("L", (W, H), 0)
        lay.paste(cab, (212, 648 + dy)); msk.paste(255, (212, 648 + dy, 212 + 860, 648 + dy + 140))
        lay.paste(ic, (50, 671 + dy)); msk.paste(icm, (50, 671 + dy))
        g = Image.fromarray(GPF[min(k, len(GPF) - 1)]); k += 1
        lay.paste(g, (50, 884 + dy)); msk.paste(vm, (50, 884 + dy))
        hm = np.array(msk); hm[:t, :] = 0; msk = Image.fromarray(hm)   # nada por encima del borde de la hoja
        img = Image.composite(lay, img, msk)
        print(f"{i/30:.3f} tope={t}")
    out.stdin.write(img.tobytes())
out.stdin.close(); out.wait(); print("listo", SAL)
