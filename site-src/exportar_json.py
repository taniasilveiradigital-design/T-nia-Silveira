#!/usr/bin/env python3
"""Exporta o site inteiro para site-src/site.json. Correr depois de build.py."""
import json, os, re, glob, html
from html.parser import HTMLParser

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")
SRC = os.path.dirname(os.path.abspath(__file__))

class P(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "header", "footer", "nav"}
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "blockquote", "summary", "td", "th", "figcaption", "label", "legend", "b", "span"}
    def __init__(s):
        super().__init__(); s.skip = 0; s.stack = []; s.sections = []; s.cur = None; s.buf = []; s.tag = None
        s.links = []; s.ld = []; s.inld = False; s.meta = {}; s.title = ""; s.intitle = False; s.depth_main = 0
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == "script" and a.get("type") == "application/ld+json": s.inld = True; return
        if t == "title": s.intitle = True
        if t == "meta" and a.get("name") == "description": s.meta["descricao"] = a.get("content", "")
        if t == "link" and a.get("rel") == "canonical": s.meta["url"] = a.get("href", "")
        if t in s.SKIP: s.skip += 1; return
        if s.skip: return
        if t == "section" or (t == "article" and s.cur is None):
            s.cur = {"tipo": " ".join(c for c in (a.get("class") or "").split()) or "seccao", "id": a.get("id"), "conteudo": []}
            s.sections.append(s.cur)
        if t in ("h1", "h2", "h3", "h4", "p", "li", "blockquote", "summary", "figcaption", "td", "th", "legend", "label"):
            s.flush(); s.tag = t
        if t == "a" and a.get("href") and not a["href"].startswith("#"):
            s.links.append(a["href"])
        if t == "img" and s.cur is not None and a.get("alt"):
            s.cur["conteudo"].append({"imagem": a.get("src"), "alt": a.get("alt")})
        if t == "video" and s.cur is not None:
            s.cur["conteudo"].append({"video": a.get("poster", "").replace("-poster.jpg", ".mp4"), "descricao": a.get("aria-label")})
    def handle_endtag(s, t):
        if t == "script" and s.inld: s.inld = False; return
        if t == "title": s.intitle = False
        if t in s.SKIP: s.skip = max(0, s.skip - 1); return
        if s.skip: return
        if t == s.tag: s.flush()
        if t == "section": s.flush(); s.cur = None
    def handle_data(s, d):
        if s.inld: s.ld.append(d); return
        if s.intitle: s.title += d; return
        if s.skip or s.tag is None: return
        s.buf.append(d)
    def flush(s):
        txt = re.sub(r"\s+", " ", "".join(s.buf)).strip(); s.buf = []
        if txt and s.tag and not txt.startswith("Não preencher"):
            tipo = {"h1": "titulo", "h2": "titulo", "h3": "subtitulo", "h4": "subtitulo", "li": "item", "blockquote": "citacao",
                    "summary": "pergunta", "label": "campo", "legend": "titulo_form", "td": "celula", "th": "celula"}.get(s.tag, "texto")
            if s.cur is None:
                s.cur = {"tipo": "seccao", "id": None, "conteudo": []}; s.sections.append(s.cur)
            s.cur["conteudo"].append({tipo: txt})
        s.tag = None

paginas = []
ORDEM = ["/", "/marcas-de-moda/", "/empresas/", "/metodo-fibra/", "/diagnostico-alinhavar/", "/diagnostico-alinhavar/candidatura/", "/consultoria-tafeta-360/", "/palestras/", "/ferramentas/", "/sobre/"]
for fn in sorted(glob.glob(os.path.join(ROOT, "**", "index.html"), recursive=True)):
    rel = "/" + os.path.relpath(os.path.dirname(fn), ROOT).replace(".", "").strip("/")
    rel = "/" if rel == "/" else rel + "/"
    if rel in ("/obrigada/",): continue
    p = P(); p.feed(open(fn, encoding="utf-8").read())
    secs = [x for x in p.sections if x["conteudo"]]
    try: dados = json.loads("".join(p.ld))
    except Exception: dados = None
    paginas.append({"caminho": rel, "url": p.meta.get("url"), "titulo_seo": html.unescape(p.title.strip()),
                    "descricao_seo": html.unescape(p.meta.get("descricao", "")), "seccoes": secs,
                    "ligacoes": sorted(set(l for l in p.links if l.startswith("/") or l.startswith("http"))), "dados_estruturados": dados})

paginas.sort(key=lambda x: (ORDEM.index(x["caminho"]) if x["caminho"] in ORDEM else 99, x["caminho"]))

