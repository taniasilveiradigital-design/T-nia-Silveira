#!/usr/bin/env python3
"""Gera um HTML autónomo por página (CSS, JS, fotos e vídeos dentro do próprio ficheiro),
para colar num único widget HTML do Elementor, sem carregar ficheiros para o servidor.
Correr depois de exportar_elementor.py:  python3 site-src/exportar_autonomo.py [pagina ...]
"""
import os, re, sys, base64, glob

BASE = os.path.dirname(os.path.abspath(__file__))
EL = os.path.join(BASE, "..", "elementor")
TS = os.path.join(EL, "ts")
OUT = os.path.join(BASE, "..", "colar-no-elementor")
os.makedirs(OUT, exist_ok=True)

MIME = {".webp": "image/webp", ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".mp4": "video/mp4"}
def data_uri(rel):
    p = os.path.join(TS, rel)
    ext = os.path.splitext(p)[1]
    return f"data:{MIME[ext]};base64," + base64.b64encode(open(p, "rb").read()).decode()

css = open(os.path.join(TS, "site.css"), encoding="utf-8").read()
# Elementor: tirar margens/limites do contentor e esconder cabeçalho e rodapé do tema Neve
css += """
.e-con:has(#ts),.e-con-inner:has(#ts),.elementor-section:has(#ts),.elementor-container:has(#ts),.elementor-column:has(#ts),.elementor-widget-wrap:has(#ts),.elementor-element:has(#ts),.elementor-widget-container:has(#ts){max-width:none!important;width:100%!important;padding:0!important;margin:0!important;--padding-top:0px;--padding-right:0px;--padding-bottom:0px;--padding-left:0px;--container-max-width:100%;--content-width:100%;--gap:0px}
body:has(#ts) header.header,body:has(#ts) .header-main,body:has(#ts) footer.site-footer,body:has(#ts) .nv-page-title-wrap,body:has(#ts) .nv-page-title{display:none!important}
body:has(#ts)::before,body:has(#ts)::after{display:none!important;content:none!important}
body:has(#ts){background:#faf6f1!important;color:#2b1c16}
#ts .mast{z-index:1001!important}
body:has(#ts) .neve-main,body:has(#ts) .container,body:has(#ts) .single-page-container{max-width:none!important;padding:0!important;margin:0!important;width:100%!important}
"""
js = "".join(open(os.path.join(TS, f), encoding="utf-8").read() + "\n" for f in ("site.js", "ferramentas.js", "agenda.js", "candidatura.js"))

pages = sys.argv[1:] or [os.path.splitext(os.path.basename(f))[0] for f in sorted(glob.glob(os.path.join(EL, "html-para-colar", "*.html")))]
for name in pages:
    h = open(os.path.join(EL, "html-para-colar", name + ".html"), encoding="utf-8").read()
    h = re.sub(r'<link rel="stylesheet" href="/ts/site\.css">', "<style>" + css + "</style>", h)
    h = re.sub(r'<script src="/ts/[a-z]+\.js" defer></script>', "", h)
    # imagens: uma só versão leve, dentro do ficheiro
    h = re.sub(r'<source type="image/webp" srcset="[^"]*" sizes="[^"]*">', "", h)
    def img(m):
        src = m.group(1)
        small = re.sub(r"\.jpg$", "-600.webp", src) if src.endswith(".jpg") and os.path.exists(os.path.join(TS, src.replace("/ts/", "").replace(".jpg", "-600.webp"))) else src
        return 'src="' + data_uri(small.replace("/ts/", "")) + '"'
    h = re.sub(r'src="(/ts/img/[^"]+)"', img, h)
    h = re.sub(r'<source src="/ts/video/[^"]+\.webm" type="video/webm">', "", h)
    h = re.sub(r'src="/ts/video/([a-z0-9]+)\.mp4"', lambda m: 'src="' + "data:video/mp4;base64," + base64.b64encode(open(os.path.join(BASE, "video-leve", m.group(1) + ".mp4"), "rb").read()).decode() + '"', h)
    h = re.sub(r'(src|poster)="(/ts/(?:video|img)/[^"]+)"', lambda m: f'{m.group(1)}="{data_uri(m.group(2).replace("/ts/", ""))}"', h)
    h = h.replace('href="/ts/', 'href="https://taniasilveira.pt/ts/')
    h += "<script>" + js + "</script>"
    out = os.path.join(OUT, name + ".html")
    open(out, "w", encoding="utf-8").write(h)
    print(name, round(len(h) / 1024), "KB")
