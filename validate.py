"""SNA 검증: 민감도(코딩 변경), 노드 제거 강건성, 무작위 그래프 대비 검정."""
import random, statistics, networkx as nx
from sihwa_sna import P

def G_of(p):
    g = nx.Graph(); g.add_nodes_from(p["nodes"])
    for a, b, s in p["edges"]: g.add_edge(a, b, s=s)
    return g

def central(g):
    n = g.number_of_nodes(); d = dict(g.degree()); m = max(d.values())
    return sum(m - v for v in d.values()) / ((n - 1) * (n - 2))

def top_btw(g):
    b = nx.betweenness_centrality(g); k = max(b, key=b.get); return k, round(b[k], 2)

def conflict_ratio(g):
    s = [e["s"] for *_, e in g.edges(data=True)]; return round(sum(x == -1 for x in s) / len(s), 2)

random.seed(0)
for name, p in P.items():
    g = G_of(p)
    print(f"\n== {name}: n={g.number_of_nodes()} m={g.number_of_edges()}")
    print(" 집중도", round(central(g), 2), "| 매개 1위", top_btw(g), "| 대립비율", conflict_ratio(g))
    # (1) 노드 하나씩 제거해도 매개 1위가 유지되나
    keep = 0; tot = 0; changed = []
    k0 = top_btw(g)[0]
    for v in list(g.nodes):
        if v == k0: continue
        h = g.copy(); h.remove_node(v)
        if not nx.is_connected(h): h = h.subgraph(max(nx.connected_components(h), key=len)).copy()
        tot += 1
        if top_btw(h)[0] == k0: keep += 1
        else: changed.append(v)
    print(f" 노드 제거 강건성: 매개 1위 유지 {keep}/{tot}", ("(바뀌는 경우: " + ", ".join(changed) + ")") if changed else "")
    # (2) 같은 n, m 무작위 연결 그래프 대비 집중도
    n, m = g.number_of_nodes(), g.number_of_edges(); sims = []
    while len(sims) < 2000:
        r = nx.gnm_random_graph(n, m)
        if nx.is_connected(r): sims.append(central(r))
    c = central(g); pval = sum(x >= c for x in sims) / len(sims)
    print(f" 무작위 대비: 무작위 평균 {statistics.mean(sims):.2f}, 관측 {c:.2f}, p(무작위≥관측)={pval:.3f}")
    # (3) 부호 코딩을 무작위로 1개 바꿀 때 대립비율 범위
    rs = []
    for i, (a, b, s) in enumerate(p["edges"]):
        for t in {-1, 0, 1} - {s}:
            h = G_of({"nodes": p["nodes"], "edges": [e if j != i else (a, b, t) for j, e in enumerate(p["edges"])]})
            rs.append(conflict_ratio(h))
    print(f" 관계 1개 재코딩 시 대립비율 범위: {min(rs)}~{max(rs)}")