# dados de negócio vindos do build.py
ns = {"__file__": os.path.join(SRC, "build.py")}
codigo = open(os.path.join(SRC, "build.py"), encoding="utf-8").read()
cabeca = codigo.split("# =====================================================================\n# HOME")[0]
cabeca = cabeca.replace('ROOT = os.path.join', 'ROOT_ = os.path.join')
exec(compile(cabeca, "build.py", "exec"), ns)
css = open(os.path.join(ROOT, "assets", "site.css"), encoding="utf-8").read()
tokens = dict(re.findall(r"--([a-z0-9]+):([^;]+);", css.split("}")[0]))

site = {
    "site": "taniasilveira.pt",
    "gerado_em": ns["HOJE"],
    "marca": {
        "nome": "Tânia Silveira",
        "posicionamento": "Estratégia para marcas de moda e empresas têxteis",
        "anos_experiencia": int(ns["ANOS"]),
        "local": "Guimarães, Portugal",
        "email": ns["EMAIL_AGENDA"],
        "whatsapp": "+" + ns["WHATSAPP"],
        "redes": {"instagram": ns["LINKS"]["instagram"], "linkedin": ns["LINKS"]["linkedin"]},
        "clientes": ns["CLIENTES"],
        "identidade_visual": {"cores": tokens, "tipografia": {"titulos": "Cormorant Garamond", "texto": "Raleway", "assinatura": "Dr Sugiyama"}},
    },
    "publicos": {
        "marcas_de_moda": {"pagina": "/marcas-de-moda/", "servicos": ["/lista-estrategica-de-fornecedores/", "/diagnostico-alinhavar/", "/consultoria-tafeta-360/", "/metodo-fibra/"]},
        "empresas_texteis": {"pagina": "/empresas/", "modelo": "Começa sempre por uma consultoria; depois, plano à medida"},
    },
    "servicos": [
        {"nome": "Diagnóstico Alinhavar", "pagina": "/diagnostico-alinhavar/", "formato": "Sessão gratuita de 30 minutos, por candidatura", "candidatura": "/diagnostico-alinhavar/candidatura/"},
        {"nome": "Consultoria Tafetá 360", "pagina": "/consultoria-tafeta-360/", "formato": "2 horas + 1 hora de seguimento ao fim de um mês", "marcacao": "Agenda no site, 2 semanas de antecedência, formulário enviado pela Tânia antes da sessão"},
        {"nome": "Método FIBRA", "pagina": "/metodo-fibra/", "formato": "6 meses, 12 sessões 1:1, por candidatura", "pilares": ["Mentalidade", "Produto", "Digital"], "candidatura": ns["LINKS"]["fibra"]},
        {"nome": "Consultoria para empresas", "pagina": "/empresas/", "formato": "Consultoria inicial + plano à medida"},
        {"nome": "Palestras e workshops", "pagina": "/palestras/", "formatos": [f[0] for f in ns.get("FORMATOS", [])] or ["Palestra", "Workshop prático", "Aula ou masterclass", "Formação para equipas"]},
        {"nome": "Lista Estratégica de Fornecedores", "pagina": "/lista-estrategica-de-fornecedores/", "precos": [
            {"opcao": "Revenda", "preco_eur": 49, "checkout": ns["LINKS"]["lista_revenda"]},
            {"opcao": "Marca do Zero", "preco_eur": 49, "checkout": ns["LINKS"]["lista_zero"]},
            {"opcao": "Combo Experiência", "preco_eur": 69, "checkout": ns["LINKS"]["lista_combo"]}]},
    ],
    "ferramentas": [{"nome": "Calculadora de margem", "pagina": "/calculadora-de-margem/"}, {"nome": "Autodiagnóstico", "pagina": "/autodiagnostico/"},
                    {"nome": "Guia grátis: as 10 perguntas antes de produzires uma coleção", "pagina": "/guia-10-perguntas/", "ficheiro": "/assets/guia-10-perguntas-antes-de-produzir.pdf"}],
    "prova_social": {
        "casos_reais": [{"tipo": t, "titulo": h, "texto": d, "licao": l} for t, h, d, l in ns["CASOS"]],
        "mensagens_de_clientes": [{"texto": re.sub(r"\[\[|\]\]", "", q), "destaque": re.findall(r"\[\[(.+?)\]\]", q), "quem": n, "origem": m} for q, n, m in ns["FEEDBACKS"]],
    },
    "agenda": json.load(open(os.path.join(SRC, "..", "netlify", "functions", "_agenda.json"), encoding="utf-8")),
    "paginas": paginas,
}
out = os.path.join(SRC, "site.json")
json.dump(site, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(out, len(paginas), "páginas", os.path.getsize(out) // 1024, "KB")
