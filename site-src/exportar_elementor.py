#!/usr/bin/env python3
"""Gera o pacote para WordPress + Elementor em ../elementor/ e ../elementor.zip.
Correr depois de build.py:  python3 site-src/exportar_elementor.py
"""
import os, re, json, glob, shutil, html, csv, uuid, zipfile

BASE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(BASE, "..", "site")
OUT = os.path.join(BASE, "..", "elementor")
EMAIL = "contacto@taniasilveira.pt"
ASSETS = "/ts/"                         # pasta onde ficam CSS, JS, imagens, vídeos e PDF no servidor
ENDPOINT = f"https://formsubmit.co/ajax/{EMAIL}"
ACTION = f"https://formsubmit.co/{EMAIL}"

def eid():
    return uuid.uuid4().hex[:7]

# ---------- CSS: prefixa tudo com #ts para ganhar aos estilos do tema/Elementor ----------
def prefix_css(css):
    out, i = [], 0
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    def sel(s):
        parts = []
        for p in s.split(","):
            p = p.strip()
            if not p: continue
            if p.startswith(":root"):
                parts.append(p.replace(":root", "#ts", 1))
            elif p in ("html", "body"):
                parts.append("#ts")
            elif re.match(r"body[.\[:]", p):
                m = re.match(r"body(\S*)\s*(.*)", p)
                parts.append(f"body{m.group(1)} #ts {m.group(2)}".strip())
            elif p.startswith("body"):
                parts.append("#ts" + p[4:])
            elif p.startswith("html"):
                parts.append("#ts" + p[4:])
            elif p in ("*", "*::before", "*::after"):
                parts.append("#ts " + p)
            else:
                parts.append("#ts " + p)
        return ",".join(parts)
    def block(text):
        res, pos = [], 0
        while pos < len(text):
            b = text.find("{", pos)
            if b < 0: break
            head = text[pos:b].strip()
            depth, j = 1, b + 1
            while depth and j < len(text):
                depth += {"{": 1, "}": -1}.get(text[j], 0); j += 1
            body = text[b + 1:j - 1]
            if head.startswith("@media") or head.startswith("@supports"):
                res.append(head + "{" + block(body) + "}")
            elif head.startswith("@"):
                res.append(head + "{" + body + "}")
            else:
                res.append(sel(head) + "{" + body + "}")
            pos = j
        return "".join(res)
    return block(css)

# ---------- páginas ----------
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(os.path.join(OUT, "templates"))
shutil.copytree(os.path.join(SITE, "assets"), os.path.join(OUT, "ts"))
css = open(os.path.join(SITE, "assets", "site.css"), encoding="utf-8").read()
css = css.replace("/assets/", ASSETS)
base = "html{scroll-behavior:smooth}body{margin:0!important;background:#faf6f1}#ts{position:relative}\n"
open(os.path.join(OUT, "ts", "site.css"), "w", encoding="utf-8").write(base + prefix_css(css))
for f in ("llms.txt", "robots.txt"):
    shutil.copy(os.path.join(SITE, f), OUT)

def conv_forms(h):
    # formulários normais: enviam por FormSubmit para o email, e voltam à página de obrigado
    def repl(m):
        tag = m.group(0)
        name = re.search(r'name="([^"]+)"', tag)
        nm = name.group(1) if name else "formulario"
        tag = re.sub(r'\s(data-netlify|netlify-honeypot)="[^"]*"', "", tag)
        if 'action="' in tag:
            tag = re.sub(r'action="[^"]*"', f'action="{ACTION}"', tag)
            tag += (f'<input type="hidden" name="_next" value="https://taniasilveira.pt/obrigada/">'
                    f'<input type="hidden" name="_subject" value="Site · {nm}"><input type="hidden" name="_captcha" value="false">')
        return tag
    h = re.sub(r"<form\b[^>]*>", repl, h)
    h = h.replace('name="bot-field"', 'name="_honey"').replace('name="empresa"><', 'name="_honey"><', 1) if False else h.replace('name="bot-field"', 'name="_honey"')
    h = re.sub(r'<input type="hidden" name="form-name" value="[^"]*">', "", h)
    return h

