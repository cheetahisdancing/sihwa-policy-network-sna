"""발표 9페이지용 그림: SNA 지표로 본 하향식 → 하이브리드 집행 구조 변화.

값은 sihwa_sna.py가 계산한 out/지표_시기별.csv, out/지표_행위자별.csv에서 읽는다.
"""
import csv
import pathlib

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch

HERE = pathlib.Path(__file__).parent
OUT = HERE / "out"
_NOTO = pathlib.Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
if _NOTO.exists():
    font_manager.fontManager.addfont(str(_NOTO))
_installed = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = next(
    (f for f in ["Noto Sans CJK JP", "AppleGothic", "Malgun Gothic", "NanumGothic"] if f in _installed),
    "sans-serif")

INK, MUTED, BLUE = "#1f1f1f", "#6b6b6b", "#257de0"
TYPE_STYLE = {"중앙부처": ("#257de0", "^"), "공기업": ("#00b894", "s"),
              "시민사회·주민": ("#f2a600", "D")}

periods = list(csv.DictReader(open(OUT / "지표_시기별.csv", encoding="utf-8-sig")))
nodes = list(csv.DictReader(open(OUT / "지표_행위자별.csv", encoding="utf-8-sig")))

# ── 왼쪽: 매개중심성 1위 행위자의 이동 (자리 비율 608.8 x 371.7) ──
tops = []
for p in periods:
    rows = [n for n in nodes if n["시기"] == p["시기"]]
    top = max(rows, key=lambda r: float(r["매개중심성"]))
    tops.append((p["시기"].split(" ")[0], top))

labels_type = {"건설부": "중앙부처", "수자원공사": "공기업", "지속가능발전협의회": "민관 협의체"}
stage = ["하향식", "하향식의 균열", "하이브리드"]

fig, ax = plt.subplots(figsize=(6.088 * 1.6, 3.717 * 1.6), dpi=220)
ax.set_xlim(0, 3); ax.set_ylim(0, 1.8); ax.axis("off")
for i, (per, r) in enumerate(tops):
    x = 0.5 + i
    color, marker = TYPE_STYLE[r["유형"]]
    ax.scatter([x], [1.08], s=2400, c=color, marker=marker, edgecolors="white", linewidths=3, zorder=3)
    name = r["행위자"]
    ax.text(x, 1.62, per, ha="center", va="center", fontsize=15, color=MUTED)
    ax.text(x, 0.66, name, ha="center", va="top", fontsize=15, color=INK, fontweight="bold", linespacing=1.15)
    ax.text(x, 0.44, f"{labels_type[r['행위자']]}\n매개 {float(r['매개중심성']):.2f} · 협력 {r['협력 연결']} · 대립 {r['대립 연결']}",
            ha="center", va="top", fontsize=11.5, color=MUTED, linespacing=1.4)
    ax.text(x, 1.40, stage[i], ha="center", va="center", fontsize=12, color=INK,
            bbox=dict(boxstyle="round,pad=0.3", fc="#f2f2f2", ec="none"))
    if i < 2:
        ax.add_patch(FancyArrowPatch((x + 0.27, 1.08), (x + 0.73, 1.08), arrowstyle="-|>",
                                     mutation_scale=22, color="#9a9a9a", lw=2))
fig.subplots_adjust(0.01, 0.01, 0.99, 0.99)
fig.savefig(OUT / "p9_중심행위자_이동.png", facecolor="white")
plt.close(fig)

# ── 오른쪽: 열림의 지표 3개 (자리 비율 624.4 x 373) ──
def frac(s):
    a, b = s.split("/")
    return int(a) / int(b)

metrics = [
    ("참여: 비국가 행위자 비율", [float(p["비국가 행위자 비율"]) for p in periods], "↑ 참여 확대"),
    ("권한: 연결중심화", [float(p["연결중심화(Freeman)"]) for p in periods], "↓ 한곳 집중 완화"),
    ("관계: 정부–민간 협력 비율", [frac(p["국가-비국가 관계 중 협력"]) for p in periods], "↑ 민관 협력"),
]
raw = [p["국가-비국가 관계 중 협력"] for p in periods]
xs = [p["시기"].split(" ")[0] for p in periods]

fig, axes = plt.subplots(1, 3, figsize=(6.244 * 1.6, 3.73 * 1.6), dpi=220)
for k, (ax, (title, vals, note)) in enumerate(zip(axes, metrics)):
    bars = ax.bar(xs, vals, color=BLUE, width=0.6)
    for j, (b, v) in enumerate(zip(bars, vals)):
        lab = raw[j] if k == 2 else f"{v:.2f}"
        ax.text(b.get_x() + b.get_width() / 2, v + 0.025, lab, ha="center", fontsize=12, color=INK)
    ax.set_ylim(0, 0.85)
    ax.set_title(title, fontsize=13, color=INK, pad=10)
    ax.text(0.5, -0.2, note, transform=ax.transAxes, ha="center", fontsize=12, color=MUTED)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#bdbdbd")
    ax.tick_params(left=False, labelleft=False, labelsize=12, colors=MUTED)
fig.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.2, wspace=0.18)
fig.savefig(OUT / "p9_열림의_지표.png", facecolor="white")
plt.close(fig)
print("ok")
