# Subtítulos .srt: frases del guion visual (texto del guion final) con los tiempos reales de la voz.
import re
from alinear import alinear, norm
E, W = alinear()
def fmt(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
cues = []
for k, e in enumerate(E):
    if not e.get("toks"): continue
    txt = re.sub(r"\*", "", e["narr"]).strip()
    # trozos de máx. ~80 caracteres, cortando en comas o puntos
    partes, cur = [], ""
    for frag in re.split(r"(?<=[,.:;?!…»])\s+", txt):
        if cur and len(cur) + len(frag) > 80: partes.append(cur); cur = frag
        else: cur = (cur + " " + frag).strip()
    if cur: partes.append(cur)
    # tiempos: reparte por palabras usando la voz entre esta escena y la siguiente con voz
    t0 = e["t"]; nxt = next((E[q]["t"] for q in range(k + 1, len(E)) if E[q].get("toks")), None)
    ws = [w for w in W if t0 - 0.05 <= w["s"] < (nxt if nxt else 1e9)]
    t1 = ws[-1]["e"] if ws else t0 + 2
    total = sum(len(p.split()) for p in partes); acc = 0
    for p in partes:
        n = len(p.split()); a = t0 + (t1 - t0) * acc / total; acc += n; b = t0 + (t1 - t0) * acc / total
        cues.append((a, b, p))
out = []
for i, (a, b, p) in enumerate(cues):
    if i + 1 < len(cues): b = min(b + 0.3, cues[i + 1][0] - 0.02)
    out.append(f"{i + 1}\n{fmt(a)} --> {fmt(b)}\n{p}\n")
open("/home/user/Videos-YT-/entregas/editor/2026-11-29-jesus-subtitulos.srt", "w").write("\n".join(out))
print(len(cues), "subtítulos")