rows = []
for fn in sorted(glob.glob(os.path.join(SITE, "**", "index.html"), recursive=True)):
    rel = os.path.relpath(os.path.dirname(fn), SITE)
    path = "/" if rel == "." else "/" + rel + "/"
    src = open(fn, encoding="utf-8").read()
    title = html.unescape(re.search(r"<title>(.*?)</title>", src, re.S).group(1).strip())
    desc = html.unescape((re.search(r'<meta name="description" content="([^"]*)"', src) or [None, ""])[1])
    ld = re.search(r'<script type="application/ld\+json">.*?</script>', src, re.S)
    body = re.search(r"<body>(.*)</body>", src, re.S).group(1)
    body = body.replace('src="/assets/', f'src="{ASSETS}').replace('href="/assets/', f'href="{ASSETS}') \
               .replace('srcset="/assets/', f'srcset="{ASSETS}').replace(', /assets/', f', {ASSETS}') \
               .replace('poster="/assets/', f'poster="{ASSETS}')
    body = conv_forms(body)
    ldtxt = ld.group(0).replace("https://taniasilveira.pt/assets/", "https://taniasilveira.pt" + ASSETS) if ld else ""
    widget = (
        '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400;1,500&family=Raleway:wght@400;500;600&family=Dr+Sugiyama&display=swap">'
        f'<link rel="stylesheet" href="{ASSETS}site.css">'
        f'<script>window.TS_FORM_ENDPOINT="{ENDPOINT}";</script>'
        + ldtxt +
        '<div id="ts">' + body.strip() + "</div>"
    )
    slug = "inicio" if path == "/" else path.strip("/").split("/")[-1]
    parent = "" if path.count("/") <= 2 else path.strip("/").split("/")[-2]
    tpl = {
        "version": "0.4", "title": title.split(" · ")[0], "type": "page",
        "page_settings": {"template": "elementor_canvas"},
        "content": [{
            "id": eid(), "elType": "container", "isInner": False,
            "settings": {"content_width": "full", "flex_gap": {"unit": "px", "size": 0, "column": "0", "row": "0"},
                         "padding": {"unit": "px", "top": "0", "right": "0", "bottom": "0", "left": "0", "isLinked": True},
                         "margin": {"unit": "px", "top": "0", "right": "0", "bottom": "0", "left": "0", "isLinked": True}},
            "elements": [{"id": eid(), "elType": "widget", "widgetType": "html", "settings": {"html": widget}, "elements": []}],
        }],
    }
    name = "00-inicio" if path == "/" else path.strip("/").replace("/", "__")
    json.dump(tpl, open(os.path.join(OUT, "templates", name + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    os.makedirs(os.path.join(OUT, "html-para-colar"), exist_ok=True)
    open(os.path.join(OUT, "html-para-colar", name + ".html"), "w", encoding="utf-8").write(widget)
    rows.append({"pagina_wordpress": tpl["title"], "endereco": path, "slug": slug, "pagina_mae": parent,
                 "modelo_elementor": "templates/" + name + ".json", "titulo_seo": title, "descricao_seo": desc})

order = ["/", "/marcas-de-moda/", "/empresas/", "/metodo-fibra/", "/metodo-fibra/candidatura/", "/diagnostico-alinhavar/",
         "/diagnostico-alinhavar/candidatura/", "/consultoria-tafeta-360/", "/palestras/", "/sobre/", "/ferramentas/"]
rows.sort(key=lambda r: (order.index(r["endereco"]) if r["endereco"] in order else 99, r["endereco"]))
with open(os.path.join(OUT, "paginas.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";"); w.writeheader(); w.writerows(rows)

# ---------- instruções ----------
tabela = "\n".join(f"| {i+1} | {r['pagina_wordpress']} | `{r['endereco']}` | {r['pagina_mae'] or '—'} | `{r['modelo_elementor']}` |" for i, r in enumerate(rows))
leia = f"""# Site taniasilveira.pt no Elementor

Este pacote tem o site completo, pronto a importar no WordPress com Elementor.
Cada página é um modelo Elementor com o design, os textos, as fotos, os vídeos, a calculadora,
o autodiagnóstico, a agenda e os formulários.

## O que está aqui

- `templates/` — um ficheiro `.json` por página ({len(rows)} páginas).
- `ts/` — CSS, JavaScript, fotos, vídeos e o guia em PDF.
- `paginas.csv` — a lista de páginas com endereço, página-mãe, título e descrição para o Google.
- `llms.txt` e `robots.txt` — para o Google e as IAs.

## Passo a passo

### 1. Pôr a pasta `ts` no servidor (uma vez)
No painel do alojamento (cPanel, Plesk ou o gestor de ficheiros do teu alojamento), abre a pasta
`public_html` (a mesma onde estão `wp-admin` e `wp-content`) e carrega lá dentro a pasta `ts` inteira.
Confirma abrindo `https://taniasilveira.pt/ts/site.css` no browser: tem de aparecer texto.
Carrega também `llms.txt` e `robots.txt` para a mesma pasta `public_html`.

### 2. Importar os modelos
WordPress → **Modelos → Modelos guardados → Importar modelos** → escolhe os ficheiros da pasta `templates`
(podes importar um a um, ou pôr todos num .zip e importar de uma vez).

### 3. Criar as páginas
Para cada linha da tabela abaixo:
1. **Páginas → Adicionar nova**. Título = coluna "Página". Em "Ligação permanente" mete o slug do endereço.
   Se tiver página-mãe, escolhe-a em "Atributos da página → Superior".
2. **Editar com Elementor** → ícone da pasta (Adicionar modelo) → **Os meus modelos** → **Inserir** o modelo da página.
3. Nas definições da página (roda dentada, em baixo à esquerda) → **Layout da página: Elementor Canvas**.
   O modelo já traz isto, mas confirma: é o que esconde o cabeçalho e o rodapé do tema.
4. **Publicar**.

| # | Página | Endereço | Página-mãe | Modelo |
|---|---|---|---|---|
{tabela}

Depois: **Definições → Leitura → A página inicial apresenta: uma página estática → Início.**

### 4. Títulos e descrições para o Google
O WordPress não tem estes campos sem um plugin. Instala o **Rank Math** (grátis) e, em cada página,
copia o "titulo_seo" e a "descricao_seo" do ficheiro `paginas.csv`.
Os dados estruturados (o que o Google e as IAs leem sobre ti e os serviços) já vão dentro de cada modelo.

### 5. Formulários e emails
Todos os formulários enviam para **{EMAIL}** através do FormSubmit (grátis, sem conta).
Na **primeira** mensagem enviada pelo site chega a {EMAIL} um email do FormSubmit a pedir confirmação:
carrega em "Activate". A partir daí chegam todos.
Formulários: contacto, empresas, palestras, candidatura ao Diagnóstico, candidatura ao Método FIBRA,
marcação da Tafetá 360, guia grátis e autodiagnóstico.

A agenda da Tafetá funciona como pedido de marcação (dia e hora chegam ao email e confirmas tu).
A versão automática com Google Meet e email de confirmação de {EMAIL} precisa de Netlify — ver o repositório.

### 6. Endereços antigos
Instala o plugin **Redirection** e cria:
- `/2026/03/13/taniasilveira-pt/` → `/`
- `/author/admin/` → `/sobre/`
- `/category/uncategorized/` → `/guias/`

Apaga o post antigo "TâniaSilveira.pt" e a página antiga da lista de fornecedores (o endereço
`/lista-estrategica-de-fornecedores/` passa a ser a página nova).

## Para mudar textos mais tarde
Os textos estão dentro do bloco HTML de cada página. Para mudanças pequenas, edita no Elementor.
Para mudanças grandes, pede à Claude: altera o site no repositório e gera um pacote novo.
"""
open(os.path.join(OUT, "LEIA-ME.md"), "w", encoding="utf-8").write(leia)

# zip
zp = os.path.join(BASE, "..", "elementor-taniasilveira.zip")
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        for f in files:
            full = os.path.join(root, f)
            z.write(full, os.path.relpath(full, OUT))
print(len(rows), "páginas ·", zp, os.path.getsize(zp) // 1024, "KB")
