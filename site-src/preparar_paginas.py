# Copia as páginas de colar-por-partes para paginas-html, com as ligações prontas para o WordPress.
# No WordPress todas as páginas ficam ao primeiro nível (sem página-mãe), por isso
# os endereços com subpastas passam a endereços simples.
import os, re, shutil, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "colar-por-partes")
OUT = os.path.join(ROOT, "paginas-html")

PDF_WP = "https://taniasilveira.pt/wp-content/uploads/2026/12/guia-10-perguntas-antes-de-produzir.pdf"

LIGACOES = [
    ("/metodo-fibra/candidatura/", "/candidatura/"),
    ("/diagnostico-alinhavar/candidatura/", "/candidatura-2/"),
    ("/contacto/", "/ontati/"),
    ("/guia-10-perguntas/", "/guia-gratis/"),
    ("/guias/como-calcular-preco-e-margem-de-uma-peca-de-roupa/", "/como-calcular-preco-e-margem-de-uma-peca-de-roupa/"),
    ("/guias/como-escolher-fornecedor-textil-em-portugal/", "/como-escolher-fornecedor-textil-em-portugal/"),
    ("/guias/revenda-ou-marca-propria/", "/revenda-ou-marca-propria/"),
    ("https://taniasilveira.pt/ts/guia-10-perguntas-antes-de-produzir.pdf", PDF_WP),
    ("/ts/guia-10-perguntas-antes-de-produzir.pdf", PDF_WP),
]

# (pasta, ficheiro, título da página no WordPress, endereço)
PAGINAS = [
    ("01 - Início", "inicio", "Início", "/"),
    ("02 - Marcas de moda", "marcas-de-moda", "Marcas de moda", "/marcas-de-moda/"),
    ("03 - Empresas", "empresas", "Empresas", "/empresas/"),
    ("17 - Serviços", "servicos", "Serviços", "/servicos/"),
    ("04 - Método FIBRA", "metodo-fibra", "Método FIBRA", "/metodo-fibra/"),
    ("05 - Candidatura FIBRA", "candidatura-metodo-fibra", "Candidatura Método FIBRA", "/candidatura/"),
    ("06 - Diagnóstico Alinhavar", "diagnostico-alinhavar", "Diagnóstico Alinhavar", "/diagnostico-alinhavar/"),
    ("07 - Candidatura Diagnóstico", "candidatura-diagnostico", "Candidatura Alinhavar", "/candidatura-2/"),
    ("08 - Consultoria Tafetá 360", "consultoria-tafeta-360", "Consultoria Tafetá 360", "/consultoria-tafeta-360/"),
    ("09 - Palestras", "palestras", "Palestras", "/palestras/"),
    ("10 - Sobre", "sobre", "Sobre", "/sobre/"),
    ("11 - Contacto", "contacto", "Contacto", "/ontati/"),
    ("18 - Blog", "blog", "Blog", "/blog/"),
    ("12 - Ferramentas", "ferramentas", "Ferramentas", "/ferramentas/"),
    ("13 - Calculadora de margem", "calculadora-de-margem", "Calculadora de margem", "/calculadora-de-margem/"),
    ("14 - Autodiagnóstico", "autodiagnostico", "Autodiagnóstico", "/autodiagnostico/"),
    ("15 - Guia grátis", "guia-10-perguntas", "Guia grátis", "/guia-gratis/"),
    ("16 - Lista de Fornecedores", "lista-estrategica-de-fornecedores", "Lista de Fornecedores", "/lista-estrategica-de-fornecedores/"),
    ("19 - Guias", "guias", "Guias", "/guias/"),
    ("20 - Guia: preço e margem", "como-calcular-preco-e-margem-de-uma-peca-de-roupa", "Como calcular preço e margem", "/como-calcular-preco-e-margem-de-uma-peca-de-roupa/"),
    ("21 - Guia: fornecedor têxtil", "como-escolher-fornecedor-textil-em-portugal", "Como escolher fornecedor têxtil", "/como-escolher-fornecedor-textil-em-portugal/"),
    ("22 - Guia: revenda ou marca própria", "revenda-ou-marca-propria", "Revenda ou marca própria", "/revenda-ou-marca-propria/"),
    ("23 - Perguntas frequentes", "perguntas-frequentes", "Perguntas frequentes", "/perguntas-frequentes/"),
    ("24 - Política de privacidade", "politica-de-privacidade", "Política de privacidade", "/politica-de-privacidade/"),
    ("25 - Política de cookies", "politica-de-cookies", "Política de cookies", "/politica-de-cookies/"),
    ("26 - Termos e condições", "termos-e-condicoes", "Termos e condições", "/termos-e-condicoes/"),
    ("27 - Informação legal", "informacao-legal", "Informação legal", "/informacao-legal/"),
    ("28 - Obrigada", "obrigada", "Obrigada", "/obrigada/"),
]

def fix(t):
    for a, b in LIGACOES:
        t = t.replace(a, b)
    return t

# limpar páginas antigas (fica o que não vem de colar-por-partes)
manter = {"guia-10-perguntas-antes-de-produzir.pdf", "estilo-artigos-wordpress.css", "fim-de-artigo-wordpress.html", "nova-estrutura.html"}
for f in os.listdir(OUT):
    fp = os.path.join(OUT, f)
    if f not in manter:
        os.remove(fp)
    elif f.endswith(".html"):
        open(fp, "w", encoding="utf-8").write(fix(open(fp, encoding="utf-8").read()))

lista = ["PÁGINAS DO SITE — título, endereço (slug) e ficheiro a colar", "",
         "Todas as páginas ficam sem página-mãe. No WordPress, o endereço é o campo 'Slug' (ou 'Ligação permanente').", ""]
n = 0
for pasta, nome, titulo, url in PAGINAS:
    partes = sorted(f for f in os.listdir(os.path.join(SRC, pasta)) if f.startswith("parte"))
    ficheiros = []
    for k, parte in enumerate(partes, 1):
        t = fix(open(os.path.join(SRC, pasta, parte), encoding="utf-8").read())
        fn = f"{nome}.html" if len(partes) == 1 else f"{nome}-bloco-{k}-de-{len(partes)}.html"
        open(os.path.join(OUT, fn), "w", encoding="utf-8").write(t)
        ficheiros.append(fn)
    n += 1
    slug = url.strip("/") or "(página inicial)"
    lista.append(f"{n:02d}. {titulo}\n    endereço: {slug}\n    colar: {', '.join(ficheiros)}\n")
shutil.copy(os.path.join(ROOT, "site", "assets", "guia-10-perguntas-antes-de-produzir.pdf"), OUT)
open(os.path.join(OUT, "00-LISTA-DE-PAGINAS.txt"), "w", encoding="utf-8").write("\n".join(lista))

z = os.path.join(ROOT, "paginas-atualizadas.zip")
if os.path.exists(z):
    os.remove(z)
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(os.listdir(OUT)):
        zf.write(os.path.join(OUT, f), f)
print(n, "páginas")
