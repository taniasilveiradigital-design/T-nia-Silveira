"""Gera central-stories.html: cores da marca para stories + briefings de stories da Sarah.

Uso: python3 sync/central_stories.py   (a partir de app-copy-fibra/)
Lê conteudos-trello.json e escreve central-stories.html.
"""
import html
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
cards = json.loads((BASE / "conteudos-trello.json").read_text(encoding="utf-8"))

TAGS = [
    ("bastidores", "Bastidores", r"bastidor"),
    ("venda", "Venda · FIBRA", r"\bfibra\b|mentoria|vaga|vend[ae]r? |chamada|lista de espera"),
    ("depoimento", "Depoimento", r"depoimento|elogio|feedback"),
    ("caixinha", "Caixinha", r"caixinha"),
    ("sondagem", "Sondagem", r"enquete|sondagem|quiz|vota"),
    ("pausa", "Pausa no feed", r"pausa"),
]

DIAS = {"Segunda": "Seg", "Terça": "Ter", "Quarta": "Qua", "Quinta": "Qui", "Sexta": "Sex", "Sábado": "Sáb", "Domingo": "Dom"}
MESES = ["", "jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def linha_html(txt):
    t = html.escape(txt)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(.+?)\*(?!\w)", r"<i>\1</i>", t)
    t = re.sub(r"_(.+?)_", r"<i>\1</i>", t)
    t = re.sub(r"(https?://[^\s<]+)", r'<a href="\1" target="_blank" rel="noopener">ver inspiração</a>', t)
    return t


itens = []
for c in cards:
    st = c.get("stories")
    if not st:
        continue
    linhas = st if isinstance(st, list) else str(st).split("\n")
    linhas = [l.strip() for l in linhas if l and l.strip()]
    texto = " ".join(linhas) + " " + c.get("titulo", "")
    tags = [k for k, _, r in TAGS if re.search(r, texto, re.I)]
    corpo = []
    for l in linhas:
        if re.fullmatch(r"\*\*[^*]+\*\*", l):
            corpo.append(f'<h4>{html.escape(l.strip("*"))}</h4>')
        else:
            corpo.append(f"<p>{linha_html(l)}</p>")
    a, m, d = c["data"].split("-")
    itens.append({
        "data": c["data"],
        "rotulo": f'{DIAS.get(c.get("dia",""), c.get("dia",""))} {int(d)} {MESES[int(m)]}',
        "formato": c.get("formato") or "",
        "titulo": c.get("titulo") or "",
        "tags": tags,
        "corpo": "".join(corpo),
        "busca": texto.lower(),
    })

itens.sort(key=lambda x: x["data"], reverse=True)
contagem = {k: sum(1 for i in itens if k in i["tags"]) for k, _, _ in TAGS}

cards_html = []
for i in itens:
    chips = "".join(f'<span class="tag t-{t}">{dict((k, n) for k, n, _ in TAGS)[t]}</span>' for t in i["tags"])
    cards_html.append(
        f'<article class="brief" data-tags="{" ".join(i["tags"])}" data-busca="{html.escape(i["busca"])}">'
        f'<header><span class="data">{i["rotulo"]}</span><span class="fmt">{html.escape(i["formato"])}</span></header>'
        f'<h3>{html.escape(i["titulo"])}</h3><div class="tags">{chips}</div>'
        f'<details><summary>Ver briefing</summary><div class="corpo">{i["corpo"]}</div></details></article>'
    )

filtros = '<button class="f on" data-f="todos">Todos · ' + str(len(itens)) + "</button>" + "".join(
    f'<button class="f" data-f="{k}" data-n="{contagem[k]}" data-nome="{n}">{n} · {contagem[k]}</button>' for k, n, _ in TAGS
)

# ---------- Quadro semanal (copies/semana-*/sNN.md + fNN.md) ----------
COPIES = BASE.parent / "copies"
MES_N = {"jan":1,"fev":2,"mar":3,"abr":4,"mai":5,"jun":6,"jul":7,"ago":8,"set":9,"out":10,"nov":11,"dez":12}
DIA_SEM = ["Segunda","Terça","Quarta","Quinta","Sexta","Sábado","Domingo"]
import datetime as _dt

def mes_do_dia(pasta, dia):
    toks = re.findall(r"(\d+)(?:-|)([a-z]{3})?", pasta.replace("semana-", ""))
    meses = [MES_N[m] for _, m in toks if m in MES_N]
    if len(meses) >= 2 and dia >= int(toks[0][0]):
        return meses[0]
    return meses[-1]

def capa_feed(f):
    if not f.exists():
        return ""
    t = f.read_text(encoding="utf-8")
    m = re.search(r"## Reels · Texto da capa\n(.+)", t) or re.search(r"## Capa\n(?:\[.*\]\n)?\*\*(.+?)\*\*", t) or re.search(r"## (?:Slide 1|Capa)[^\n]*\n(?:\[.*\]\n)?([^\n\[]+)", t) or re.search(r"\*\*([^*\n]{12,})\*\*", t)
    tipo = re.search(r"Tipo: ([^·\n]+)", t)
    capa = re.sub(r"^Título grande:\s*", "", (m.group(1) if m else "").replace("**", "")).strip()
    return " · ".join(x for x in [capa, tipo.group(1).strip() if tipo else ""] if x)

ROT = [("Caixa branca", "cx-br"), ("Caixa castanha", "cx-ca"), ("Caixinha", "cx-q"), ("Sondagem", "cx-q"), ("Autocolante", "cx-q")]

LAB = re.compile(r"(Caixa branca|Caixa castanha|Caixinha|[Ss]ondagem|Autocolante)\s*:\s*")
CLS = {"caixa branca": "cx-br", "caixa castanha": "cx-ca"}

def story_html(linha):
    m = re.match(r"Story (\d+) · (.+)", linha)
    if not m:
        return f'<p class="nota">{linha_html(linha)}</p>'
    num, resto = m.groups()
    ms = list(LAB.finditer(resto))
    if ms:
        desc, falas = resto[:ms[0].start()], []
        for i, x in enumerate(ms):
            fim = ms[i + 1].start() if i + 1 < len(ms) else len(resto)
            txt = resto[x.end():fim].strip().rstrip("/+—.").strip()
            rot = x.group(1).lower()
            if rot in CLS:
                falas.append((CLS[rot], txt.strip('"').strip()))
            else:
                falas.append(("cx-q", x.group(1).capitalize() + ": " + txt))
    else:
        desc, _, fala = resto.partition(" — ")
        partes_f = [x.strip().strip('"').strip() for x in re.split(r'"\s*/\s*"', fala.strip())] if fala.strip() else []
        falas = [("cx-br" if i == 0 else "cx-ca", x) for i, x in enumerate(partes_f) if x] if len(partes_f) > 1 else [("cx-fala", fala.strip().strip('"'))] if fala.strip() else []
    desc = desc.strip().rstrip("—/+").strip().rstrip(".") 
    partes = "".join(f'<span class="cx {c}">{linha_html(t)}</span>' for c, t in falas if t)
    venda = " venda" if "story de venda" in desc.lower() else ""
    return f'<div class="st{venda}"><span class="n">{num}</span><div><p class="desc">{linha_html(desc)}</p>{partes}</div></div>'

semanas = []
for pasta in sorted(COPIES.glob("semana-*")):
    dias = []
    for f in pasta.glob("s*.md"):
        d = int(re.sub(r"\D", "", f.stem))
        mes = mes_do_dia(pasta.name, d)
        data = _dt.date(2026, mes, d)
        txt = f.read_text(encoding="utf-8")
        blocos = {"manha": [], "tarde": [], "noite": []}
        atual, extra = None, []
        for l in txt.splitlines():
            l = l.strip()
            if not l: continue
            if l.startswith("## "):
                h = l.lower()
                if "manhã e tarde" in h: atual = "manha_tarde"
                elif "manhã" in h: atual = "manha"
                elif "tarde" in h: atual = "tarde"
                elif "noite" in h: atual = "noite"
                else: atual = "extra"; extra.append(f"<h4>{html.escape(l[3:])}</h4>")
                continue
            if atual == "extra" or atual is None:
                extra.append(f"<p>{linha_html(l.lstrip('- '))}</p>"); continue
            alvo = "manha" if atual == "manha_tarde" else atual
            blocos[alvo].append(story_html(l))
            if atual == "manha_tarde": blocos["tarde"] = ['<p class="nota">Junto com a manhã.</p>']
        dias.append({"data": data, "blocos": blocos, "extra": "".join(extra),
                     "feed": capa_feed(pasta / f"f{f.stem[1:]}.md")})
    dias.sort(key=lambda x: x["data"])
    if dias:
        semanas.append({"id": "s" + dias[0]["data"].strftime("%m%d"), "dias": dias})

quadro_tabs, quadro_corpo = [], []
for i, s in enumerate(semanas):
    a, b = s["dias"][0]["data"], s["dias"][-1]["data"]
    nome = f'{a.day} {MESES[a.month]} a {b.day} {MESES[b.month]}'
    quadro_tabs.append(f'<button class="f wk" data-wk="{s["id"]}" data-ini="{a.isoformat()}">{nome}</button>')
    linhas = []
    for d in s["dias"]:
        cel = lambda k: "".join(d["blocos"][k]) or '<p class="nota">Sem stories.</p>'
        feed = f'<p class="feed">Feed: {html.escape(d["feed"])}</p>' if d["feed"] else '<p class="feed">Sem post no feed</p>'
        linhas.append(
            f'<div class="dia"><div class="dh"><b>{DIA_SEM[d["data"].weekday()]} {d["data"].day}</b>{feed}</div>'
            f'<div class="col"><h5>Manhã</h5>{cel("manha")}</div><div class="col"><h5>Tarde</h5>{cel("tarde")}</div>'
            f'<div class="col"><h5>Noite</h5>{cel("noite")}</div>'
            + (f'<details class="ext"><summary>Notas para os criativos</summary>{d["extra"]}</details>' if d["extra"] else "")
            + "</div>")
    quadro_corpo.append(f'<div class="wkbody" data-wk="{s["id"]}">{"".join(linhas)}</div>')

PAGINA = Path(__file__).with_name("central_stories_template.html").read_text(encoding="utf-8")
saida = (PAGINA
         .replace("{{FILTROS}}", filtros)
         .replace("{{BRIEFINGS}}", "\n".join(cards_html))
         .replace("{{QTABS}}", "".join(quadro_tabs))
         .replace("{{QUADRO}}", "".join(quadro_corpo))
         .replace("{{TOTAL}}", str(len(itens)))
         .replace("{{PRIMEIRO}}", itens[-1]["rotulo"] + " " + itens[-1]["data"][:4])
         .replace("{{ULTIMO}}", itens[0]["rotulo"] + " " + itens[0]["data"][:4]))
(BASE / "central-stories.html").write_text(saida, encoding="utf-8")
print("central-stories.html ·", len(itens), "briefings ·", contagem)
