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

PAGINA = Path(__file__).with_name("central_stories_template.html").read_text(encoding="utf-8")
saida = (PAGINA
         .replace("{{FILTROS}}", filtros)
         .replace("{{BRIEFINGS}}", "\n".join(cards_html))
         .replace("{{TOTAL}}", str(len(itens)))
         .replace("{{PRIMEIRO}}", itens[-1]["rotulo"] + " " + itens[-1]["data"][:4])
         .replace("{{ULTIMO}}", itens[0]["rotulo"] + " " + itens[0]["data"][:4]))
(BASE / "central-stories.html").write_text(saida, encoding="utf-8")
print("central-stories.html ·", len(itens), "briefings ·", contagem)
