"""시화호 정책네트워크 사회연결망분석(SNA)

관계 코딩은 김영종(2006) 틀에 따라 회의록·기사·K-water 자료에서 질적으로 판단한 것이다.
협력(+1), 대립(-1), 중립·배제(0)의 무방향 연결망을 시기별로 만들고 지표를 계산한다.
"""
import csv
import pathlib

import matplotlib.pyplot as plt
import networkx as nx
from matplotlib import font_manager
from matplotlib.lines import Line2D

OUT = pathlib.Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

# 한글 폰트: 리눅스(Noto CJK), macOS(AppleGothic), 윈도우(Malgun Gothic) 순으로 찾는다
_NOTO = pathlib.Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
if _NOTO.exists():
    font_manager.fontManager.addfont(str(_NOTO))
_installed = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = next(
    (f for f in ["Noto Sans CJK JP", "AppleGothic", "Malgun Gothic", "NanumGothic"] if f in _installed),
    "sans-serif")
plt.rcParams["axes.unicode_minus"] = False

# ── 행위자 유형 (색 + 모양 이중 부호화) ─────────────────────────
TYPES = {
    "중앙부처":   {"color": "#257de0", "marker": "^"},
    "지자체·의회": {"color": "#f47230", "marker": "o"},
    "공기업":     {"color": "#00b894", "marker": "s"},
    "시민사회·주민": {"color": "#f2a600", "marker": "D"},
    "견제기관·전문가": {"color": "#8a8a8a", "marker": "h"},
}
STATE = {"중앙부처", "공기업"}  # 국가 측 행위자

# ── 시기별 행위자와 관계 ──────────────────────────────────────
P = {
    "1기 (1985~1994)": {
        "nodes": {
            "경제기획원": "중앙부처", "건설부": "중앙부처", "농수산부": "중앙부처",
            "환경청": "중앙부처", "산업기지개발공사": "공기업", "농업진흥공사": "공기업",
            "경기도의회": "지자체·의회", "전문가": "견제기관·전문가", "어민": "시민사회·주민",
        },
        "edges": [
            ("경제기획원", "건설부", 1), ("경제기획원", "농수산부", 1), ("건설부", "농수산부", 1),
            ("건설부", "산업기지개발공사", 1), ("농수산부", "농업진흥공사", 1),
            ("환경청", "건설부", 0), ("경기도의회", "건설부", 0),
            ("전문가", "산업기지개발공사", 0), ("어민", "농수산부", 0),
        ],
    },
    "2기 (1995~2000)": {
        "nodes": {
            "건설교통부": "중앙부처", "환경부": "중앙부처", "국회": "견제기관·전문가",
            "감사원": "견제기관·전문가", "경기도": "지자체·의회", "수자원공사": "공기업",
            "농어촌진흥공사": "공기업", "학계": "견제기관·전문가",
            "범시민대책회의": "시민사회·주민", "환경운동연합": "시민사회·주민", "대부도 어민": "시민사회·주민",
        },
        "edges": [
            ("국회", "건설교통부", -1), ("국회", "환경부", -1), ("감사원", "환경부", -1),
            ("감사원", "수자원공사", -1), ("건설교통부", "수자원공사", 1), ("경기도", "수자원공사", 1),
            ("수자원공사", "농어촌진흥공사", 1), ("학계", "농어촌진흥공사", 0),
            ("수자원공사", "환경운동연합", -1), ("농어촌진흥공사", "대부도 어민", -1),
            ("환경운동연합", "대부도 어민", 1), ("범시민대책회의", "환경운동연합", 1),
            ("학계", "대부도 어민", 0),
        ],
    },
    "3기 (2001~2011)": {
        "nodes": {
            "해양수산부": "중앙부처", "건설교통부": "중앙부처", "안산시": "지자체·의회",
            "경기·시흥·화성": "지자체·의회", "지속가능발전협의회": "시민사회·주민",
            "시민연대회의": "시민사회·주민", "수자원공사": "공기업",
            "MTV 반대 대책위": "시민사회·주민", "어민": "시민사회·주민",
        },
        "edges": [
            ("해양수산부", "수자원공사", 1), ("건설교통부", "지속가능발전협의회", 1),
            ("건설교통부", "안산시", -1), ("경기·시흥·화성", "지속가능발전협의회", 1),
            ("시민연대회의", "지속가능발전협의회", 1), ("지속가능발전협의회", "수자원공사", 1),
            ("MTV 반대 대책위", "수자원공사", -1), ("시민연대회의", "MTV 반대 대책위", 0),
            ("어민", "수자원공사", -1),
        ],
    },
}
# 협의회는 민관 협의체라 유형 분류가 애매하다: 시민사회 쪽으로 두되 결과표에 명시한다.


