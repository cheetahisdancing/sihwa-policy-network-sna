"""9페이지 v2: 글씨를 키우고 지표는 큰 숫자로. 값은 out/*.csv에서 읽는다."""
import csv, pathlib
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch
OUT = pathlib.Path(__file__).parent / "out"
_N = pathlib.Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
if _N.exists(): font_manager.fontManager.addfont(str(_N))
_i = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = next((f for f in ["Noto Sans CJK JP","AppleGothic","Malgun Gothic","NanumGothic"] if f in _i), "sans-serif")
INK, MUTED = "#1f1f1f", "#6b6b6b"
STY = {"중앙부처": ("#257de0","^"), "공기업": ("#00b894","s"), "시민사회·주민": ("#f2a600","D")}
P = list(csv.DictReader(open(OUT/"지표_시기별.csv", encoding="utf-8-sig")))
N = list(csv.DictReader(open(OUT/"지표_행위자별.csv", encoding="utf-8-sig")))
typ = {"건설부":"중앙부처","수자원공사":"공기업","지속가능발전협의회":"민관 협의체"}
short = {"지속가능발전협의회":"협의회"}

fig, ax = plt.subplots(figsize=(9.74, 5.95), dpi=220)
ax.set_xlim(0,3); ax.set_ylim(0,1.8); ax.axis("off")
for i,p in enumerate(P):
    rows=[n for n in N if n["시기"]==p["시기"]]; r=max(rows,key=lambda r: float(r["매개중심성"]))
    x=0.5+i; c,m=STY[r["유형"]]
    ax.text(x,1.62,p["시기"].split(" ")[0],ha="center",fontsize=24,color=MUTED)
    ax.scatter([x],[1.12],s=3400,c=c,marker=m,edgecolors="white",linewidths=3,zorder=3)
    ax.text(x,0.72,short.get(r["행위자"],r["행위자"]),ha="center",va="top",fontsize=28,fontweight="bold",color=INK)
    ax.text(x,0.38,f"{typ[r['행위자']]}\n매개 {float(r['매개중심성']):.2f}",ha="center",va="top",fontsize=19,color=MUTED,linespacing=1.3)
    if i<2: ax.add_patch(FancyArrowPatch((x+0.26,1.12),(x+0.74,1.12),arrowstyle="-|>",mutation_scale=26,color="#9a9a9a",lw=2.5))
fig.subplots_adjust(0.01,0.01,0.99,0.99); fig.savefig(OUT/"p9v2_중심이동.png",facecolor="white"); plt.close(fig)

rows=[("비국가 행위자 비율",[f'{float(p["비국가 행위자 비율"]):.2f}' for p in P]),
      ("연결 집중도",[f'{float(p["연결중심화(Freeman)"]):.2f}' for p in P]),
      ("정부–민간 협력",[p["국가-비국가 관계 중 협력"] for p in P])]
fig, ax = plt.subplots(figsize=(9.99, 5.97), dpi=220); ax.axis("off"); ax.set_xlim(0,10); ax.set_ylim(0,6)
for j,h in enumerate(["1기","2기","3기"]): ax.text(4.6+j*1.9,5.45,h,ha="center",fontsize=22,color=MUTED)
for k,(lab,vals) in enumerate(rows):
    y=4.3-k*1.45
    ax.text(0.1,y,lab,va="center",fontsize=23,color=INK)
    for j,v in enumerate(vals):
        ax.text(4.6+j*1.9,y,v,ha="center",va="center",fontsize=30,fontweight="bold" if j==2 else "normal",color=INK if j==2 else MUTED)
        if j<2: ax.text(5.55+j*1.9,y,"→",ha="center",va="center",fontsize=20,color="#b0b0b0")
    ax.plot([0.1,9.9],[y-0.72,y-0.72],color="#e3e3e3",lw=1.2)
ax.text(0.1,0.15,"* 협의회를 정부 측으로 분류하면 3기 비국가 비율 0.56",fontsize=16,color=MUTED)
fig.subplots_adjust(0.01,0.01,0.99,0.99); fig.savefig(OUT/"p9v2_지표.png",facecolor="white"); plt.close(fig)
print("ok")
