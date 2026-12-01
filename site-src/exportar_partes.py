#!/usr/bin/env python3
"""Divide cada página em partes .txt para colar em vários widgets HTML do Elementor.
Usa o HTML autónomo (CSS, JS, fotos e vídeos dentro). A página inicial fica em 5 partes;
as outras em 1 a 3, consoante o tamanho. Correr depois de exportar_autonomo.py.
"""
import os, re, glob, zipfile, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "..", "colar-no-elementor")
OUT = os.path.join(BASE, "..", "colar-por-partes")
LIMITE = 450 * 1024

ORDEM = [("00-inicio", "Início", "inicio", ""), ("marcas-de-moda", "Marcas de moda", "marcas-de-moda", ""),
         ("empresas", "Empresas", "empresas", ""), ("metodo-fibra", "Método FIBRA", "metodo-fibra", ""),
         ("metodo-fibra__candidatura", "Candidatura FIBRA", "candidatura", "Método FIBRA"),
         ("diagnostico-alinhavar", "Diagnóstico Alinhavar", "diagnostico-alinhavar", ""),
         ("diagnostico-alinhavar__candidatura", "Candidatura Diagnóstico", "candidatura", "Diagnóstico Alinhavar"),
         ("consultoria-tafeta-360", "Consultoria Tafetá 360", "consultoria-tafeta-360", ""),
         ("palestras", "Palestras", "palestras", ""), ("sobre", "Sobre", "sobre", ""), ("contacto", "Contacto", "contacto", ""),
         ("ferramentas", "Ferramentas", "ferramentas", ""), ("calculadora-de-margem", "Calculadora de margem", "calculadora-de-margem", ""),
         ("autodiagnostico", "Autodiagnóstico", "autodiagnostico", ""), ("guia-10-perguntas", "Guia grátis", "guia-10-perguntas", ""),
         ("lista-estrategica-de-fornecedores", "Lista de Fornecedores", "lista-estrategica-de-fornecedores", ""),
         ("servicos", "Serviços", "servicos", ""), ("blog", "Blog", "blog", ""), ("guias", "Guias", "guias", ""),
         ("guias__como-calcular-preco-e-margem-de-uma-peca-de-roupa", "Guia: preço e margem", "como-calcular-preco-e-margem-de-uma-peca-de-roupa", "Guias"),
         ("guias__como-escolher-fornecedor-textil-em-portugal", "Guia: fornecedor têxtil", "como-escolher-fornecedor-textil-em-portugal", "Guias"),
         ("guias__revenda-ou-marca-propria", "Guia: revenda ou marca própria", "revenda-ou-marca-propria", "Guias"),
         ("perguntas-frequentes", "Perguntas frequentes", "perguntas-frequentes", ""),
         ("politica-de-privacidade", "Política de privacidade", "politica-de-privacidade", ""), ("politica-de-cookies", "Política de cookies", "politica-de-cookies", ""), ("termos-e-condicoes", "Termos e condições", "termos-e-condicoes", ""), ("informacao-legal", "Informação legal", "informacao-legal", ""), ("obrigada", "Obrigada", "obrigada", "")]

FIX = ("#ts .mast{position:fixed!important;left:0;right:0;top:0;z-index:1001}"
       "body.admin-bar #ts .mast{top:32px}#ts .mast+main{padding-top:76px}"
       ".elementor-widget-html:has(#ts){margin:0!important}")

