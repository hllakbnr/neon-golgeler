# manastir_bolge.py çıktısını Godot verisine çevirir: godot/data/bolge/{h.bin, c.bin, bolge.json, harita.png}
# Godot ekseni: x doğu, y yukarı, z güney (= -Blender y). Satır j: z = -R + j*STEP.
import numpy as np, json, os, sys, math
SRC = sys.argv[1]; DST = sys.argv[2]
os.makedirs(DST, exist_ok=True)
H = np.load(os.path.join(SRC, "h.npy")); G = np.load(os.path.join(SRC, "g.npy")); M = json.load(open(os.path.join(SRC, "bolge.json")))
R, STEP, N = M["R"], M["step"], M["N"]
Hg = H[::-1].astype(np.float32); Gg = G[::-1]
Hg.tofile(os.path.join(DST, "h.bin"))
PAL = np.array([(104, 176, 62), (78, 148, 54), (184, 146, 96), (134, 120, 104), (226, 204, 146), (120, 106, 80), (120, 150, 64), (170, 160, 144), (238, 242, 248)], np.float32)
ax = np.linspace(-R, R, N); X, Z = np.meshgrid(ax, ax)
var = (np.sin(X / 37.0) * np.sin(Z / 41.0) + np.sin((X - Z) / 23.0) * 0.5) * 0.06
band = (np.floor(Hg / 4.3) % 2) * 0.07 - 0.035
col = PAL[Gg] * (1 + var[..., None] + np.where((Gg == 3)[..., None], band[..., None], 0))
rgba = np.concatenate([np.clip(col, 0, 255), (Gg[..., None].astype(np.float32) * 16)], -1).astype(np.uint8)   # alfa: zemin türü
rgba.tofile(os.path.join(DST, "c.bin"))
def g3(p): return [round(p[0], 2), round(p[2], 2), round(-p[1], 2)]
out = {"R": R, "step": STEP, "N": N,
       "dag": {"pos": g3([M["dag"][0], M["dag"][1], M["dag"][2]]), "plat": M["dag"][3]},
       "merdiven": [g3(p) for p in M["merdiven"]],
       "nehir": [g3(p) for p in M["nehir"]], "dere": [g3(p) for p in M["dere"]],
       "gol": {"pos": [M["gol"][0], M["gol"][3], -M["gol"][1]], "r": M["gol"][2]},
       "koy": [M["koy"][0], -M["koy"][1]],
       "yapilar": [[n, x, z, -y, yaw] for n, x, y, z, yaw in M["yapilar"]],
       "agac": [[x, z, -y, t, s, r] for x, y, z, t, s, r in M["agac"]],
       "kaya": [[x, z, -y, s, r] for x, y, z, s, r in M["kaya"]],
       "bulut": [[x, z, -y, s, r] for x, y, z, s, r in M["bulut"]],
       "kopru_kaya": [g3(p) for p in M["kopru_kaya"]],
       "kule1": g3(M["kule1"][:3]) + [M["kule1"][3]]}
# pirinç tarlası su hücreleri: (i, j, h) Godot ızgarasında; komşularıyla aynı düzlemde olanlar
m = (Gg == 6)
e = m.copy(); e[1:] &= m[:-1]; e[:-1] &= m[1:]; e[:, 1:] &= m[:, :-1]; e[:, :-1] &= m[:, 1:]
jj, ii = np.nonzero(e[:-1, :-1] & e[1:, 1:] & e[:-1, 1:] & e[1:, :-1])
cells = []
for j, i in zip(jj, ii):
    q = Hg[j:j + 2, i:i + 2]
    if q.max() - q.min() < 0.15: cells.append([int(i), int(j), round(float(q.mean()), 2)])
out["tarla"] = cells
# bölge adları (harita/HUD): [ad, x, z, yarıçap]
k1 = M["kule1"]; tm = M["tarla_merkez"]
out["yerler"] = [["Spinjitzu Manastırı", M["dag"][0], -M["dag"][1], 80], ["Taş Köprü", (k1[0] + M["dag"][0]) / 2, -(k1[1] + M["dag"][1]) / 2, 50],
                 ["Manastır Merdiveni", k1[0], -k1[1], 90], ["İmkânsız Yükseklikteki Dağlar", 0, -450, 330],
                 ["Dağ Köyü", M["koy"][0], -M["koy"][1], 140], ["Pirinç Tarlaları", tm[0], -tm[1], 150], ["Bambu Korusu", -215, 150, 110],
                 ["Ayna Gölü", M["gol"][0], -M["gol"][1], 130], ["Şelale Deresi", -250, -160, 90]]
json.dump(out, open(os.path.join(DST, "bolge.json"), "w"))
# harita görseli (512 px)
from PIL import Image
lx, lz = np.gradient(Hg, STEP); sh = np.clip(0.85 + (-lx * 0.5 - lz * 0.5) * 0.5, 0.45, 1.25)
img = np.clip(PAL[Gg] * sh[..., None], 0, 255).astype(np.uint8)
Image.fromarray(img).resize((512, 512), Image.LANCZOS).save(os.path.join(DST, "harita.png"))
print("tamam", len(out["agac"]), len(out["kaya"]), len(cells))