def build(spec):
    g = nx.Graph()
    for n, t in spec["nodes"].items():
        g.add_node(n, type=t)
    for a, b, s in spec["edges"]:
        g.add_edge(a, b, sign=s)
    return g


def freeman_degree_centralization(g):
    n = g.number_of_nodes()
    deg = dict(g.degree())
    mx = max(deg.values())
    return sum(mx - d for d in deg.values()) / ((n - 1) * (n - 2))


rows, node_rows, graphs = [], [], {}
for period, spec in P.items():
    g = build(spec)
    graphs[period] = g
    signs = [d["sign"] for *_, d in g.edges(data=True)]
    coop = [(a, b) for a, b, d in g.edges(data=True) if d["sign"] == 1]
    conf = [(a, b) for a, b, d in g.edges(data=True) if d["sign"] == -1]
    btw = nx.betweenness_centrality(g, normalized=True)
    deg = nx.degree_centrality(g)
    top = max(btw, key=btw.get)
    # 국가 측 행위자 사이 vs 국가-비국가 사이 관계
    cross = sum(1 for a, b in g.edges() if (g.nodes[a]["type"] in STATE) != (g.nodes[b]["type"] in STATE))
    cross_coop = sum(1 for a, b in coop if (g.nodes[a]["type"] in STATE) != (g.nodes[b]["type"] in STATE))
    non_state = sum(1 for n in g if g.nodes[n]["type"] not in STATE)
    coop_g = g.edge_subgraph(coop).copy()
    rows.append({
        "시기": period,
        "행위자 수": g.number_of_nodes(),
        "비국가 행위자 비율": round(non_state / g.number_of_nodes(), 2),
        "관계 수": g.number_of_edges(),
        "밀도": round(nx.density(g), 3),
        "협력 비율": round(len(coop) / len(signs), 2),
        "대립 비율": round(len(conf) / len(signs), 2),
        "중립·배제 비율": round(signs.count(0) / len(signs), 2),
        "국가-비국가 관계 중 협력": f"{cross_coop}/{cross}",
        "연결중심화(Freeman)": round(freeman_degree_centralization(g), 3),
        "매개 중심 1위": f"{top} ({btw[top]:.2f})",
        "협력망 최대 덩어리 크기": max((len(c) for c in nx.connected_components(coop_g)), default=0),
    })
    for n in g:
        node_rows.append({
            "시기": period, "행위자": n, "유형": g.nodes[n]["type"],
            "연결 수": g.degree(n), "연결중심성": round(deg[n], 3),
            "매개중심성": round(btw[n], 3),
            "협력 연결": sum(1 for _, _, d in g.edges(n, data=True) if d["sign"] == 1),
            "대립 연결": sum(1 for _, _, d in g.edges(n, data=True) if d["sign"] == -1),
        })