def split_page(h, n_fixed=None):
    style = re.search(r"<style>.*?</style>", h, re.S).group(0)
    head_bits = h[:h.index("<style>")]                       # fontes
    after_style = h[h.index("</style>") + 8:]
    pre = after_style[:after_style.index('<div id="ts">')]     # TS_FORM_ENDPOINT + JSON-LD
    script = re.search(r"<script>(?!window\.TS_FORM)[\s\S]*</script>\s*$", h).group(0)
    body = after_style[after_style.index('<div id="ts">') + len('<div id="ts">'):]
    body = body[:body.rindex("</div>", 0, body.rindex(script[:20]) if script[:20] in body else len(body))]
    m_main = body.index('<main id="conteudo">')
    header = body[:m_main]
    main_end = body.index("</main>")
    main_inner = body[m_main + len('<main id="conteudo">'):main_end]
    tail = body[main_end + len("</main>"):]
    # cortar o miolo nas fronteiras de topo (sections, svg da linha, artigos)
    blocks, depth, start, i = [], 0, 0, 0
    for m in re.finditer(r"<(/?)(section|svg|article|div)\b[^>]*>", main_inner):
        if m.group(1): depth -= 1
        elif not m.group(0).endswith("/>"): depth += 1
        if depth == 0:
            blocks.append(main_inner[start:m.end()]); start = m.end()
    if main_inner[start:].strip(): blocks.append(main_inner[start:])
    total = sum(len(b) for b in blocks)
    n = n_fixed or max(1, min(5, -(-total // LIMITE)))
    alvo, partes, cur = total / n, [], ""
    for b in blocks:
        if cur and len(cur) + len(b) > alvo * 1.15 and len(partes) < n - 1:
            partes.append(cur); cur = ""
        cur += b
    partes.append(cur)
    while n_fixed and len(partes) < n_fixed:
        k = max(range(len(partes)), key=lambda j: len(partes[j]))
        bs = [b for b in blocks if b in partes[k]]
        cut = partes[k].find(bs[len(bs) // 2]) if len(bs) > 1 else -1
        if cut <= 0: break
        partes[k:k + 1] = [partes[k][:cut], partes[k][cut:]]
    out = []
    for k, p in enumerate(partes):
        s = ""
        if k == 0:
            s += head_bits + style.replace("</style>", FIX + "</style>") + pre + '<div id="ts">' + header + '<main id="conteudo">'
        else:
            s += '<div id="ts"><main>'
        s += p + "</main>"
        if k == len(partes) - 1:
            s += tail + "</div>" + script
        else:
            s += "</div>"
        out.append(s)
    return out

if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
linhas = []
for i, (name, titulo, slug, mae) in enumerate(ORDEM, 1):
    f = os.path.join(SRC, name + ".html")
    if not os.path.exists(f): continue
    h = open(f, encoding="utf-8").read()
    partes = split_page(h, 5 if name == "00-inicio" else None)
    pasta = os.path.join(OUT, f"{i:02d} - {titulo}")
    os.makedirs(pasta)
    for k, p in enumerate(partes, 1):
        open(os.path.join(pasta, f"parte {k} de {len(partes)}.txt"), "w", encoding="utf-8").write(p)
    linhas.append(f"{i:02d}. {titulo}  →  endereço: {slug}" + (f"  (página-mãe: {mae})" if mae else "") + f"  →  {len(partes)} parte(s)")
    print(f"{i:02d} {titulo}: {len(partes)} partes, " + ", ".join(f"{round(len(p)/1024)}KB" for p in partes))

leia = """COMO COLAR CADA PÁGINA NO ELEMENTOR

Para cada pasta, por ordem:
1. WordPress → Páginas → Adicionar nova. Escreve o título. Publica como rascunho.
2. Carrega em "Editar com Elementor".
3. Na pesquisa da esquerda escreve HTML. Arrasta o widget HTML para a página, uma vez por cada parte,
   uns por baixo dos outros (parte 1 em cima, parte 2 por baixo, etc.).
4. Abre "parte 1" no Bloco de Notas → Ctrl+A → Ctrl+C → clica no 1.º widget HTML → Ctrl+V.
   Repete com a parte 2 no 2.º widget, e assim por diante.
5. Publicar.

No fim: Definições → Ligações permanentes → "Nome do artigo". E em cada página, o endereço
(slug) tem de ser o que está na lista abaixo, para o menu funcionar.
Definições → Leitura → Página inicial → Início.

LISTA
""" + "\n".join(linhas) + "\n"
open(os.path.join(OUT, "00 - LEIA-ME.txt"), "w", encoding="utf-8").write(leia)
zp = os.path.join(BASE, "..", "site-por-partes-elementor.zip")
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, fs in os.walk(OUT):
        for f in fs:
            z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), OUT))
print(zp, os.path.getsize(zp) // 1024, "KB")
