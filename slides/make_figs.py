import subprocess, pathlib

LN = '#222'; INK = '#111'; Q = '#555'
C_CO = '#1f6fb4'; C_CF = '#d62728'; C_NE = '#f28e2b'
FONT = "Noto Sans CJK KR, Noto Sans CJK SC, sans-serif"
out = pathlib.Path('/home/claude/minutes/figs'); out.mkdir(exist_ok=True)

def head(h, title, mid):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {h}" width="1520" height="{h*2}" font-family="{FONT}" font-size="17">
<rect width="760" height="{h}" fill="#fff"/>
<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{C_CF}"/></marker></defs>
<text x="24" y="30" font-size="19" font-weight="700" fill="{INK}">{title}</text>
<line x1="590" y1="26" x2="660" y2="26" stroke="{C_CO}" stroke-width="1.8"/><text x="670" y="30" font-size="14" fill="{Q}">협력</text>
<line x1="590" y1="44" x2="660" y2="44" stroke="{C_CF}" stroke-width="1.8" marker-start="url(#{mid})" marker-end="url(#{mid})"/><text x="670" y="48" font-size="14" fill="{Q}">대립</text>
<line x1="590" y1="62" x2="660" y2="62" stroke="{C_NE}" stroke-width="1.8" stroke-dasharray="4 3"/><text x="670" y="66" font-size="14" fill="{Q}">중립</text>
'''

def tri(cx, y, label):
    return (f'<polygon points="{cx},{y} {cx-55},{y+70} {cx+55},{y+70}" fill="none" stroke="{LN}" stroke-width="1.25"/>'
            f'<text x="{cx}" y="{y+62}" text-anchor="middle" font-size="14.5" fill="{INK}">{label}</text>')

def rb(cx, cy, w, label, size=17):
    return (f'<rect x="{cx-w/2}" y="{cy-20}" width="{w}" height="40" fill="none" stroke="{LN}" stroke-width="1.25"/>'
            f'<text x="{cx}" y="{cy+5}" text-anchor="middle" font-size="{size}" fill="{INK}">{label}</text>')

def el(cx, cy, label, ry=26, size=17):
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="66" ry="{ry}" fill="none" stroke="{LN}" stroke-width="1.25"/>'
            f'<text x="{cx}" y="{cy+4}" text-anchor="middle" font-size="{size}" fill="{INK}">{label}</text>')

def path(d, mid=None, dash=False):
    a = f' marker-start="url(#{mid})" marker-end="url(#{mid})"' if mid else ''
    s = ' stroke-dasharray="4 3"' if dash else ''
    c = C_CF if mid else (C_NE if dash else C_CO)
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="1.8"{a}{s}/>'

def note(y, t):
    return f'<text x="24" y="{y}" font-size="14" fill="{Q}">{t}</text>'

figs = {}

m = 'a1'
figs['그림1_제1기_정책네트워크'] = head(404, '그림 1. 제1기 정책네트워크 (1985~1994)', m) + ''.join([
    path('M380 130V150H230V163'), path('M380 150H530V163'), path('M270 215H490'),
    path('M230 235V300'), path('M530 235V300'),
    path('M156 215H190', dash=True), path('M140 320H150', dash=True), path('M680 300V215H571', dash=True),
    path('M612 128H436', dash=True),
    f'<text x="524" y="120" text-anchor="middle" font-size="13" fill="{Q}">\'기초시설 먼저\' 요구 무시</text>',
    tri(640, 95, '환경청'),
    tri(380, 60, '경제기획원'), tri(230, 165, '건설부'), tri(530, 165, '농수산부'),
    rb(270, 320, 240, '산업기지개발공사(현 수공)'), rb(530, 320, 150, '농업진흥공사'),
    el(90, 215, '경기도의회'), rb(80, 320, 120, '전문가'), rb(680, 320, 120, '어민'),
    note(384, '△ 중앙부처   ○ 지방의회·지자체   □ 공기업·민간'),
]) + '</svg>'

m = 'a2'
figs['그림2_제2기_정책네트워크'] = head(464, '그림 2. 제2기 정책네트워크 (1995~2000)', m) + ''.join([
    path('M152 120H271', m), path('M90 100V60H460V83', m), path('M608 120H489', m),
    path('M670 140V190H340V228', m), path('M300 155V230'), path('M156 250H230'), path('M370 250H390'),
    path('M610 250H530', dash=True), path('M300 272V358', m), path('M460 272V358', m),
    path('M370 380H390'), path('M190 380H230'), path('M670 270V380H532', dash=True),
    tri(300, 85, '건설교통부'), tri(460, 85, '환경부'),
    rb(90, 120, 120, '국회'), rb(670, 120, 120, '감사원'), el(90, 250, '경기도'),
    rb(300, 250, 140, '한국수자원공사'), rb(460, 250, 140, '농어촌진흥공사'), rb(670, 250, 120, '학계·전문가'),
    rb(105, 380, 170, '범시민대책회의'), rb(300, 380, 140, '환경운동연합'), rb(460, 380, 140, '대부도 어민'),
    f'<circle cx="211" cy="120" r="13" fill="#fff" stroke="{LN}" stroke-width="1.25"/><text x="211" y="125" text-anchor="middle" font-size="15" font-weight="700" fill="{INK}">1</text>',
    f'<circle cx="275" cy="60" r="13" fill="#fff" stroke="{LN}" stroke-width="1.25"/><text x="275" y="65" text-anchor="middle" font-size="15" font-weight="700" fill="{INK}">1</text>',
    f'<circle cx="548" cy="120" r="13" fill="#fff" stroke="{LN}" stroke-width="1.25"/><text x="548" y="125" text-anchor="middle" font-size="15" font-weight="700" fill="{INK}">2</text>',
    f'<circle cx="505" cy="190" r="13" fill="#fff" stroke="{LN}" stroke-width="1.25"/><text x="505" y="195" text-anchor="middle" font-size="15" font-weight="700" fill="{INK}">2</text>',
    f'<circle cx="300" cy="315" r="13" fill="#fff" stroke="{LN}" stroke-width="1.25"/><text x="300" y="320" text-anchor="middle" font-size="15" font-weight="700" fill="{INK}">3</text>',
    f'<circle cx="460" cy="315" r="13" fill="#fff" stroke="{LN}" stroke-width="1.25"/><text x="460" y="320" text-anchor="middle" font-size="15" font-weight="700" fill="{INK}">4</text>',
    note(430, '△ 중앙부처   ○ 지자체   □ 공기업·국회·감사원·시민사회   ①~④ 대립 관계 (슬라이드 설명과 대응)'),
    note(450, '범시민대책회의: 1997 결성 · 생략: 농림부(2000.4 용수계획 철회), 언론'),
]) + '</svg>'

m = 'a3'
figs['그림3_제3기_정책네트워크'] = head(454, '그림 3. 제3기 정책네트워크 (2001~2011)', m) + ''.join([
    path('M173 140H215V370H310'), path('M380 155V228'), path('M410 120H574', m),
    path('M574 190H460V228'), path('M545 270H510'), path('M380 292V360'),
    path('M540 390H452', m), path('M640 290V370', dash=True), path('M202 390H308', m),
    tri(130, 85, '해양수산부'), tri(380, 85, '건설교통부'),
    el(640, 120, '안산시', ry=24), el(640, 190, '경기·시흥·화성', ry=24, size=15),
    f'<rect x="250" y="228" width="260" height="64" fill="#fff" stroke="{LN}" stroke-width="1.25"/>'
    f'<rect x="254" y="232" width="252" height="56" fill="none" stroke="{LN}" stroke-width="1"/>'
    f'<text x="380" y="256" text-anchor="middle" font-weight="700" fill="{INK}">시화지구 지속가능발전협의회</text>'
    f'<text x="380" y="279" text-anchor="middle" font-size="13.5" fill="{Q}">2004.1 출범, 2008.4 제도화</text>',
    rb(640, 270, 190, '시화호 시민연대회의'), rb(380, 380, 140, '한국수자원공사'),
    rb(640, 390, 200, 'MTV 반대 시민대책위'), rb(130, 390, 140, '어민(보상 분쟁)'),
    note(440, '△ 중앙부처   ○ 지자체   □ 공기업·시민사회   이중선 민관 협의체'),
]) + '</svg>'

for name, svg in figs.items():
    p = out / f'{name}.svg'; p.write_text(svg, encoding='utf-8')
    subprocess.run(['rsvg-convert', '-o', str(out / f'{name}.png'), str(p)], check=True)
print('\n'.join(str(x) for x in sorted(out.iterdir())))