with open(OUT / "지표_시기별.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
with open(OUT / "지표_행위자별.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=node_rows[0].keys()); w.writeheader(); w.writerows(node_rows)
with open(OUT / "엣지리스트.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["시기", "행위자A", "행위자B", "관계"])
    lab = {1: "협력", -1: "대립", 0: "중립·배제"}
    for period, spec in P.items():
        for a, b, s in spec["edges"]:
            w.writerow([period, a, b, lab[s]])

# ── 그림 1: 시기별 연결망 ─────────────────────────────────────
INK, MUTED = "#1f1f1f", "#6b6b6b"
EDGE = {1: dict(color="#3a3a3a", style="solid", width=2.0),
        -1: dict(color="#ec4647", style="solid", width=2.6),
        0: dict(color="#a8a8a8", style=(0, (2, 3)), width=1.6)}

fig, axes = plt.subplots(1, 3, figsize=(21, 7.6), dpi=200)
for ax, (period, g) in zip(axes, graphs.items()):
    pos = nx.kamada_kawai_layout(g)
    btw = nx.betweenness_centrality(g, normalized=True)
    for s, st in EDGE.items():
        es = [(a, b) for a, b, d in g.edges(data=True) if d["sign"] == s]
        nx.draw_networkx_edges(g, pos, edgelist=es, ax=ax, edge_color=st["color"],
                               style=st["style"], width=st["width"])
    for t, st in TYPES.items():
        ns = [n for n in g if g.nodes[n]["type"] == t]
        if not ns:
            continue
        nx.draw_networkx_nodes(g, pos, nodelist=ns, ax=ax, node_color=st["color"],
                               node_shape=st["marker"], edgecolors="white", linewidths=2,
                               node_size=[500 + 2600 * btw[n] for n in ns])
    for n, (x, y) in pos.items():
        r = (500 + 2600 * btw[n]) ** 0.5 / 2  # 노드 반지름(pt)만큼 내려서 라벨이 노드에 안 가리게
        ax.annotate(n, (x, y), xytext=(0, -(r + 6)), textcoords="offset points", ha="center",
                    va="top", fontsize=11, color=INK,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
    d = nx.density(g)
    conf = sum(1 for *_, e in g.edges(data=True) if e["sign"] == -1) / g.number_of_edges()
    ax.set_title(f"{period}\n밀도 {d:.2f} · 대립 비율 {conf:.0%}", fontsize=15, color=INK, pad=12)
    ax.margins(0.18)
    ax.axis("off")

type_handles = [Line2D([], [], marker=s["marker"], color="w", markerfacecolor=s["color"],
                       markersize=12, label=t) for t, s in TYPES.items()]
edge_handles = [Line2D([], [], color=EDGE[1]["color"], lw=2, label="협력"),
                Line2D([], [], color=EDGE[-1]["color"], lw=2.6, label="대립"),
                Line2D([], [], color=EDGE[0]["color"], lw=1.6, ls=(0, (2, 3)), label="중립·배제")]
fig.legend(handles=type_handles + edge_handles, loc="lower center", ncol=8, frameon=False,
           fontsize=12, labelcolor=INK)
fig.suptitle("시화호 정책네트워크의 시기별 변화 (노드 크기 = 매개중심성)", fontsize=18, color=INK, y=0.99)
fig.text(0.5, 0.075, "관계 코딩: 국회 회의록·언론·K-water 자료를 근거로 김영종(2006) 틀에 따라 연구자가 판단. "
         "배치: Kamada-Kawai 알고리즘.", ha="center", fontsize=10.5, color=MUTED)
fig.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.14, wspace=0.05)
fig.savefig(OUT / "그림A_시기별_정책네트워크_SNA.png", facecolor="white")
plt.close(fig)

# ── 그림 2: 지표 비교 (작은 다중 그림, 지표마다 자기 축) ──────────
labels = [r["시기"].split(" ")[0] for r in rows]
metrics = [("비국가 행위자 비율", "비국가 행위자 비율"), ("대립 비율", "대립 비율"),
           ("협력 비율", "협력 비율"), ("연결중심화(Freeman)", "연결중심화")]
fig, axes = plt.subplots(1, 4, figsize=(16, 4.4), dpi=200)
for ax, (key, title) in zip(axes, metrics):
    vals = [r[key] for r in rows]
    bars = ax.bar(labels, vals, color="#257de0", width=0.55)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.2f}", ha="center", fontsize=11, color=INK)
    ax.set_title(title, fontsize=13, color=INK)
    ax.set_ylim(0, 1.0)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(left=False, labelleft=False, labelsize=11, colors=MUTED)
fig.suptitle("시기별 연결망 지표", fontsize=15, color=INK)
fig.tight_layout()
fig.savefig(OUT / "그림B_시기별_지표비교.png", facecolor="white")
plt.close(fig)

for r in rows:
    print(r)
