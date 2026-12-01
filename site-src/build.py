#!/usr/bin/env python3
"""Gera o site taniasilveira.pt em ../site. Correr: python3 site-src/build.py"""
import json, os, html, datetime, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")
SITE = "https://taniasilveira.pt"
HOJE = "2026-11-20"

# ---------- dados que a Tânia pode mudar num só sítio ----------
ANOS = "10"  # anos de experiência no têxtil
LINKS = {
    "diagnostico": "/diagnostico-alinhavar/candidatura/",
    "fibra": "/metodo-fibra/candidatura/",
    "tafeta": "https://calendar.app.google/B5q9q8hBqUVsdThx7",
    "lista_revenda": "https://checkout.salespark.io/11FRP51MWJH0IFW/",
    "lista_zero": "https://checkout.salespark.io/1577ZC1MWEXNZ71/",
    "lista_combo": "https://checkout.salespark.io/11FRP51MWJH6557/?offer=mwjh6564",
    "instagram": "https://www.instagram.com/taniasilveira.pt/",
    "linkedin": "https://www.linkedin.com/in/t%C3%A2nia-silveira-229848295",
}
# Mensagens reais de clientes (WhatsApp), com nomes ocultados.
# Formato: ("frase da cliente", "quem", "contexto"). Lista vazia = secção escondida.
FEEDBACKS = [
    # [[...]] = frase sublinhada no cartão
    ("Tânia, o teu Método FIBRA ficou-me na cabeça: [[estrutura, margem e estratégia]].", "Cliente", "WhatsApp"),
    ("Quero ter o compromisso de, [[de 15 em 15 dias, reunir contigo]].", "Cliente", "WhatsApp"),
    ("[[Já temos data para gravação na RTP.]]", "Cliente em acompanhamento", "WhatsApp"),
    ("Aquela feira que supostamente tinha as inscrições fechadas: [[afinal fomos aceites]].", "Cliente do Método FIBRA", "WhatsApp"),
    ("Ontem candidatei-me ao mercado e recebi o email agora. [[Fomos aceites.]] Para dia 30 e 31 de maio.", "Cliente em acompanhamento", "WhatsApp"),
    ("Adorei todos, mas o primeiro está espetacular. [[Encheu o coração.]]", "Cliente", "Logótipo da marca"),
    ("O conteúdo está a ser produzido [[a todo o vapor]]. Tanto vídeos como fotografias.", "Cliente em acompanhamento", "WhatsApp"),
    ("Hoje já adiantei e [[cortei tudo]]. No domingo coso.", "Cliente em acompanhamento", "WhatsApp"),
]

# Casos reais, do arquivo "Histórias de Clientes" da Tânia
CASOS = [
    ("Rebranding", "Rebranding em cinco dias",
     "A fundadora entrou para mudar a imagem. Em cinco dias o posicionamento ficou ajustado, a identidade clara e uma peça foi pensada de raiz.",
     "Não foi velocidade. Foi clareza."),
    ("Marca do zero", "Da ideia à primeira coleção",
     "Queria criar uma marca e não sabia por onde começar. Acompanhei o pensamento inicial, a estrutura e as decisões até à primeira coleção. Hoje caminha sozinha.",
     "Não dei ideias soltas. Dei método."),
    ("Revenda", "Do medo à revenda",
     "Chegou insegura, sem saber se o negócio tinha pernas. Com estrutura e direção, organizou o processo e hoje revende com confiança.",
     "O crescimento foi interno antes de ser externo."),
    ("Viabilidade", "O pedido certo atrás do pedido errado",
     "Muitos seguidores e investimento forte em comunicação. Parecia um problema de vendas. A pergunta real era se as peças podiam ser produzidas em Portugal.",
     "Alcance nunca substitui estrutura."),
]

WHATSAPP = "351936582165"
GUIA_PDF = "/assets/guia-10-perguntas-antes-de-produzir.pdf"

# Agenda (Cal.com). Quando a conta estiver criada com contacto@taniasilveira.pt,
# põe aqui o link do evento, ex.: "taniasilveira/tafeta-360". Vazio = usa o link do Google.
CAL = {"tafeta": ""}
EMAIL_AGENDA = "contacto@taniasilveira.pt"
# Vazio = os pedidos chegam por formulário e confirmas tu. "/.netlify/functions" = automático com o Google.
AGENDA_API = ""

# Pagamento do Método FIBRA, tal como aparece na candidatura. CONFIRMAR valores.
FIBRA_PAGAMENTO = ["6 prestações de 350 € por mês", "2.000 € a pronto"]

CLIENTES = ["Nicau Couture", "ROMEO", "Little Lefkot", "Traços D'Amor", "Henza Estúdio Costura", "Belloria", "Hosmos.co", "S.Carvalho", "AudioSync"]
OG = SITE + "/assets/img/og.jpg"
FOTO = SITE + "/assets/img/tania-silveira-fita-metrica.jpg"

e = html.escape

def casos_html():
    return '<div class="cases">' + "".join(
        f'<article class="case rise"><span class="tag">{e(t)}</span><h3>{e(h)}</h3><p>{e(d)}</p><p class="lesson">{e(l)}</p></article>'
        for t, h, d, l in CASOS) + '</div>'

def feedbacks_html():
    if not FEEDBACKS:
        return ""
    def card(q, n, m):
        q = re.sub(r"\[\[(.+?)\]\]", r"<mark>\1</mark>", e(q))
        ini = "".join(w[0] for w in n.split()[:2]).upper()
        return f'<figure class="cmt"><figcaption><span class="av">{ini}</span><b>{e(n)}</b><em>{e(m)}</em></figcaption><blockquote>{q}</blockquote></figure>'
    half = (len(FEEDBACKS) + 1) // 2
    rows = []
    for k, part in enumerate([FEEDBACKS[:half], FEEDBACKS[half:]]):
        cs = "".join(card(*f) for f in part)
        rows.append(f'<div class="cmt-row{" rev" if k else ""}"><div class="cmt-track">{cs}<span class="cmt-dup" aria-hidden="true">{cs}</span></div></div>')
    return f'''<section class="alt cmts"><div class="wrap"><div class="head" style="text-align:center;margin:0 auto clamp(30px,4vw,50px)"><span class="eyebrow">Mensagens reais de clientes</span><h2>Quem aplicou, <em>avançou.</em></h2><p class="lead" style="margin:0 auto">Feiras, mercados, televisão. Contado pelas próprias clientes, no WhatsApp. Os nomes ficam de fora, por respeito.</p></div></div>{"".join(rows)}</section>'''

def guia_form(fid):
    return f'''<form class="gform" name="guia" method="POST" data-netlify="true" netlify-honeypot="bot-field" data-guia>
<input type="hidden" name="form-name" value="guia"><input type="hidden" name="origem" value="{fid}">
<p class="hp"><label>Não preencher <input name="bot-field"></label></p>
<div class="grow"><label for="g-nome-{fid}">Nome<input id="g-nome-{fid}" name="nome" required autocomplete="name"></label>
<label for="g-email-{fid}">Email<input id="g-email-{fid}" name="email" type="email" required autocomplete="email"></label></div>
<label class="chk"><input type="checkbox" name="consentimento" value="sim" required><span>Aceito receber o guia e emails da Tânia Silveira. Posso sair quando quiser. <a href="/politica-de-privacidade/">Privacidade</a>.</span></label>
<button class="btn" type="submit">Quero o guia</button>
<p class="gok" hidden>Pronto. <a class="link" href="{GUIA_PDF}" target="_blank" rel="noopener">Descarregar o guia (PDF)</a></p>
</form>'''

def marquee_html():
    row = "".join(f'<span>{e(c)}</span><i aria-hidden="true">🧵</i>' for c in CLIENTES)
    return ('<section class="mq" aria-label="Marcas com quem já trabalhei"><p class="mq-t">Marcas com quem já trabalhei</p>'
            f'<div class="mq-track"><div class="mq-row">{row}</div><div class="mq-row" aria-hidden="true">{row}</div></div></section>')

def agenda_html(key, titulo, duracao, fallback):
    cfg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "netlify", "functions", "_agenda.json"), encoding="utf-8"))
    api = AGENDA_API
    widget = f"""<div class="bk" data-agenda="{key}" data-api="{api}" data-email="{EMAIL_AGENDA}">
<ol class="bk-prog" aria-hidden="true"><li class="on">Dia</li><li>Hora</li><li>Dados</li><li>Feito</li></ol>
<div class="bk-step"><div class="bk-top"><button type="button" class="bk-prev" aria-label="Mês anterior">‹</button><b class="bk-mes"></b><button type="button" class="bk-next" aria-label="Mês seguinte">›</button></div>
<div class="bk-grid"></div><p class="bk-tz">Horas de Lisboa · marcação com 2 semanas de antecedência · os dias a escuro têm horas livres</p></div>
<div class="bk-step" hidden><button type="button" class="bk-back" data-back="0">‹ Mudar o dia</button><p class="bk-lbl">Escolhe a hora</p><b class="bk-dia"></b><div class="bk-hs"></div></div>
<div class="bk-step" hidden><button type="button" class="bk-back" data-back="1">‹ Mudar a hora</button><p class="bk-lbl">A tua marcação</p><b class="bk-res"></b>
<form class="bk-form" name="marcacao" method="POST" data-netlify="true" netlify-honeypot="bot-field">
<input type="hidden" name="form-name" value="marcacao"><input type="hidden" name="evento" value="{key}"><input type="hidden" name="data"><input type="hidden" name="hora"><input type="hidden" name="quando">
<p class="hp"><label>Não preencher <input name="bot-field"></label></p>
<label for="bk-nome-{key}">Nome<input id="bk-nome-{key}" name="nome" required autocomplete="name"></label>
<label for="bk-email-{key}">Email<input id="bk-email-{key}" name="email" type="email" required autocomplete="email"></label>
<label for="bk-marca-{key}">Marca (nome ou Instagram)<input id="bk-marca-{key}" name="marca"></label>
<label for="bk-msg-{key}">O que queres trabalhar na sessão?<textarea id="bk-msg-{key}" name="mensagem" rows="3"></textarea></label>
<label class="chk"><input type="checkbox" name="consentimento" value="sim" required><span>Aceito a <a href="/politica-de-privacidade/">política de privacidade</a>.</span></label>
<button class="btn" type="submit">Confirmar marcação</button><p class="bk-msg" role="status"></p></form></div>
<div class="bk-step bk-done" hidden><span class="bk-ok" aria-hidden="true">✓</span><b>Está marcado.</b><p class="bk-res"></p>
<p>Vais receber a confirmação de <b>{EMAIL_AGENDA}</b> com o link da videochamada. A seguir envio-te o formulário sobre a tua marca. Respondes, eu preparo a consultoria e reunimos.</p></div>
</div>
<script type="application/json" id="agenda-cfg">{json.dumps(cfg, ensure_ascii=False)}</script>"""
    return f"""<section class="agenda" id="agendar"><div class="wrap"><div class="ag">
<div class="ag-info"><span class="eyebrow">Agendar</span><h2>{titulo}</h2>
<ul class="ag-facts"><li><b>Duração</b><span>{duracao}</span></li><li><b>Formato</b><span>Online, por Google Meet</span></li><li><b>Confirmação</b><span>Por email, de {EMAIL_AGENDA}</span></li><li><b>Quando</b><span>Quintas-feiras de manhã, a começar às 10:00, 11:00 ou 12:00</span></li><li><b>Antecedência</b><span>Marcação com pelo menos 2 semanas</span></li></ul>
<div class="ag-prep"><b>Como funciona</b><ol class="ag-steps"><li><b>Marcas</b> o dia e a hora aqui.</li><li><b>Envio-te o formulário</b> sobre a tua marca. Respondes.</li><li><b>Reunimos</b> com a consultoria já preparada a partir das tuas respostas.</li></ol></div>
<p class="ag-mail">Dúvidas? <a href="mailto:{EMAIL_AGENDA}">{EMAIL_AGENDA}</a></p></div>
<div class="ag-right">{widget}</div>
</div></div></section>"""

GUIA_IMG = {"Preço e margem": "tania-silveira-fita-metrica", "Fornecedores e produção": "mostruario-tecidos-ficha-tecnica", "Começar uma marca": "moodboard-colecao-moda"}
GUIA_DATA = "20 de novembro de 2026"
APLICAR = {
    "Preço e margem": ("Margem e preço", "Faz a conta com os números da tua marca e, se a margem não aparecer, revemos juntos o produto e o preço.",
                       [("Calculadora de margem", "/calculadora-de-margem/"), ("Consultoria Tafetá 360", "/consultoria-tafeta-360/")]),
    "Fornecedores e produção": ("Produção e fornecedores", "Começa pelos contactos certos e, se a produção já é parte do problema, estruturamos o negócio à volta dela.",
                       [("Lista de Fornecedores", "/lista-estrategica-de-fornecedores/"), ("Método FIBRA", "/metodo-fibra/")]),
    "Começar uma marca": ("Começar com base", "Responde às 10 perguntas antes de produzir. Se três ou mais ficarem sem resposta, falamos no diagnóstico.",
                       [("Guia grátis", "/guia-10-perguntas/"), ("Diagnóstico Alinhavar", "/diagnostico-alinhavar/")]),
}

def news_form(fid):
    return f"""<form class="nform" name="newsletter" method="POST" data-netlify="true" netlify-honeypot="bot-field" data-news>
<input type="hidden" name="form-name" value="newsletter"><input type="hidden" name="origem" value="{fid}">
<p class="hp"><label>Não preencher <input name="bot-field"></label></p>
<label for="n-nome-{fid}">Nome<input id="n-nome-{fid}" name="nome" required autocomplete="name"></label>
<label for="n-email-{fid}">Email<input id="n-email-{fid}" name="email" type="email" required autocomplete="email"></label>
<label class="chk"><input type="checkbox" name="consentimento" value="sim" required><span>Quero receber os textos da Tânia por email. Posso cancelar a qualquer momento.</span></label>
<button class="btn" type="submit">Subscrever</button>
<p class="nok" hidden>Feito. O próximo texto chega ao teu email.</p></form>"""

def artigo_fim(tag, atual=""):
    t, txt, links = APLICAR.get(tag, APLICAR["Começar uma marca"])
    return f"""<div class="art-next" id="ler-a-seguir"><h2 class="art-h">O que ler a seguir</h2><p>Aprofunda estas decisões com outros exemplos e critérios práticos.</p>__LER__{atual}</div>
<div class="art-apply"><h2 class="art-h">Aplicar este conhecimento</h2><h3>{e(t)}</h3><p>{e(txt)}</p>
<div class="btns">{"".join(f'<a class="btn" href="{h}">{e(n)}</a>' for n, h in links)}</div></div>"""

def news_band(fid):
    return f"""<section class="alt news"><div class="wrap split top">
<div><span class="eyebrow">Newsletter</span><h2>Recebe os meus textos <em>sobre moda e têxtil.</em></h2>
<p>Notas do chão de fábrica por email: margem, produto, fornecedores e decisão. Sem ruído, quando há alguma coisa que vale a pena dizer.</p></div>
<div class="nbox">{news_form(fid)}</div></div></section>
<section class="next-big"><div class="wrap"><span class="eyebrow">O próximo passo</span>
<a href="/diagnostico-alinhavar/candidatura/">Pede o diagnóstico <span aria-hidden="true">↗</span></a>
<a href="/metodo-fibra/">Conhece o Método FIBRA <span aria-hidden="true">↗</span></a></div></section>"""

def pic(name, alt, h=1650, lazy=True, sizes="(max-width:860px) 90vw, 40vw"):
    return (f'<picture><source type="image/webp" srcset="/assets/img/{name}-600.webp 600w, /assets/img/{name}-1100.webp 1100w" sizes="{sizes}">'
            f'<img src="/assets/img/{name}.jpg" width="1100" height="{h}" alt="{alt}"' + (' loading="lazy"' if lazy else ' fetchpriority="high"') + '></picture>')
PAGES = []  # (path, prioridade)

PERSON = {
    "@type": "Person", "@id": SITE + "/#tania",
    "name": "Tânia Silveira",
    "jobTitle": "Estrategista de marcas de moda e empresas têxteis",
    "description": f"Estrategista de produto e estrutura para marcas de moda, com {ANOS} anos de experiência na indústria têxtil: chão de fábrica, produção, planeamento, produto e gestão comercial.",
    "image": FOTO, "url": SITE + "/sobre/",
    "homeLocation": {"@type": "Place", "name": "Guimarães, Portugal"},
    "birthPlace": {"@type": "Place", "name": "Chaves, Portugal"},
    "knowsAbout": ["estratégia de marcas de moda", "indústria têxtil", "desenvolvimento de produto de moda",
                   "margem e preço de coleção", "estrutura de coleção", "fornecedores têxteis em Portugal",
                   "produção de vestuário", "posicionamento de marca de moda"],
    "knowsLanguage": ["pt-PT"],
    "sameAs": [LINKS["instagram"], LINKS["linkedin"]],
    "worksFor": {"@id": SITE + "/#negocio"},
}
BUSINESS = {
    "@type": "ProfessionalService", "@id": SITE + "/#negocio",
    "name": "Tânia Silveira — Estratégia para marcas de moda",
    "url": SITE + "/", "image": FOTO, "logo": SITE + "/assets/img/icon-512.png",
    "description": "Estratégia, estrutura de produto e margem para marcas de moda e empresas têxteis em Portugal. Diagnóstico Alinhavar, Método FIBRA, Consultoria Tafetá 360 e consultoria para empresas têxteis.",
    "founder": {"@id": SITE + "/#tania"},
    "address": {"@type": "PostalAddress", "addressLocality": "Guimarães", "addressRegion": "Braga", "addressCountry": "PT"},
    "areaServed": [{"@type": "Country", "name": "Portugal"}, {"@type": "Place", "name": "Online"}],
    "availableLanguage": "pt-PT",
    "sameAs": [LINKS["instagram"], LINKS["linkedin"]],
}

# ---------- moldura ----------
class _Thread:
    n = 0
    def __format__(self, spec):
        _Thread.n += 1
        i = f"sw{_Thread.n}"
        d = "M0 12 C 150 2, 300 22, 450 12 S 750 2, 900 12 S 1100 22, 1200 12"
        return (f'<svg class="thread sew" viewBox="0 0 1200 24" preserveAspectRatio="none" aria-hidden="true">'
                f'<defs><mask id="{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="1200" height="24"><path class="reveal" d="{d}" pathLength="1" fill="none" stroke="#fff" stroke-width="6"/></mask></defs>'
                f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="7 6" mask="url(#{i})"/></svg>')
THREAD = _Thread()

NAV = [("/marcas-de-moda/", "Marcas de moda"), ("/empresas/", "Empresas"), ("/servicos/", "Serviços"), ("/ferramentas/", "Ferramentas"), ("/blog/", "Blog"), ("/sobre/", "Sobre")]
SERVICOS_MENU = [("/diagnostico-alinhavar/", "Diagnóstico Alinhavar", "Perceber o que trava"), ("/consultoria-tafeta-360/", "Consultoria Tafetá 360", "Afinar o que existe"),
                 ("/metodo-fibra/", "Método FIBRA", "Estruturar o negócio"), ("/empresas/", "Consultoria para empresas", "Crescer com estrutura"),
                 ("/palestras/", "Palestras e formação", "Para eventos e equipas"), ("/lista-estrategica-de-fornecedores/", "Lista de Fornecedores", "Contactos do setor")]
def nav_html(path):
    out = []
    for h, t in NAV:
        cur = " aria-current=page" if path.startswith(h) or (h == "/servicos/" and any(path.startswith(x) for x, _, _ in SERVICOS_MENU if x != "/empresas/")) else ""
        if h == "/servicos/":
            sub = "".join(f'<a href="{x}"><b>{n}</b><span>{d}</span></a>' for x, n, d in SERVICOS_MENU)
            out.append(f'<div class="dd"><a href="{h}"{cur} class="dd-t">{t}<span aria-hidden="true">▾</span></a><div class="dd-m">{sub}</div></div>')
        else:
            out.append(f'<a href="{h}"{cur}>{t}</a>')
    return "".join(out)

def head(path, title, desc, schema, kind="website", noindex=False):
    url = SITE + path
    graph = {"@context": "https://schema.org", "@graph": schema}
    return f"""<!doctype html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
{'<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'}
<meta name="author" content="Tânia Silveira">
<meta property="og:type" content="{kind}">
<meta property="og:locale" content="pt_PT">
<meta property="og:site_name" content="Tânia Silveira">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{OG}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#faf6f1">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/img/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400;1,500&family=Raleway:wght@400;500;600&family=Dr+Sugiyama&display=swap">
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#conteudo">Saltar para o conteúdo</a>
<header class="mast"><div class="wrap">
<a class="brand" href="/" aria-label="Tânia Silveira, página inicial">Tânia Silveira<small>Estratégia para moda e têxtil</small></a>
<button class="burger" id="burger" aria-label="Abrir menu" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button>
<nav class="nav" id="nav" aria-label="Principal">
{nav_html(path)}
<a class="btn" href="/diagnostico-alinhavar/">Pedir diagnóstico</a>
</nav></div><div id="sew-progress" aria-hidden="true"></div></header>
<main id="conteudo">
"""

FOOT = f"""</main>
<footer class="foot fv2"><div class="wrap">
<div class="fv2-row">
<div><a class="fv2-logo" href="/">Tânia Silveira</a><span class="fv2-script">estratégia para moda e têxtil</span></div>
<p class="f-icons fv2-icons"><a href="mailto:contacto@taniasilveira.pt" aria-label="Email: contacto@taniasilveira.pt" title="contacto@taniasilveira.pt"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M3 5.5h18v13H3z"/><path fill="none" stroke="currentColor" stroke-width="1.6" d="m3.5 6 8.5 7 8.5-7"/></svg></a><a href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener" aria-label="WhatsApp" title="WhatsApp"><svg viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="M16 3C9 3 3.3 8.6 3.3 15.6c0 2.4.7 4.7 1.9 6.7L3 29l6.9-2.1c1.9 1 4 1.6 6.1 1.6 7 0 12.7-5.7 12.7-12.7S23 3 16 3zm0 23.2c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4.1 1.2 1.2-4-.3-.4a10.4 10.4 0 1 1 9 4.9zm5.7-7.8c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7.1a8.5 8.5 0 0 1-4.2-3.7c-.3-.5.3-.5.9-1.6.1-.2 0-.4 0-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4s-1.2 1.1-1.2 2.7 1.2 3.2 1.4 3.4 2.4 3.6 5.7 5c2.1.9 2.9 1 4 .8.6-.1 1.9-.8 2.2-1.5s.3-1.4.2-1.5-.3-.2-.6-.3z"/></svg></a><a href="{LINKS['instagram']}" rel="me noopener" target="_blank" aria-label="Instagram" title="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="17.3" cy="6.7" r="1.1" fill="currentColor"/></svg></a><a href="{LINKS['linkedin']}" rel="me noopener" target="_blank" aria-label="LinkedIn" title="LinkedIn"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4V21H3zM9.5 9.5h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.1c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4z"/></svg></a></p>
</div>
<div class="fv2-base"><span>© 2026 Tânia Silveira | Todos os direitos reservados</span><nav class="fv2-legal" aria-label="Informação legal"><a href="/politica-de-privacidade/">Privacidade</a> · <a href="/politica-de-cookies/">Cookies</a> · <a href="/termos-e-condicoes/">Termos</a> · <a href="/informacao-legal/">Informação legal</a> · <a href="https://www.livroreclamacoes.pt" target="_blank" rel="noopener">Livro de Reclamações</a></nav></div>
</div></footer>
<script src="/assets/site.js" defer></script>
<script src="/assets/ferramentas.js" defer></script>
<script src="/assets/agenda.js" defer></script>
<script src="/assets/candidatura.js" defer></script>
</body></html>
"""

def crumbs(items):
    """items: [(nome, path)] — devolve html + schema."""
    allitems = [("Início", "/")] + items
    h = '<nav class="crumbs" aria-label="Caminho">' + " / ".join(
        f'<a href="{p}">{e(n)}</a>' if i < len(allitems) - 1 else f"<span>{e(n)}</span>"
        for i, (n, p) in enumerate(allitems)) + "</nav>"
    s = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(allitems)]}
    return h, s

def faq_block(qs):
    h = '<div class="faq">' + "".join(
        f"<details><summary>{e(q)}</summary><div><p>{a}</p></div></details>" for q, a in qs) + "</div>"
    import re
    s = {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in qs]}
    return h, s

def service_schema(path, name, desc, extra=None):
    s = {"@type": "Service", "@id": SITE + path + "#servico", "name": name, "description": desc,
         "provider": {"@id": SITE + "/#tania"}, "areaServed": "PT", "url": SITE + path,
         "serviceType": "Consultoria estratégica para marcas de moda"}
    if extra: s.update(extra)
    return s

def write(path, content, prio="0.8"):
    d = os.path.join(ROOT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    fn = os.path.join(d, "index.html") if path.endswith("/") else os.path.join(ROOT, path.strip("/"))
    content = content.replace('class="steps"', 'class="steps sew"')
    with open(fn, "w", encoding="utf-8") as f:
        f.write(content)
    if prio: PAGES.append((path, prio))

def final_cta(titulo="Antes de mudar tudo, <em>percebe o que está errado.</em>",
              texto="O Diagnóstico Alinhavar identifica onde está o problema real da tua marca e o que tens de fazer primeiro."):
    return f"""<section class="dark final"><div class="wrap">
<span class="eyebrow">Próximo passo</span>
<h2>{titulo}</h2>
<p class="lead">{texto}</p>
<div class="btns"><a class="btn light" href="/diagnostico-alinhavar/">Pedir o Diagnóstico Alinhavar</a></div>
<p class="final-emp">Tens uma empresa têxtil? <a href="/empresas/">Começa por uma consultoria à empresa →</a></p>
</div></section>"""

# =====================================================================
# HOME
# =====================================================================
home_faq = [
    ("O que faz uma estrategista de marcas de moda?",
     "Organiza as decisões que estão por trás da marca: que produto fazer, a que preço, com que margem, para quem e com que fornecedores. Não faço conteúdo nem design. Faço a estrutura que permite à marca crescer sem depender de improviso."),
    ("Por onde começo se não sei o que está a travar a minha marca?",
     "Pelo <a href=\"/diagnostico-alinhavar/\">Diagnóstico Alinhavar</a>. É uma sessão de 30 minutos para identificar o gargalo real: produto, margem, posicionamento ou decisão. A partir daí, sabes se precisas de acompanhamento ou só de afinar."),
    ("Qual a diferença entre o Método FIBRA e a Consultoria Tafetá 360?",
     "O <a href=\"/metodo-fibra/\">Método FIBRA</a> é acompanhamento 1:1 durante 6 meses, para estruturar o negócio por inteiro. A <a href=\"/consultoria-tafeta-360/\">Tafetá 360</a> é uma intervenção pontual: 2 horas de diagnóstico profundo e 1 hora de seguimento ao fim de um mês, para marcas que já funcionam e precisam de afinar."),
    ("Trabalhas só com marcas do Norte de Portugal?",
     "Não. Estou em Guimarães, no centro da indústria têxtil portuguesa, mas trabalho com marcas de todo o país. As sessões são online ou presenciais."),
]
faq_h, faq_s = home_faq_block = faq_block(home_faq)

home = head("/", "Tânia Silveira · Estratégia para marcas de moda e negócios têxteis",
            f"Estrategista de marcas de moda em Portugal. {ANOS} anos de chão de fábrica a pôr estrutura, margem e direção em marcas de moda. Método FIBRA, Consultoria Tafetá 360 e Diagnóstico Alinhavar.",
            [BUSINESS, PERSON, {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Tânia Silveira",
                                "inLanguage": "pt-PT", "publisher": {"@id": SITE + "/#tania"}}, faq_s])
home += f"""
<section class="hero2"><div class="wrap h2grid">
<div class="h2text">
<span class="ref">Ref. TS-2027 &nbsp;·&nbsp; Estratégia para marcas de moda &amp; negócios têxteis</span>
<h1>A tua marca não é ignorada por falta de qualidade. <em>É ignorada por falta de posicionamento.</em></h1>
<p class="lead">Sou a Tânia Silveira. {ANOS} anos no têxtil, do chão de fábrica ao produto. Ponho estrutura, margem e direção em marcas de moda e em empresas têxteis que trabalham muito e crescem pouco.</p>
<div class="btns"><a class="btn light" href="/marcas-de-moda/">Tenho uma marca de moda</a><a class="btn outline-light" href="/empresas/">Tenho uma empresa têxtil</a></div>
</div>
<figure class="h2media">
<div class="ruler" aria-hidden="true"><span>0</span><span>10</span><span>20</span><span>30</span><span>40</span><span>cm</span></div>
<video class="h2video" autoplay muted loop playsinline preload="metadata" poster="/assets/video/resumo-poster.jpg" aria-label="Bastidores: máquina de costura, tesoura, amostras de tecido e cabide de roupa">
<source src="/assets/video/resumo.webm" type="video/webm"><source src="/assets/video/resumo.mp4" type="video/mp4"></video>
<figcaption class="care" aria-label="Etiqueta de composição">
<b>Composição</b>
<span>50% chão de fábrica</span><span>30% estratégia</span><span>20% fibra</span>
<small>Feito em Guimarães · Portugal</small>
<small class="wash">Lavar com critério. Não usar atalhos.</small>
</figcaption>
</figure>
</div>
<div class="wrap h2proof"><div><b>+30</b><span>empreendedoras trocaram o improviso por estratégia</span></div><div><b>{ANOS} anos</b><span>de chão de fábrica</span></div><div><b>Moda e têxtil</b><span>de Guimarães para todo o país, presencial e online</span></div></div>
</section>
{marquee_html()}
{THREAD}
<section class="fork" id="caminhos" data-fase><div class="wrap">
<div class="head" style="text-align:center;margin-left:auto;margin-right:auto"><span class="eyebrow">Dois caminhos</span>
<h2>Com quem <em>trabalho.</em></h2>
<p class="lead" style="margin:0 auto">Marcas de moda e empresas têxteis têm problemas diferentes. A forma de trabalhar também é diferente.</p></div>
<div class="forks">
<div class="fk rise" data-g="marca" role="button" tabindex="0" aria-haspopup="dialog">
<div class="fk-img">{pic("moodboard-colecao-moda", "Moodboards e esboços de coleção", sizes="(max-width:860px) 92vw, 46vw")}</div>
<div class="fk-body"><span class="tag">Caminho 01</span><h3>Tenho uma <em>marca de moda</em></h3>
<p class="who">Lideras a marca e decides tudo, com ou sem equipa.</p>
<ul><li>Começar uma marca com base</li><li>Coleção, preço e margem</li><li>Posicionamento e decisão</li></ul>
<p class="svcs">Diagnóstico Alinhavar · Tafetá 360 · Método FIBRA · Lista de Fornecedores</p>
<span class="btn">Ver as fases da marca</span></div></div>
<div class="fk dark rise" data-g="empresa" role="button" tabindex="0" aria-haspopup="dialog">
<div class="fk-img">{pic("mostruario-tecidos-ficha-tecnica", "Mostruário de tecidos e esboços técnicos", sizes="(max-width:860px) 92vw, 46vw")}</div>
<div class="fk-body"><span class="tag">Caminho 02</span><h3>Tenho uma <em>empresa têxtil</em></h3>
<p class="who">Fábrica, confeção, empresa têxtil ou retalho, com equipa e operação montada.</p>
<ul><li>Produto, custo e preço</li><li>Mercado, clientes e posicionamento</li><li>Processos, decisão e IA</li></ul>
<p class="svcs">Começa sempre por uma consultoria · Depois, um plano à medida</p>
<span class="btn light">Ver as fases da empresa</span></div></div></div>
<div class="fk-modal" hidden role="dialog" aria-modal="true" aria-label="Em que fase estás?"><div class="fk-modal-box"><button type="button" class="fk-close" aria-label="Fechar">×</button>
<div class="fase-grp fk-path" data-g="marca">
<div class="fase fk-fase">
<div class="fase-head"><span class="eyebrow">Marcas de moda · Em que fase estás?</span><h3>O problema muda de forma. <em>A raiz é a mesma.</em></h3><p>Escolhe a tua fase. Eu digo-te por onde começar. Ou <a class="link" href="/autodiagnostico/">faz o autodiagnóstico em 2 minutos</a>.</p></div>
<div class="fase-chips"><button type="button" class="fase-chip" aria-pressed="true" data-i="0"><span>01</span>A ideia</button><button type="button" class="fase-chip" aria-pressed="false" data-i="1"><span>02</span>Vendo pouco</button><button type="button" class="fase-chip" aria-pressed="false" data-i="2"><span>03</span>Quero afinar</button><button type="button" class="fase-chip" aria-pressed="false" data-i="3"><span>04</span>Virei o gargalo</button></div><div class="fase-panel" data-i="0"><span class="fase-n">01</span><div><h3>Tenho a ideia, falta o caminho.</h3><p>Queres criar a marca ou começar a vender e não sabes por onde pegar: fornecedores, quantidades, preço. Começa com base, não com pressa.</p><p class="fase-rec"><b>Por onde começar:</b> Lista de Fornecedores</p><a class="btn" href="/lista-estrategica-de-fornecedores/">Começar certo →</a></div></div><div class="fase-panel" data-i="1" hidden><span class="fase-n">02</span><div><h3>Já vendo, mas fica pouco.</h3><p>Trabalhas o dia inteiro, dependes de descontos e no fim do mês a conta não fecha. O problema está na margem ou no produto. Vamos encontrá-lo.</p><p class="fase-rec"><b>Por onde começar:</b> Diagnóstico Alinhavar</p><a class="btn" href="/diagnostico-alinhavar/">Encontrar o gargalo →</a></div></div><div class="fase-panel" data-i="2" hidden><span class="fase-n">03</span><div><h3>Vendo bem, quero afinar.</h3><p>A base está feita e a marca vende. Falta precisão: produto, margem e estratégia comercial afinados para crescer sem desperdício.</p><p class="fase-rec"><b>Por onde começar:</b> Consultoria Tafetá 360</p><a class="btn" href="/consultoria-tafeta-360/">Afinar com a Tafetá 360 →</a></div></div><div class="fase-panel" data-i="3" hidden><span class="fase-n">04</span><div><h3>Cresci e virei o gargalo.</h3><p>A marca vende, mas depende de ti para tudo. Cresceu e ficou pesada. Precisas de estrutura para escalar sem perder o controlo.</p><p class="fase-rec"><b>Por onde começar:</b> Método FIBRA</p><a class="btn" href="/metodo-fibra/">Estruturar para escalar →</a></div></div>
<p class="fase-more"><a class="link" href="/marcas-de-moda/">Ver tudo para marcas de moda →</a></p>
</div>
<div class="fk-calc split">
<div><span class="eyebrow">Faz a conta agora</span>
<h2>Quanto ganhas, <em>de verdade</em>, em cada peça?</h2>
<p class="lead">Mete o custo e o preço de uma peça tua. A conta faz-se à tua frente, sem IVA, que o IVA não é teu.</p>
<p><a class="link" href="/calculadora-de-margem/">Fazer a conta completa, com portes, taxas e devoluções →</a></p></div>
<form class="mini" id="mini-calc" onsubmit="return false" aria-label="Calculadora rápida de margem">
<div class="mini-in">
<label for="m-custo">Custo da peça<input id="m-custo" type="number" inputmode="decimal" min="0" step="0.5" value="22"><span>€</span></label>
<label for="m-pvp">Preço de venda com IVA<input id="m-pvp" type="number" inputmode="decimal" min="0" step="1" value="69"><span>€</span></label>
<label for="m-desc" class="range">Desconto médio <output id="m-desc-v">10%</output><input id="m-desc" type="range" min="0" max="60" step="5" value="10"></label>
</div>
<div class="mini-out" aria-live="polite">
<div class="dial"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" class="track"/><circle cx="60" cy="60" r="52" class="val" pathLength="1"/></svg><b id="m-pct">0%</b></div>
<p class="m-sub">margem bruta</p>
<p id="m-eur" class="m-eur"></p>
<div id="m-verdict" class="verdict"></div>
</div>
</form>
</div>
</div>
<div class="fase-grp fk-path" data-g="empresa" hidden>
<div class="fase fk-fase">
<div class="fase-head"><span class="eyebrow">Empresas têxteis · Em que ponto está a empresa?</span><h3>Cada empresa trava num sítio diferente. <em>A raiz está na estrutura.</em></h3><p>Escolhe o que mais se parece com a tua empresa. Eu digo-te por onde começamos.</p></div>
<div class="fase-chips"><button type="button" class="fase-chip" aria-pressed="true" data-i="0"><span>01</span>Margem</button><button type="button" class="fase-chip" aria-pressed="false" data-i="1"><span>02</span>Poucos clientes</button><button type="button" class="fase-chip" aria-pressed="false" data-i="2"><span>03</span>Marca própria</button><button type="button" class="fase-chip" aria-pressed="false" data-i="3"><span>04</span>Tudo passa por poucos</button></div><div class="fase-panel" data-i="0"><span class="fase-n">01</span><div><h3>Produzimos muito, a margem não aparece.</h3><p>Fábrica cheia e contas apertadas. O problema costuma estar no custo real, no preço e no mix de produto.</p><p class="fase-rec"><b>Por onde começar:</b> Consultoria de custo, preço e produto</p><a class="btn" href="/empresas/">Ver o trabalho com empresas →</a></div></div><div class="fase-panel" data-i="1" hidden><span class="fase-n">02</span><div><h3>Dependemos de poucos clientes.</h3><p>Dois ou três clientes pesam quase toda a faturação. Se um sai, a empresa treme. É hora de mercado, posicionamento e novos canais.</p><p class="fase-rec"><b>Por onde começar:</b> Consultoria de mercado e posicionamento</p><a class="btn" href="/empresas/">Ver o trabalho com empresas →</a></div></div><div class="fase-panel" data-i="2" hidden><span class="fase-n">03</span><div><h3>Queremos criar marca própria.</h3><p>Sabem produzir. Falta saber o que criar, para quem e a que preço, sem pôr a fábrica em risco.</p><p class="fase-rec"><b>Por onde começar:</b> Do produto à marca, com estrutura</p><a class="btn" href="/empresas/">Ver o trabalho com empresas →</a></div></div><div class="fase-panel" data-i="3" hidden><span class="fase-n">04</span><div><h3>A empresa depende de poucas pessoas.</h3><p>Decisões presas em quem manda, processos na cabeça de cada um e equipa à espera. Precisam de processos, critério e ferramentas, incluindo IA.</p><p class="fase-rec"><b>Por onde começar:</b> Consultoria de processos e decisão</p><a class="btn" href="/empresas/">Ver o trabalho com empresas →</a></div></div>
<p class="fase-more"><a class="link" href="/empresas/">Ver tudo para empresas têxteis →</a></p>
</div>
<div class="fk-calc fk-emp split">
<div><span class="eyebrow">Como trabalho com empresas</span><h2>Fábricas, confeções e empresas têxteis. <em>Começa por uma consultoria.</em></h2>
<p class="lead">Olho para a empresa por dentro, com a experiência de quem trabalhou do lado da produção. A partir daí, apresento um plano à medida.</p>
<a class="btn" href="/contacto/">Falar sobre a minha empresa →</a></div>
<div><ol class="steps">
<li><div><b>Primeiro contacto</b><p>Contas-me o que se passa na empresa.</p></div></li>
<li><div><b>Consultoria</b><p>Produto, operação, equipa, números e decisões.</p></div></li>
<li><div><b>Plano à medida</b><p>Prioridades, formato e investimento.</p></div></li>
<li><div><b>Execução</b><p>Acompanho a implementação, se o plano avançar.</p></div></li>
</ol></div>
</div>
</div>
</div></div>
</div></section>
{THREAD}




<section class="dark manif"><div class="wrap">
<div class="mgrid">
<figure class="mvideo"><video autoplay muted loop playsinline preload="none" poster="/assets/video/v2-poster.jpg" aria-label="Tânia Silveira a escrever no caderno, à secretária">
<source src="/assets/video/v2.webm" type="video/webm"><source src="/assets/video/v2.mp4" type="video/mp4"></video></figure>
<div class="mtext"><span class="eyebrow">Ref. 02 · Manifesto</span>
<h2>Não trabalho com toda a gente. <em>Trabalho com quem quer decidir.</em></h2>
<p>Não vendo atalhos. Não faço o teu Instagram. Não te digo o que queres ouvir.</p>
<p>Entro no teu negócio como entrava numa fábrica: a olhar para o que se faz, quanto custa e porquê. Depois decidimos. Com critério.</p>
<p>Se procuras uma fórmula rápida, não sou eu. Se queres uma marca com estrutura, margem e direção, bora fazer acontecer.</p>
<p class="sig">Tânia Silveira</p></div>
</div>
<div class="pillars">
<div><b>Estrutura antes do crescimento</b><p>Crescer em cima de improviso é só multiplicar o problema.</p></div>
<div><b>Produto antes da comunicação</b><p>Nenhum post salva uma coleção mal pensada.</p></div>
<div><b>Clareza antes da execução</b><p>Primeiro sabes o que decidir. Depois fazes.</p></div>
<div><b>Decisão antes da ação</b><p>Cada peça, cada preço, cada fornecedor com critério.</p></div>
</div></div></section>

<section class="journeys"><div class="wrap">
<div class="head" style="text-align:center;margin:0 auto clamp(30px,4vw,50px)"><span class="eyebrow">Para marcas de moda · Serviços</span><h2>Quatro caminhos. <em>Cada um resolve um problema.</em></h2>
<p class="lead" style="margin:0 auto">Juntos, formam <span class="ring-word">a estrutura completa</span> de uma marca de moda.</p></div>
<div class="jps"><article class="jp" data-j="0" tabindex="0" aria-expanded="false">
<div class="jp-bg">{pic("tania-silveira-amostras-tecido", "", sizes="(max-width:860px) 92vw, 60vw")}</div>
<span class="jp-n">I</span><span class="jp-v">Lista de Fornecedores</span>
<div class="jp-body"><span class="tag">Começar</span><h3>Lista de Fornecedores</h3><p class="jq">Com quem produzo a minha marca?</p><p>Contactos do setor têxtil para revenda e para criar produto próprio, organizados por categoria. O ponto de partida para quem tem a ideia e falta o caminho.</p>
<div class="jp-foot"><span class="jp-price">Desde 49 €</span><a class="btn light" href="/lista-estrategica-de-fornecedores/">Ver a lista</a></div></div></article><article class="jp" data-j="1" tabindex="0" aria-expanded="false">
<div class="jp-bg">{pic("tania-silveira-estrategista-moda", "", sizes="(max-width:860px) 92vw, 60vw")}</div>
<span class="jp-n">II</span><span class="jp-v">Diagnóstico Alinhavar</span>
<div class="jp-body"><span class="tag">Análise · 30 min</span><h3>Diagnóstico Alinhavar</h3><p class="jq">O que está a travar a minha marca?</p><p>Uma sessão para nomear o gargalo real: produto, margem, posicionamento ou decisão. Sais a saber o que decidir primeiro.</p>
<div class="jp-foot"><span class="jp-price">Por candidatura</span><a class="btn light" href="/diagnostico-alinhavar/">Pedir o diagnóstico</a></div></div></article><article class="jp" data-j="2" tabindex="0" aria-expanded="false">
<div class="jp-bg">{pic("mostruario-tecidos-ficha-tecnica", "", sizes="(max-width:860px) 92vw, 60vw")}</div>
<span class="jp-n">III</span><span class="jp-v">Consultoria Tafetá 360</span>
<div class="jp-body"><span class="tag">Consultoria · 2h + 1h</span><h3>Consultoria Tafetá 360</h3><p class="jq">Onde afino para crescer com precisão?</p><p>Para marcas que já vendem. Duas horas para corrigir falhas de produto, margem e estratégia comercial, e uma hora de seguimento ao fim de um mês.</p>
<div class="jp-foot"><span class="jp-price">2 sessões</span><a class="btn light" href="/consultoria-tafeta-360/">Conhecer a Tafetá 360</a></div></div></article><article class="jp on" data-j="3" tabindex="0" aria-expanded="true">
<div class="jp-bg">{pic("moodboard-colecao-moda", "", sizes="(max-width:860px) 92vw, 60vw")}</div>
<span class="jp-n">IV</span><span class="jp-v">Método FIBRA</span>
<div class="jp-body"><span class="tag">Serviço principal · 6 meses</span><h3>Método FIBRA</h3><p class="jq">Como estruturo a marca inteira?</p><p>Doze sessões 1:1 durante seis meses. Mentalidade, produto e digital a funcionar como um só sistema, lado a lado comigo.</p>
<div class="jp-foot"><span class="jp-price">Por candidatura</span><a class="btn light" href="/metodo-fibra/">Conhecer o FIBRA</a></div></div></article></div></div></section>

<section class="dark" id="empresas-home"><div class="wrap split top">
<div><span class="eyebrow">Para empresas têxteis</span><h2>Fábricas, confeções e empresas têxteis. <em>Começa por uma consultoria.</em></h2>
<p class="lead">Olho para a empresa por dentro, com a experiência de quem trabalhou do lado da produção. A partir daí, apresento um plano à medida.</p>
<a class="btn light" href="/empresas/">Ver o trabalho com empresas</a></div>
<div><ol class="steps">
<li><div><b>Primeiro contacto</b><p>Contas-me o que se passa na empresa.</p></div></li>
<li><div><b>Consultoria</b><p>Produto, operação, equipa, números e decisões.</p></div></li>
<li><div><b>Plano à medida</b><p>Prioridades, formato e investimento.</p></div></li>
<li><div><b>Execução</b><p>Acompanho a implementação, se o plano avançar.</p></div></li>
</ol></div>
</div></section>


<section class="alt"><div class="wrap split">
<figure class="portrait" style="max-width:440px">
{pic("tania-silveira-amostras-tecido", "Tânia Silveira a analisar amostras de tecido e esboços de coleção", sizes="(max-width:860px) 90vw, 36vw")}
</figure>
<div><span class="eyebrow">Quem está do outro lado</span>
<h2>Do chão de fábrica <em>à tua marca.</em></h2>
<p>Comecei na indústria têxtil, entre produção, planeamento, produto e fornecedores. Vi de perto como uma peça nasce, quanto custa de facto e onde as marcas perdem dinheiro sem dar por isso.</p>
<p>Hoje uso essa experiência para pôr critério onde existe improviso. Não sou consultora de teoria. Sei o que acontece numa confeção quando a ficha técnica vem mal feita.</p>
<p class="sig">Tânia Silveira</p>
<a class="link" href="/sobre/">Conhecer a minha história →</a></div>
</div></section>

<section><div class="wrap">
<div class="head"><span class="eyebrow">Casos reais</span><h2>O método <em>no terreno.</em></h2>
<p class="lead">Casos reais, contados como aconteceram. Sem números inventados.</p></div>
{casos_html()}
</div></section>
{feedbacks_html()}
<section class="alt" id="guia"><div class="wrap split">
<div class="gcover" aria-hidden="true"><div class="gpaper"><span>Guia grátis · Tânia Silveira</span><b>As 10 perguntas</b><i>antes de produzires uma coleção</i><em>Do chão de fábrica, para a tua marca.</em></div></div>
<div><span class="eyebrow">Guia grátis</span>
<h2>Antes de produzir, <em>responde a isto.</em></h2>
<p class="lead">10 perguntas que separam uma coleção com margem de uma coleção parada no armazém. Cada uma vem de um erro real que vi acontecer.</p>
{guia_form("home")}
</div></div></section>
{THREAD}
<section><div class="wrap">
<div class="head"><span class="eyebrow">Guias</span><h2>Respostas de quem <em>já esteve na fábrica.</em></h2></div>
<div class="cards" id="home-guias">__GUIAS__</div>
</div></section>

<section class="alt"><div class="wrap narrow">
<div class="head"><span class="eyebrow">Perguntas frequentes</span><h2>Antes de <em>avançares.</em></h2></div>
{faq_h}
<p style="margin-top:26px"><a class="link" href="/perguntas-frequentes/">Ver todas as perguntas →</a></p>
</div></section>
{final_cta()}
""" + FOOT

# =====================================================================
# GUIAS (conteúdo para Google e para IA)
# =====================================================================
GUIAS = []

def guia(slug, titulo, h1, desc, tag, resumo, corpo, faqs, tempo):
    path = f"/guias/{slug}/"
    GUIAS.append((path, titulo, desc, tag))
    c_h, c_s = crumbs([("Guias", "/guias/"), (titulo, path)])
    f_h, f_s = faq_block(faqs)
    art = {"@type": "Article", "@id": SITE + path + "#artigo", "headline": titulo, "description": desc,
           "author": {"@id": SITE + "/#tania"}, "publisher": {"@id": SITE + "/#tania"},
           "datePublished": HOJE, "dateModified": HOJE, "inLanguage": "pt-PT",
           "image": OG, "mainEntityOfPage": SITE + path}
    p = head(path, f"{titulo} · Tânia Silveira", desc, [art, c_s, f_s, PERSON], kind="article")
    p += f"""<article>
<header class="page-head"><div class="wrap prose">
{c_h}
<span class="eyebrow">{e(tag)}</span>
<h1 style="font-size:clamp(40px,5.4vw,68px)">{h1}</h1>
<div class="byline"><img src="/assets/img/tania-silveira-avatar.webp" alt="" width="46" height="46"><span>Por <a href="/sobre/">Tânia Silveira</a>, estrategista têxtil · {tempo} min de leitura · Atualizado a 20 nov 2026</span></div>
</div></header>
<div class="wrap prose" style="padding-bottom:80px">
<div class="tldr"><strong>Resposta curta</strong>{resumo}</div>
{corpo}
<h2>Perguntas frequentes</h2>
{f_h}
{artigo_fim(tag, "<!--atual:" + path + "-->")}
</div>
</article>
{news_band("artigo")}
""" + FOOT
    write(path, p, "0.7")

guia("como-calcular-preco-e-margem-de-uma-peca-de-roupa",
     "Como calcular o preço e a margem de uma peça de roupa",
     "Como calcular o preço e a <em>margem</em> de uma peça de roupa",
     "Passo a passo para calcular o custo real, o preço de venda e a margem de uma peça de roupa, com IVA e revenda. Escrito por quem trabalhou em produção têxtil.",
     "Preço e margem",
     "<p>Soma o custo real da peça (tecido, confeção, aviamentos, etiquetas, embalagem, transporte e quebras). Define a margem de que o negócio precisa para pagar tudo o resto. Só depois calculas o preço, e só no fim acrescentas o IVA. Se o preço que sai não é aceite pela tua cliente, o problema está no produto ou no posicionamento, não na conta.</p>",
     """
<p>A maior parte das marcas que me chegam calcula o preço ao contrário. Olha para a concorrência, escolhe um número que parece bem e espera que sobre alguma coisa. Não sobra. Sobra trabalho.</p>
<h2>1. Calcula o custo real, não o custo da fatura</h2>
<p>O custo de uma peça não é o preço que a confeção te cobra. É tudo o que tens de pagar para a peça existir e chegar à cliente:</p>
<ul>
<li><b>Matéria-prima:</b> tecido ou malha consumida por peça, incluindo o desperdício do corte.</li>
<li><b>Confeção:</b> corte, costura, acabamento, passar a ferro.</li>
<li><b>Aviamentos:</b> botões, fechos, linhas, entretelas, elásticos.</li>
<li><b>Identificação:</b> etiqueta de marca, etiqueta de composição, tag de preço.</li>
<li><b>Estampados ou bordados</b>, quando existem.</li>
<li><b>Embalagem e transporte</b> até ti e até à cliente.</li>
<li><b>Amostras e protótipos</b>, divididos pelas peças da produção.</li>
<li><b>Quebras:</b> peças com defeito, sobras, saldos.</li>
</ul>
<div class="formula">Custo real por peça = matéria-prima + confeção + aviamentos + identificação + embalagem + transporte + (amostras ÷ n.º de peças) + margem de quebra</div>
<h2>2. Decide a margem antes de decidir o preço</h2>
<p>A margem não é o que sobra. É o que o negócio precisa para pagar o que não aparece na peça: fotografias, site, publicidade, comissões de pagamento, o teu salário e o investimento na próxima coleção.</p>
<div class="formula">Margem bruta (%) = (preço de venda sem IVA − custo real) ÷ preço de venda sem IVA × 100</div>
<p>É comum o setor trabalhar com multiplicadores sobre o custo. Mas o multiplicador certo para a tua marca depende da tua estrutura de custos fixos, do canal onde vendes e de quanto queres investir em crescimento. Copiar o multiplicador de outra marca é copiar a estrutura de custos dela, que não é a tua.</p>
<h2>3. Calcula o preço de venda</h2>
<div class="formula">Preço sem IVA = custo real ÷ (1 − margem pretendida)<br>Preço ao público = preço sem IVA × 1,23  (IVA de 23% em Portugal continental)</div>
<h3>Exemplo com números redondos</h3>
<table><tr><th>Passo</th><th>Valor</th></tr>
<tr><td>Custo real da peça</td><td>20,00 €</td></tr>
<tr><td>Margem bruta pretendida</td><td>65%</td></tr>
<tr><td>Preço sem IVA: 20 ÷ (1 − 0,65)</td><td>57,14 €</td></tr>
<tr><td>Preço ao público com IVA (× 1,23)</td><td>70,29 €</td></tr></table>
<p>Os valores são um exemplo para mostrar a conta. A margem certa para a tua marca sai da tua estrutura.</p>
<p><a class="btn" href="/calculadora-de-margem/">Fazer a conta com os teus números</a></p>
<h2>4. Se vendes também a lojas, faz a conta duas vezes</h2>
<p>Uma loja multimarca compra-te a preço de revenda e aplica a margem dela. Se o teu preço ao público só funciona na tua loja online, não tens espaço para revenda. Define primeiro o preço ao público, depois o preço de revenda, e confirma que ainda tens margem nos dois.</p>
<h2>5. Os erros que mais vejo</h2>
<ul>
<li>Esquecer as amostras e os protótipos no custo.</li>
<li>Calcular a margem sobre o preço com IVA. O IVA não é teu.</li>
<li>Baixar o preço para vender e compensar com volume que não existe.</li>
<li>Dar descontos todos os meses. A cliente aprende a esperar por eles.</li>
<li>Ter peças na coleção que nunca deram margem e ninguém tirou.</li>
</ul>
<p>Se a conta não fecha, não baixes o preço. Revê o produto: o tecido, o número de operações de costura, a quantidade da encomenda. É aí que se ganha margem.</p>
""",
     [("Que margem deve ter uma marca de roupa?",
       "Não existe um número único. A margem certa é a que paga a estrutura da tua marca (marketing, site, comissões, salário, próxima coleção) e ainda deixa lucro. Calcula primeiro os teus custos fixos e só depois define a margem."),
      ("O preço de uma peça de roupa calcula-se com ou sem IVA?",
       "Calcula-se sem IVA. A margem é sempre calculada sobre o preço sem IVA, porque o IVA é entregue ao Estado. Em Portugal continental, o IVA normal é de 23%, que acrescentas no fim."),
      ("Como baixar o custo de produção sem perder qualidade?",
       "Revê o produto antes de mudar de fornecedor: o consumo de tecido no corte, o número de operações de costura, os aviamentos e a quantidade encomendada. Pequenas mudanças técnicas costumam ter mais impacto do que trocar de confeção.")],
     7)

guia("como-escolher-fornecedor-textil-em-portugal",
     "Como escolher um fornecedor têxtil em Portugal",
     "Como escolher um <em>fornecedor têxtil</em> em Portugal",
     "Critérios para escolher confeções, fornecedores de tecido e malha em Portugal: quantidades mínimas, amostras, prazos, ficha técnica e certificações.",
     "Fornecedores e produção",
     "<p>Antes de contactar fornecedores, define o produto, as quantidades e o preço-alvo. Depois avalia cada um pela quantidade mínima, pelo prazo, pela qualidade das amostras, pela comunicação e pelas condições de pagamento. O fornecedor certo é o que encaixa na fase da tua marca, não o maior nem o mais barato.</p>",
     """
<p>Portugal tem uma das indústrias têxteis mais completas da Europa, concentrada sobretudo no Norte: Guimarães, Famalicão, Barcelos, Braga, Porto. Ter fornecedores perto não é o problema. O problema é chegar a eles sem saber o que pedir.</p>
<h2>1. Prepara-te antes do primeiro contacto</h2>
<p>Um fornecedor responde melhor a quem sabe o que quer. Leva:</p>
<ul>
<li><b>O produto definido:</b> tipo de peça, tecido ou malha pretendida, composição.</li>
<li><b>Uma ficha técnica</b>, mesmo simples: medidas, desenho, pormenores de costura.</li>
<li><b>Quantidades por modelo e por tamanho.</b></li>
<li><b>Preço-alvo</b> por peça, calculado a partir da margem que precisas.</li>
<li><b>O prazo</b> em que precisas das peças.</li>
</ul>
<h2>2. Os critérios que importam</h2>
<table><tr><th>Critério</th><th>O que perguntar</th></tr>
<tr><td>Quantidade mínima</td><td>Qual o mínimo por modelo e por cor?</td></tr>
<tr><td>Amostras</td><td>Fazem protótipo? Quanto custa? Quanto tempo demora?</td></tr>
<tr><td>Prazo de produção</td><td>Quanto tempo desde a aprovação da amostra até à entrega?</td></tr>
<tr><td>Especialidade</td><td>Trabalham malha ou tecido? Que tipo de peça fazem melhor?</td></tr>
<tr><td>Comunicação</td><td>Quem é a pessoa de contacto? Responde com clareza?</td></tr>
<tr><td>Pagamento</td><td>Pedem sinal? Qual o prazo do restante?</td></tr>
<tr><td>Certificações</td><td>Têm certificação como OEKO-TEX ou GOTS, se for importante para a tua marca?</td></tr></table>
<h2>3. Revenda ou produção própria</h2>
<p>São dois negócios diferentes. Na revenda compras peças prontas e o teu trabalho é escolher, comunicar e vender. Na produção própria crias o produto e precisas de vários fornecedores: tecido, confeção, estampado, etiquetas. Escolhe primeiro o modelo, depois o fornecedor. <a class="link" href="/guias/revenda-ou-marca-propria/">Lê o guia sobre revenda e marca própria.</a></p>
<h2>4. Sinais de alerta</h2>
<ul>
<li>Aceita tudo sem fazer perguntas sobre o produto.</li>
<li>Não faz amostra antes da produção.</li>
<li>Os prazos mudam a cada conversa.</li>
<li>Não há nada por escrito: preço, quantidades, prazo.</li>
</ul>
<h2>5. Começa pequeno e testa</h2>
<p>Faz primeiro uma amostra e uma produção curta. Avalia a qualidade, o cumprimento do prazo e a forma como os problemas são resolvidos. É assim que se constrói uma relação de produção que dura.</p>
<div class="aside-cta" style="background:var(--paper2);color:var(--ink)"><h3 style="color:var(--brown)">Precisas de contactos para começar?</h3>
<p>A <a class="link" href="/lista-estrategica-de-fornecedores/">Lista Estratégica de Fornecedores</a> reúne contactos do setor têxtil para revenda e para criar produto próprio, organizados por categoria.</p></div>
""",
     [("Qual a quantidade mínima para produzir roupa em Portugal?",
       "Depende do fornecedor e do tipo de peça. Cada confeção e cada fornecedor de tecido tem os seus mínimos por modelo e por cor. Pergunta sempre o mínimo por modelo, por cor e por tamanho antes de avançar."),
      ("Onde ficam as fábricas têxteis em Portugal?",
       "A maior parte da indústria têxtil e de vestuário está no Norte do país, em concelhos como Guimarães, Vila Nova de Famalicão, Barcelos, Braga, Santo Tirso e Porto."),
      ("O que é uma ficha técnica de roupa?",
       "É o documento que descreve a peça para a produção: desenho técnico, medidas por tamanho, materiais, aviamentos, tipo de costura e acabamentos. Sem ficha técnica, cada fornecedor interpreta a peça à sua maneira.")],
     6)

guia("revenda-ou-marca-propria",
     "Revenda ou marca própria: por onde começar uma marca de roupa",
     "Revenda ou <em>marca própria</em>: por onde começar?",
     "Diferenças entre revenda de roupa e produção própria: investimento, risco, margem e controlo. Como decidir qual o modelo certo para começar a tua marca de moda.",
     "Começar uma marca",
     "<p>A revenda pede menos investimento inicial e menos conhecimento técnico, mas dá menos controlo sobre o produto e menos diferenciação. A marca própria exige mais investimento, mais tempo e conhecimento de produção, mas dá-te um produto que é só teu. Escolhe pelo que tens hoje: capital, tempo, conhecimento e a cliente que queres servir.</p>",
     """
<h2>As diferenças, lado a lado</h2>
<table><tr><th></th><th>Revenda</th><th>Marca própria</th></tr>
<tr><td>Investimento inicial</td><td>Menor</td><td>Maior (amostras, mínimos, desenvolvimento)</td></tr>
<tr><td>Tempo até vender</td><td>Curto</td><td>Mais longo</td></tr>
<tr><td>Controlo do produto</td><td>Baixo</td><td>Total</td></tr>
<tr><td>Diferenciação</td><td>Difícil: outras lojas vendem o mesmo</td><td>Alta</td></tr>
<tr><td>Conhecimento técnico</td><td>Pouco</td><td>Produto, fornecedores, produção</td></tr>
<tr><td>Principal risco</td><td>Competir só por preço</td><td>Stock parado e erros de produção</td></tr></table>
<h2>Quando faz sentido começar pela revenda</h2>
<ul><li>Queres testar o mercado com pouco capital.</li><li>A tua força é escolher, comunicar e vender.</li><li>Ainda não sabes que produto a tua cliente quer.</li></ul>
<h2>Quando faz sentido criar produto próprio</h2>
<ul><li>Tens uma ideia de produto que não existe no mercado.</li><li>Tens capital para amostras e para os mínimos de produção.</li><li>Queres construir uma marca que se distingue pelo produto.</li></ul>
<h2>O erro mais comum</h2>
<p>Querer as duas coisas ao mesmo tempo sem estrutura para nenhuma. Muitas marcas começam na revenda, percebem o que vende e só depois criam produto próprio. É um caminho válido, desde que a passagem seja uma decisão e não um impulso.</p>
<p>Qualquer que seja o modelo, a pergunta é a mesma: quem é a tua cliente e porque é que compra a ti e não a outra marca?</p>
""",
     [("É melhor começar uma loja de roupa com revenda ou com marca própria?",
       "Depende do capital, do tempo e do conhecimento técnico que tens. A revenda é mais rápida e pede menos investimento. A marca própria dá mais controlo e diferenciação, mas exige conhecimento de produção e mais capital para amostras e quantidades mínimas."),
      ("Posso passar da revenda para a marca própria?",
       "Sim. Muitas marcas usam a revenda para perceber o que a cliente compra e só depois desenvolvem produto próprio. O importante é tomar essa decisão com números: margem, rotação de stock e procura real.")],
     5)


# Blog: os guias fixos + artigos publicados no WordPress (lidos da API do WordPress, quando existir)
c_h, c_s = crumbs([("Blog", "/blog/")])
def post_card(href, cat, data, titulo, resumo, img_html):
    return (f'<article class="post" data-cat="{e(cat)}"><div class="post-b"><div class="post-meta"><span class="post-cat">{e(cat)}</span><span class="post-by">Por Tânia Silveira · {e(data)}</span></div>'
            f'<h2><a href="{href}">{e(titulo)}</a></h2><p class="post-d">{e(resumo)}</p><a class="post-more" href="{href}">Continuar a ler <span aria-hidden="true">⟶</span></a></div>'
            f'<a class="post-img" href="{href}" tabindex="-1" aria-hidden="true">{img_html}</a></article>')
fixos = "".join(post_card(p, tag, GUIA_DATA, t, d, pic(GUIA_IMG.get(tag, "moodboard-colecao-moda"), "", sizes="(max-width:860px) 92vw, 45vw")) for p, t, d, tag in GUIAS)
# preencher "O que ler a seguir" nos guias já escritos
for gp, gt, gd, gtag in GUIAS:
    fn = os.path.join(ROOT, gp.strip("/"), "index.html")
    h = open(fn, encoding="utf-8").read()
    outros = [g for g in GUIAS if g[0] != gp]
    lista = "<ul>" + "".join(f'<li><a href="{g[0]}">{e(g[1])}</a></li>' for g in outros) + '<li><a href="/blog/">Ver todos os artigos</a></li></ul>'
    h = re.sub(r"__LER__<!--atual:[^>]*-->", lista, h)
    open(fn, "w", encoding="utf-8").write(h)
cats = sorted(set(g[3] for g in GUIAS))
p = head("/blog/", "Blog · Estratégia para marcas de moda e têxtil · Tânia Silveira",
         "Artigos de Tânia Silveira sobre marcas de moda e indústria têxtil: preço, margem, fornecedores, coleção, posicionamento e decisão.",
         [c_s, {"@type": "Blog", "name": "Blog Tânia Silveira", "url": SITE + "/blog/", "inLanguage": "pt-PT", "author": {"@id": SITE + "/#tania"},
                "blogPost": [{"@id": SITE + g[0] + "#artigo"} for g in GUIAS]}])
p += f"""<section class="page-head"><div class="wrap">{c_h}
<h1 class="blog-h">Blog</h1><p class="blog-sub">Notas do <em>chão de fábrica.</em></p>
<p class="lead">Preço, margem, fornecedores, coleção e decisão. Para quem lidera marcas de moda e empresas têxteis e quer decidir com critério.</p>
<div class="blog-f" role="tablist" aria-label="Filtrar artigos"><button type="button" class="on" data-f="">Tudo</button>{"".join(f'<button type="button" data-f="{e(c)}">{e(c)}</button>' for c in cats)}</div>
</div></section>
<section style="padding-top:0"><div class="wrap"><div class="posts" id="posts" data-api="/wp-json/wp/v2/posts?per_page=12&_embed=1">{fixos}</div></div></section>
{news_band("blog")}""" + FOOT
write("/blog/", p, "0.8")

# Guias hub
cards = "".join(f'<a class="card" href="{p}"><span class="tag">{e(tag)}</span><h3>{e(t)}</h3><p>{e(d)}</p><span class="go">Ler o guia →</span></a>' for p, t, d, tag in GUIAS)
home = home.replace("__GUIAS__", cards)
write("/", home, "1.0")

c_h, c_s = crumbs([("Guias", "/guias/")])
p = head("/guias/", "Guias para marcas de moda · Tânia Silveira",
         "Guias práticos sobre preço, margem, fornecedores têxteis e estrutura para marcas de moda, escritos por uma estrategista com experiência de chão de fábrica.",
         [c_s, {"@type": "CollectionPage", "name": "Guias para marcas de moda", "url": SITE + "/guias/", "author": {"@id": SITE + "/#tania"},
                "hasPart": [{"@id": SITE + g[0] + "#artigo"} for g in GUIAS]}])
p += f"""<section class="page-head"><div class="wrap">{c_h}
<span class="eyebrow">Guias</span><h1>Respostas de quem <em>já esteve na fábrica.</em></h1>
<p class="lead">Preço, margem, fornecedores, coleção. O que precisas de saber para decidir com critério, sem teoria.</p></div></section>
<section style="padding-top:0"><div class="wrap"><div class="cards">{cards}</div></div></section>
{final_cta()}""" + FOOT
write("/guias/", p, "0.8")

# =====================================================================
# SERVIÇOS
# =====================================================================
def service_page(path, nome, titulo_seo, desc, eyebrow, h1, lead, resumo, cta_label, cta_href, blocos, faqs, extra_schema=None, crumb=None):
    c_h, c_s = crumbs([("Serviços", "/servicos/"), (nome, path)] if crumb is None else crumb)
    f_h, f_s = faq_block(faqs)
    sc = [service_schema(path, nome, desc, extra_schema), c_s, f_s, PERSON]
    p = head(path, titulo_seo, desc, sc)
    p += f"""<section class="page-head"><div class="wrap">{c_h}
<span class="eyebrow">{eyebrow}</span><h1>{h1}</h1>
<p class="lead">{lead}</p>
<div class="btns" style="margin-top:30px"><a class="btn" href="{cta_href}"{' target="_blank" rel="noopener"' if cta_href.startswith('http') else ''}>{cta_label}</a></div>
</div></section>
<div class="wrap narrow"><div class="tldr"><strong>Em resumo</strong>{resumo}</div></div>
{blocos}
<section class="alt"><div class="wrap narrow"><div class="head"><span class="eyebrow">Perguntas frequentes</span><h2>Antes de <em>fazer parte.</em></h2></div>{f_h}</div></section>
<section class="dark final"><div class="wrap"><h2>Bora fazer <em>acontecer?</em></h2>
<div class="btns"><a class="btn light" href="{cta_href}"{' target="_blank" rel="noopener"' if cta_href.startswith('http') else ''}>{cta_label}</a></div></div></section>
""" + FOOT
    write(path, p, "0.9")

# Diagnóstico
service_page("/diagnostico-alinhavar/", "Diagnóstico Alinhavar",
    "Diagnóstico Alinhavar · Diagnóstico estratégico para marcas de moda",
    "Sessão de 30 minutos para identificar o que trava a tua marca de moda: produto, margem, posicionamento ou decisão. Com a estrategista têxtil Tânia Silveira.",
    "Serviço · Diagnóstico estratégico de 30 minutos",
    "Antes de mudar tudo, <em>percebe o que está errado.</em>",
    "Alinhavar é o ponto de costura provisório que segura a peça antes da costura final. É isso que esta sessão faz: alinha o que está solto antes de investires mais.",
    "<p>O Diagnóstico Alinhavar é uma sessão estratégica de 30 minutos para marcas de moda que já estão a operar e não percebem o que trava o crescimento. Saio da sessão com o gargalo identificado (produto, margem, posicionamento ou decisão) e tu sais com a prioridade clara. A entrada é por candidatura.</p>",
    "Candidatar-me ao diagnóstico", LINKS["diagnostico"],
    f"""<section><div class="wrap split top">
<div><span class="eyebrow">Para quem é</span><h2>Para marcas que trabalham muito <em>e não sabem porque não crescem.</em></h2></div>
<div><ul class="steps">
<li><div><b>Já vendes, mas fica pouco.</b><p>Faturas, mas no fim do mês a margem não aparece.</p></div></li>
<li><div><b>Mudas tudo e nada muda.</b><p>Novo feed, novo logótipo, nova coleção. O problema continua.</p></div></li>
<li><div><b>Vives de descontos.</b><p>Sem promoção, não vendes. Com promoção, não ganhas.</p></div></li>
</ul></div></div></section>
<section class="alt"><div class="wrap split top">
<div><span class="eyebrow">Como funciona</span><h2>Três passos. <em>Sem rodeios.</em></h2></div>
<div><ol class="steps">
<li><div><b>Candidatura</b><p>Respondes a umas perguntas sobre a marca. Eu leio tudo antes da sessão.</p></div></li>
<li><div><b>Sessão de 30 minutos</b><p>Olhamos para produto, margem, posicionamento e decisões. Nomeio o gargalo.</p></div></li>
<li><div><b>Próximo passo</b><p>Sais a saber o que decidir primeiro e se precisas de acompanhamento ou não.</p></div></li>
</ol></div></div></section>
<section><div class="wrap"><div class="versus">
<div><h3>O diagnóstico é</h3><ul><li>Uma leitura estratégica da tua marca</li><li>O problema real, nomeado</li><li>Uma prioridade clara</li></ul></div>
<div><h3>O diagnóstico não é</h3><ul><li>Uma sessão de dicas de Instagram</li><li>Um plano completo de 6 meses</li><li>Uma promessa de resultados</li></ul></div>
</div></div></section>""",
    [("Quanto tempo dura o Diagnóstico Alinhavar?", "30 minutos, online."),
     ("Porque é por candidatura?", "Porque preciso de conhecer a marca antes da sessão. Assim os 30 minutos são usados a decidir, não a apresentar."),
     ("O que acontece depois do diagnóstico?", "Ficas com a prioridade clara. Se fizer sentido, falamos sobre o <a href=\"/metodo-fibra/\">Método FIBRA</a> ou a <a href=\"/consultoria-tafeta-360/\">Consultoria Tafetá 360</a>. Se não fizer, digo-te.")],
    {"offers": {"@type": "Offer", "url": LINKS["diagnostico"], "availability": "https://schema.org/InStock"}})

# FIBRA
service_page("/metodo-fibra/", "Método FIBRA",
    "Método FIBRA · Acompanhamento estratégico de 6 meses para marcas de moda e empresas têxteis",
    "Método FIBRA: acompanhamento estratégico 1:1 de 6 meses para marcas de moda e empresas têxteis. Estrutura, produto, margem e decisão, com Tânia Silveira.",
    "Serviço · Acompanhamento 6 meses · 1:1",
    "O Método FIBRA não é mentoria de conteúdo. <em>É estrutura de negócio.</em>",
    "Seis meses lado a lado para a tua marca ou empresa ganhar direção, margem e decisões com critério.",
    "<p>O Método FIBRA é um acompanhamento estratégico individual de 6 meses para marcas de moda e empresas têxteis que precisam de estrutura para crescer. Assenta em três pilares: Mentalidade, Produto e Digital, e adapta-se ao negócio de cada um. A entrada é por candidatura.</p>",
    "Candidatar-me ao Método FIBRA", LINKS["fibra"],
    f"""<section class="dark venn-sec"><div class="wrap">
<div class="head" style="text-align:center;margin:0 auto clamp(36px,5vw,60px)"><span class="eyebrow">Os três pilares</span><h2>A fibra por trás das <em>marcas que crescem.</em></h2>
<p class="lead" style="margin:0 auto">Três peças que funcionam como um só sistema. Quando uma falta, a marca trava ali. Toca em cada uma para ver onde.</p></div>
<div class="venn">
<svg viewBox="0 0 420 400" class="venn-svg" role="img" aria-label="Diagrama dos três pilares do Método FIBRA: Mentalidade, Produto e Digital">
<circle class="ring" cx="210" cy="205" r="188"/>
<line class="guide" x1="210" y1="10" x2="210" y2="395"/><line class="guide" x1="20" y1="205" x2="400" y2="205"/>
<g class="vc" data-k="mentalidade"><circle cx="210" cy="140" r="105"/><text x="210" y="92" class="vt">Mentalidade</text><text x="210" y="110" class="vs">decisão de CEO</text></g>
<g class="vc" data-k="produto"><circle cx="150" cy="245" r="105"/><text x="105" y="290" class="vt">Produto</text><text x="105" y="308" class="vs">coleção e margem</text></g>
<g class="vc" data-k="digital"><circle cx="270" cy="245" r="105"/><text x="315" y="290" class="vt">Digital</text><text x="315" y="308" class="vs">posicionamento</text></g>
<circle class="core" cx="210" cy="210" r="34"/><text x="210" y="207" class="ct">MÉTODO</text><text x="210" y="222" class="ct big">FIBRA</text>
</svg>
<div class="venn-list">
<button type="button" class="vi on" data-k="mentalidade"><span class="tag">Mentalidade</span><b>A decisão vem antes de tudo.</b><span class="vd">Sem ela, mudas de direção a cada venda fraca. Sais do operacional e passas a gerir como CEO.</span></button>
<button type="button" class="vi" data-k="produto"><span class="tag">Produto</span><b>O produto é onde a margem nasce ou morre.</b><span class="vd">Sem lógica de coleção, cada peça é uma aposta. Organizamos coleção, preço e margem.</span></button>
<button type="button" class="vi" data-k="digital"><span class="tag">Digital</span><b>A comunicação só resulta em cima de produto certo.</b><span class="vd">Sem posicionamento, a cliente compara-te pelo preço. Alinhamos o que dizes com o que vendes.</span></button>
</div></div></div></section>
<section class="offer-wrap"><div class="wrap">
<div class="head"><span class="eyebrow">O que está incluído</span><h2>Tudo o que o FIBRA <em>põe na tua mesa.</em></h2></div>
<div class="offer">
<ol class="offer-list"><li><span class="rn">I</span><div><b>Diagnóstico de partida e de chegada</b><p>A tua marca no primeiro dia e no último, lado a lado. Vês o que mudou, preto no branco.</p></div><em>Incluído</em></li><li><span class="rn">II</span><div><b>12 sessões estratégicas 1:1</b><p>De 15 em 15 dias, durante 6 meses. Cada sessão prepara-se antes: o trabalho começa antes de entrares.</p></div><em>Incluído</em></li><li><span class="rn">III</span><div><b>O teu espaço de trabalho FIBRA</b><p>Um Notion só teu, com conteúdos, exercícios, registos e todas as decisões tomadas ao longo do método.</p></div><em>Incluído</em></li><li><span class="rn">IV</span><div><b>Coleção e lógica de produto</b><p>Que peças ficam, que peças saem, que peças faltam. Cada uma com um papel e uma margem.</p></div><em>Incluído</em></li><li><span class="rn">V</span><div><b>Preço e margem</b><p>Custos reais, preço com critério e uma margem que paga a estrutura da marca.</p></div><em>Incluído</em></li><li><span class="rn">VI</span><div><b>Posicionamento e comunicação</b><p>Para quem é a marca, porque compram a ti, e como o dizes sem te perderes.</p></div><em>Incluído</em></li><li><span class="rn">VII</span><div><b>Mentalidade de decisão</b><p>Sais do operacional e passas a gerir como CEO. A última sessão é sobre isso: o que mudou em ti.</p></div><em>Incluído</em></li><li><span class="rn">VIII</span><div><b>Acompanhamento por mensagem</b><p>Entre sessões, falas comigo por escrito, nos canais definidos. Não ficas com dúvidas por resolver.</p></div><em>Incluído</em></li></ol>
<div class="offer-side">
<h3>Seis meses para o teu negócio <em>deixar de depender de improviso.</em></h3>
<div class="offer-facts"><div><b>6</b><span>meses</span></div><div><b>12</b><span>sessões 1:1</span></div><div><b>3</b><span>pilares</span></div></div>
<p class="offer-status"><i></i>Entrada por candidatura</p>
<p class="offer-price">O investimento é apresentado na conversa, depois de eu ler a tua candidatura. Só aceito marcas onde sei que posso fazer diferença.</p>
<a class="btn" href="{LINKS['fibra']}">Candidatar-me ao Método FIBRA</a>
<p class="offer-note">Somos uma parceria. Mas a liderança do teu negócio é tua.</p>
<div class="offer-sig"><span>Vai ser um prazer ter-te comigo.</span><b>Tânia Silveira</b></div>
</div></div></div></section>
<div class="stickybar" id="stickybar" hidden><div><b>Método FIBRA · candidaturas abertas</b><span>6 meses · 12 sessões 1:1 · entrada por candidatura</span></div><a class="btn" href="{LINKS['fibra']}">Candidatar-me</a></div>
<section><div class="wrap split top">
<div><span class="eyebrow">O que trabalhamos</span><h2>Seis meses. <em>A marca inteira.</em></h2>
<p class="lead">Cada marca tem o seu ritmo. Esta é a lógica do percurso.</p>
<figure class="photo">{pic("moodboard-colecao-moda", "Moodboards e esboços de coleção em cima da mesa de trabalho")}</figure></div>
<div><ol class="steps">
<li><div><b>Diagnóstico profundo</b><p>Números, coleção, cliente, operação. Onde está o dinheiro e onde se perde.</p></div></li>
<li><div><b>Organização de coleção</b><p>Que peças ficam, que peças saem, que peças faltam. Lógica de produto.</p></div></li>
<li><div><b>Preço e margem</b><p>Custos reais, preços com critério, margem que sustenta o negócio.</p></div></li>
<li><div><b>Posicionamento</b><p>Quem é a tua cliente, porque compra a ti e como o dizes.</p></div></li>
<li><div><b>Estrutura e decisão</b><p>Rotinas, prioridades e critérios para decidires sem depender de mim.</p></div></li>
</ol></div></div></section>
<section class="dark profs"><div class="wrap">
<div class="head" style="text-align:center;margin:0 auto clamp(36px,5vw,60px)"><span class="eyebrow">Para quem é</span><h2>Para quem quer parar de <em>crescer por esforço.</em></h2>
<p class="lead" style="margin:0 auto">Marcas de moda ou empresas têxteis. O mesmo problema: o negócio depende demasiado de ti e do improviso.</p></div>
<div class="prof-grid"><article class="prof"><span class="pn">01</span><span class="pt">Marcas que já vendem</span><p class="pq">“Vendo todos os meses, mas no fim não sobra nada.”</p>
<details><summary>Porque é para ti</summary><div><span class="pl">O que trava</span><p>Trabalhas o dia inteiro, dependes de descontos e a margem desaparece entre a confeção, os portes e as promoções.</p><span class="pl">Porque o Método FIBRA</span><p class="strong">Fazemos a conta peça a peça, reorganizamos a coleção e definimos um preço que paga a estrutura. A margem passa a ser decidida, não o que sobra.</p></div></details></article><article class="prof mid"><span class="pn">02</span><span class="pt">Marcas que cresceram</span><p class="pq">“A marca cresceu e ficou presa a mim.”</p>
<details><summary>Porque é para ti</summary><div><span class="pl">O que trava</span><p>Já vendes bem, mas tudo passa por ti: coleção, fornecedores, Instagram, clientes. Quanto mais fazes, mais parece que andas para trás.</p><span class="pl">Porque o Método FIBRA</span><p class="strong">Crias critérios para decidir sem estar em tudo. A marca ganha estrutura para escalar e deixa de girar à tua volta.</p></div></details></article><article class="prof"><span class="pn">03</span><span class="pt">Empresas têxteis</span><p class="pq">“A empresa produz bem, mas não cresce como devia.”</p>
<details><summary>Porque é para ti</summary><div><span class="pl">O que trava</span><p>A qualidade existe, mas o produto, o preço e a forma de chegar ao mercado não acompanham. As decisões dependem de poucas pessoas.</p><span class="pl">Porque o Método FIBRA</span><p class="strong">Seis meses para pôr estrutura na decisão, no produto e na comunicação, com olho de quem conhece a fábrica por dentro.</p></div></details></article></div>
<p class="prof-not"><b>Não é para quem</b> procura atalhos, quer alguém que faça o conteúdo por si ou espera resultados sem mudar nada. O método pede decisão.</p>
</div></section>
<section><div class="wrap"><div class="head"><span class="eyebrow">Casos reais</span><h2>O que muda <em>com estrutura.</em></h2></div>{casos_html()}</div></section>
{feedbacks_html()}
<section class="seal-sec"><div class="wrap"><div class="seal-card">
<div class="seal" aria-hidden="true"><span>TS</span></div>
<div><span class="eyebrow">O meu compromisso</span>
<p class="seal-t">Antes de aceitares, leio a tua candidatura e falamos. <mark>Se o FIBRA não for para a tua marca, digo-te</mark>, e indico-te o caminho certo, mesmo que não seja comigo.</p></div>
</div></div></section>
<section class="chat-sec"><div class="wrap">
<div class="head" style="text-align:center;margin:0 auto clamp(30px,4vw,48px)"><span class="eyebrow">◆ Da Tânia</span><h2>As perguntas que <em>mais oiço.</em></h2></div>
<div class="chat"><div class="cm they"><p>Preciso de ter muitos seguidores para isto resultar?</p></div><div class="cm me"><img src="/assets/img/tania-silveira-avatar.webp" alt="" width="40" height="40"><p>Não. Já tive uma cliente com muitos seguidores e investimento forte em comunicação. Parecia um problema de vendas. A pergunta real era se as peças podiam ser produzidas em Portugal. Alcance nunca substitui estrutura.</p></div><div class="cm they"><p>Já fiz cursos e mentorias e não mudou nada.</p></div><div class="cm me"><img src="/assets/img/tania-silveira-avatar.webp" alt="" width="40" height="40"><p>Um curso ensina uma peça. Uma marca cresce com três: mentalidade, produto e digital, a funcionar como um só sistema. É isso que trabalhamos no FIBRA, aplicado à tua marca e não a um caso genérico.</p></div><blockquote class="cq"><p>“Tânia, o teu Método FIBRA ficou-me na cabeça: estrutura, margem e estratégia.”</p><footer><b>Cliente</b><span>Mensagem no WhatsApp</span></footer></blockquote><div class="cm they"><p>Não tenho tempo para mais nada.</p></div><div class="cm me"><img src="/assets/img/tania-silveira-avatar.webp" alt="" width="40" height="40"><p>Tens tempo para apagar fogos todos os dias. O FIBRA são duas sessões por mês. O trabalho começa antes de cada sessão, e é esse trabalho que te devolve o tempo.</p></div><blockquote class="cq"><p>“Quero ter o compromisso de, de 15 em 15 dias, reunir contigo.”</p><footer><b>Cliente</b><span>Antes de entrar no método</span></footer></blockquote><div class="cm they"><p>E se não for para mim?</p></div><div class="cm me"><img src="/assets/img/tania-silveira-avatar.webp" alt="" width="40" height="40"><p>Então digo-te. Faz o <a href='/autodiagnostico/'>autodiagnóstico</a> ou pede o <a href='/diagnostico-alinhavar/'>Diagnóstico Alinhavar</a>. Prefiro perder uma venda a aceitar uma marca onde não posso fazer diferença.</p></div><div class="chat-sig"><b>Tânia Silveira</b><span>Criadora do Método FIBRA</span></div></div>
</div></section>""",
    [("Quanto tempo dura o Método FIBRA?", "6 meses de acompanhamento estratégico individual."),
     ("O Método FIBRA é online?", "Sim. As sessões são online, para marcas de todo o país. Quando faz sentido, podem ser presenciais."),
     ("Qual a diferença entre o Método FIBRA e uma mentoria de Instagram?", "O FIBRA trabalha o negócio: coleção, produto, preço, margem e decisão. A comunicação entra no fim, alinhada com o produto. Não é uma mentoria de conteúdo."),
     ("Como entro no Método FIBRA?", "Por candidatura. Leio cada candidatura e só aceito marcas onde sei que posso fazer diferença.")],
    {"offers": {"@type": "Offer", "url": LINKS["fibra"], "availability": "https://schema.org/LimitedAvailability"}})

# Tafetá
service_page("/consultoria-tafeta-360/", "Consultoria Tafetá 360",
    "Consultoria Tafetá 360 · Consultoria estratégica para marcas de moda e empresas têxteis",
    "Consultoria Tafetá 360: sessão estratégica de 2 horas + seguimento de 1 hora ao fim de um mês, para marcas de moda e empresas têxteis que precisam de afinar o negócio com precisão.",
    "Serviço · Consultoria de 2 horas + 1 hora de seguimento",
    "Para marcas e empresas que já funcionam <em>e querem afinar com precisão.</em>",
    "Uma intervenção estratégica pontual. Olhamos para o negócio inteiro, identificamos o que corrigir e definimos a direção.",
    "<p>A Consultoria Tafetá 360 é uma sessão estratégica de 2 horas, seguida de uma sessão de seguimento de 1 hora ao fim de um mês. É para marcas de moda e empresas têxteis que precisam de impacto sem o compromisso de um acompanhamento de 6 meses.</p>",
    "Agendar a Tafetá 360", "#agendar",
    agenda_html("tafeta", "Consultoria Tafetá 360", "Sessão estratégica de 2 horas + seguimento de 1 hora ao fim de um mês", LINKS["tafeta"]) + """<section><div class="wrap split top">
<div><span class="eyebrow">O que trabalhamos</span><h2>Visão 360. <em>Decisões concretas.</em></h2></div>
<div><ol class="steps">
<li><div><b>Sessão estratégica de 2 horas</b><p>Olhamos para o negócio inteiro e para o que o está a travar.</p></div></li>
<li><div><b>Plano de correção</b><p>Sais com as falhas identificadas e as decisões que tens de tomar, por ordem.</p></div></li>
<li><div><b>Um mês para aplicar</b><p>Implementas. É aqui que se vê o que funciona.</p></div></li>
<li><div><b>Seguimento de 1 hora</b><p>Revemos o que mudou, ajustamos e definimos o passo seguinte.</p></div></li>
</ol></div></div></section>
<section class="alt"><div class="wrap"><div class="versus">
<div><h3>Tafetá 360</h3><ul><li>Intervenção pontual</li><li>2 horas + 1 hora de seguimento</li><li>Afinar o que existe</li></ul></div>
<div><h3>Método FIBRA</h3><ul><li>Acompanhamento de 6 meses</li><li>Trabalho 1:1 contínuo</li><li>Estruturar o negócio</li></ul></div>
</div><p style="margin-top:22px"><a class="link" href="/metodo-fibra/">Conhecer o Método FIBRA →</a></p></div></section>""",
    [("Quanto tempo dura a Consultoria Tafetá 360?", "Uma sessão de 2 horas e uma sessão de seguimento de 1 hora, um mês depois."),
     ("A Tafetá 360 é para marcas ou para empresas?", "Para as duas. Funciona para marcas de moda e para empresas têxteis com o negócio a funcionar. Não é o ideal para quem está a começar. Se estás a começar, o <a href=\"/diagnostico-alinhavar/\">Diagnóstico Alinhavar</a> ou a <a href=\"/lista-estrategica-de-fornecedores/\">Lista de Fornecedores</a> fazem mais sentido.")])

# Serviços (visão geral)
SERV = [
    ("Dou-te a informação", "Lista de Fornecedores", "Acesso digital · desde 49 €",
     "Contactos do setor têxtil para avançares com quem sabe produzir.",
     ["Organizada por categoria", "Revenda e produção própria", "Acesso imediato", "Opção com 1 hora comigo"], "Ver a lista", "/lista-estrategica-de-fornecedores/", False),
    ("Mostro-te o problema", "Diagnóstico Alinhavar", "30 minutos · gratuito",
     "Uma conversa para perceber o que está a travar o teu negócio.",
     ["Candidatura antes da sessão", "Leitura do momento atual", "O ponto onde tudo trava", "O próximo passo"], "Candidatar-me", "/diagnostico-alinhavar/candidatura/", False),
    ("Faço contigo", "Consultoria Tafetá 360", "2 horas + 1 hora de seguimento",
     "Uma intervenção pontual para afinar o que já existe.",
     ["Formulário antes da sessão", "Duas horas de trabalho comigo", "Prioridades claras", "Seguimento ao fim de um mês"], "Marcar a sessão", "/consultoria-tafeta-360/#agendar", False),
    ("Faço contigo", "Método FIBRA", "6 meses · por candidatura",
     "Acompanhamento lado a lado para estruturar o negócio.",
     ["Sessões 1:1 regulares", "Acompanhamento entre sessões", "Ritmo adaptado a ti", "Decisões com critério"], "Candidatar-me", "/metodo-fibra/candidatura/", True),
    ("Para a tua empresa", "Consultoria para empresas", "Sob proposta",
     "Para empresas que querem crescer com estrutura.",
     ["Conversa inicial", "Leitura da empresa por dentro", "Plano à medida", "Acompanhamento da execução"], "Pedir proposta", "/empresas/#pedido", True),
    ("Para o teu público", "Palestras e formação", "Presencial ou online",
     "Sessões para eventos, escolas e equipas.",
     ["Adaptadas ao público", "Casos reais", "Formatos curtos ou longos", "Formação à medida"], "Pedir orçamento", "/palestras/#pedido", False),
]
c_h, c_s = crumbs([("Serviços", "/servicos/")])
p = head("/servicos/", "Serviços · Estratégia para marcas de moda e empresas têxteis · Tânia Silveira",
         "Os serviços de Tânia Silveira: Lista de Fornecedores, Diagnóstico Alinhavar, Consultoria Tafetá 360, Método FIBRA, consultoria para empresas têxteis e palestras.",
         [c_s, {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": k + 1, "name": x[1], "url": SITE + x[6].split("#")[0]} for k, x in enumerate(SERV)]}])
cards = "".join(f"""<article class="sv{' hl' if hl else ''}"><div class="sv-top"><span class="sv-tag">{e(tag)}</span><span class="sv-n">{k+1:02d}</span></div>
<h3>{e(nome)}</h3><p class="sv-fmt">{e(fmt)}</p><p class="sv-d">{e(desc)}</p>
<ul>{"".join(f"<li>{e(x)}</li>" for x in itens)}</ul>
<a class="sv-cta" href="{href}">{e(cta)}<span aria-hidden="true">↗</span></a></article>""" for k, (tag, nome, fmt, desc, itens, cta, href, hl) in enumerate(SERV))
p += f"""<section class="sv-hero"><div class="wrap">{c_h.replace('class="crumbs"','class="crumbs light"')}
<h1><span>Seis serviços.</span> <em>Uma direção:</em> <span>estrutura.</span></h1>
<p class="lead">Não vendo a mesma solução a toda a gente. Vendo a que faz sentido para a fase da tua marca ou da tua empresa: dar-te a informação, mostrar-te o problema, fazer contigo ou levar ao teu público.</p>
</div></section>
<section class="sv-sec"><div class="wrap"><div class="svs">{cards}</div></div></section>
<section class="sv-proc"><div class="wrap">
<span class="eyebrow">// Processo</span><h2>Como vamos <em>trabalhar.</em></h2>
<div class="proc"><div><b>01</b><h3>Diagnóstico</h3><p>Gratuito, 30 minutos. Vemos se faz sentido.</p></div>
<div><b>02</b><h3>Leitura</h3><p>Mostro-te onde está o gargalo: produto, margem, posicionamento ou decisão.</p></div>
<div><b>03</b><h3>Proposta clara</h3><p>Âmbito, prazos e investimento. Sem rodeios.</p></div>
<div><b>04</b><h3>Execução</h3><p>Seguimos o plano. Vês decisões e números, não slides.</p></div></div>
</div></section>
<section class="sv-final"><div class="wrap">
<h2>Não sabes qual escolher? <em>Vamos descobrir.</em></h2>
<p class="lead">Faz a candidatura ao diagnóstico. Saímos com clareza, mesmo que seja para perceberes que ainda não precisas de mim.</p>
<div class="btns"><a class="btn" href="/diagnostico-alinhavar/candidatura/">Candidatar-me ao diagnóstico</a><a class="btn ghost" href="/autodiagnostico/">Fazer o autodiagnóstico</a></div>
</div></section>""" + FOOT
write("/servicos/", p, "0.9")

# Lista de fornecedores (mesmo URL do site atual)
c_h, c_s = crumbs([("Lista de Fornecedores", "/lista-estrategica-de-fornecedores/")])
lista_faq = [("A lista tem atualizações?", "Não. O acesso dura 6 meses e a lista não é atualizada durante esse período."),
             ("A lista substitui um diagnóstico?", "Não. É uma ferramenta de apoio à decisão. As condições, os prazos e a adequação à tua marca têm de ser confirmados diretamente com cada fornecedor."),
             ("O que inclui o Combo Experiência?", "As duas listas, Revenda e Marca do Zero, e uma hora comigo para alinhar o negócio, clarificar a fase em que estás e definir os próximos passos.")]
f_h, f_s = faq_block(lista_faq)
prod = lambda n, d, pr, link: {"@type": "Product", "name": n, "description": d, "brand": {"@type": "Brand", "name": "Tânia Silveira"},
                                "offers": {"@type": "Offer", "price": pr, "priceCurrency": "EUR", "url": link, "availability": "https://schema.org/InStock"}}
p = head("/lista-estrategica-de-fornecedores/", "Lista de Fornecedores Têxteis em Portugal · Revenda e Marca Própria",
         "Contactos de fornecedores têxteis em Portugal para revenda de roupa e para criar marca própria: tecidos, malhas, confeções, estampados, bordados e etiquetas. Desde 49 €.",
         [c_s, f_s, prod("Lista de Fornecedores de Revenda", "Contactos de fornecedores de roupa pronta, organizados por categoria. 6 meses de acesso.", "49.00", LINKS["lista_revenda"]),
          prod("Lista de Fornecedores Marca do Zero", "Tecidos, malhas, confeções, estampados, bordados e etiquetas para criar produto próprio. 6 meses de acesso.", "49.00", LINKS["lista_zero"]),
          prod("Combo Experiência", "Lista de Revenda + Marca do Zero e 1 hora com Tânia Silveira. 6 meses de acesso.", "69.00", LINKS["lista_combo"])])
p += f"""<section class="page-head"><div class="wrap">{c_h}
<span class="eyebrow">Ferramenta estratégica</span><h1>Já tens a ideia. <em>Agora encontra com quem avançar.</em></h1>
<p class="lead">Contactos do setor têxtil para escolheres fornecedores de revenda ou parceiros para criares produto próprio. Organizados por critério de decisão.</p>
<div class="btns" style="margin-top:30px"><a class="btn" href="#precos">Escolher a minha lista</a></div></div></section>
<div class="wrap narrow"><div class="tldr"><strong>Em resumo</strong><p>A Lista Estratégica de Fornecedores reúne contactos de fornecedores têxteis em Portugal, em duas versões: Revenda (roupa pronta) e Marca do Zero (tecidos, malhas, confeções, estampados, bordados e etiquetas). Acesso digital individual de 6 meses, pagamento único, IVA incluído.</p></div></div>
<section style="padding-top:20px"><div class="wrap"><div class="versus">
<div><h3>Esta lista é</h3><ul><li>Uma ferramenta de apoio à decisão</li><li>Um atalho para a informação, não para a estratégia</li><li>Um ponto de partida organizado</li></ul></div>
<div><h3>Esta lista não é</h3><ul><li>Um substituto de diagnóstico</li><li>Um plano de crescimento</li><li>Uma garantia de condições ou prazos</li></ul></div>
</div></div></section>
<section class="alt" id="precos"><div class="wrap">
<div class="head"><span class="eyebrow">O teu investimento</span><h2>Três opções. <em>A mesma intenção.</em></h2></div>
<div class="prices">
<div class="price"><span class="eyebrow">01 · Roupa pronta</span><h3>Revenda</h3><div class="v">49 €</div><p class="small" style="font-size:13px;color:var(--muted)">IVA incluído · pagamento único</p>
<ul><li>Fornecedores de revenda</li><li>Contactos organizados por categoria</li><li>6 meses de acesso</li></ul>
<a class="btn ghost" href="{LINKS['lista_revenda']}" target="_blank" rel="noopener">Comprar a lista de revenda</a></div>
<div class="price"><span class="eyebrow">02 · Produção própria</span><h3>Marca do Zero</h3><div class="v">49 €</div><p style="font-size:13px;color:var(--muted)">IVA incluído · pagamento único</p>
<ul><li>Tecidos, malhas e confeções</li><li>Estampados, bordados e etiquetas</li><li>6 meses de acesso</li></ul>
<a class="btn ghost" href="{LINKS['lista_zero']}" target="_blank" rel="noopener">Comprar a Marca do Zero</a></div>
<div class="price main"><span class="eyebrow">03 · Duas listas + direção</span><h3>Combo Experiência</h3><div class="v">69 €</div><p style="font-size:13px;color:var(--muted)">IVA incluído · pagamento único</p>
<ul><li>Revenda + Marca do Zero</li><li>1 hora comigo para alinhar o negócio</li><li>6 meses de acesso às duas listas</li></ul>
<a class="btn" href="{LINKS['lista_combo']}" target="_blank" rel="noopener">Quero o Combo</a></div>
</div>
<p style="margin-top:20px;font-size:14px;color:var(--muted)">Sem atualizações durante o acesso. A hora comigo está incluída apenas no Combo Experiência.</p>
</div></section>
<section><div class="wrap narrow">
<p class="quote">Criei esta lista a partir de uma dificuldade que se repetia nas marcas que acompanhava: <em>não saber por onde começar a procurar parceiros.</em></p>
<p class="sig" style="margin-top:20px">Tânia Silveira</p>
<p>Antes de contactares fornecedores, lê o guia <a class="link" href="/guias/como-escolher-fornecedor-textil-em-portugal/">Como escolher um fornecedor têxtil em Portugal</a>.</p>
</div></section>
<section class="alt"><div class="wrap narrow"><div class="head"><span class="eyebrow">Perguntas frequentes</span><h2>Antes de <em>comprares.</em></h2></div>{f_h}</div></section>
""" + FOOT
write("/lista-estrategica-de-fornecedores/", p, "0.9")


# =====================================================================
# EMPRESAS
# =====================================================================
emp_faq = [
    ("Como começa o trabalho com uma empresa?", "Sempre por uma consultoria. Conheço a empresa, a equipa, o produto e os números. Só depois apresento um plano, à medida do que encontrei."),
    ("Quanto custa?", "O valor da consultoria é indicado no primeiro contacto. Os planos são construídos para cada empresa, por isso o investimento é apresentado com o plano."),
    ("Trabalhas presencialmente?", "Sim. Estou em Guimarães, no centro da indústria têxtil, e vou às empresas sempre que o trabalho o pede. Também trabalho online."),
    ("Que tipo de empresas acompanhas?", "Fábricas, confeções, empresas têxteis e retalho, com equipa e operação montada."),
    ("E se eu tiver uma marca de moda?", "Então o teu caminho é outro: o <a href=\"/marcas-de-moda/\">caminho para marcas de moda</a>, com o Diagnóstico Alinhavar, a Tafetá 360 e o Método FIBRA."),
]
c_h, c_s = crumbs([("Empresas", "/empresas/")])
f_h, f_s = faq_block(emp_faq)
p = head("/empresas/", "Consultoria para empresas têxteis e de moda · Tânia Silveira",
         f"Consultoria estratégica para fábricas, confeções, empresas têxteis e retalho. Começa por uma consultoria e segue com um plano à medida. {ANOS} anos de chão de fábrica.",
         [service_schema("/empresas/", "Consultoria para empresas têxteis e de moda",
                         "Consultoria estratégica para empresas têxteis e de moda: começa por uma consultoria à empresa e segue com um plano à medida.",
                         {"audience": {"@type": "BusinessAudience", "name": "Fábricas, confeções, empresas têxteis e retalho"}}),
          c_s, f_s, PERSON])
p += f"""<section class="page-head"><div class="wrap">{c_h}
<span class="eyebrow">Para empresas</span><h1>Antes de um plano, <em>uma consultoria.</em></h1>
<p class="lead">Para fábricas, confeções, empresas têxteis e retalho. Entro na empresa, olho para o que está a travar o crescimento e só depois proponho o caminho.</p>
<div class="btns" style="margin-top:30px"><a class="btn" href="#pedido">Pedir uma consultoria</a></div></div></section>
<div class="wrap narrow"><p class="switch-note">Tens uma marca de moda? <a class="link" href="/marcas-de-moda/">O teu caminho é este →</a></p><div class="tldr"><strong>Em resumo</strong><p>O trabalho de Tânia Silveira com empresas começa sempre por uma consultoria: conhecer a empresa, a equipa, o produto e os números. A partir dessa consultoria é apresentado um plano à medida de cada empresa. Atende presencialmente a partir de Guimarães e online.</p></div></div>
<section><div class="wrap split top">
<div><span class="eyebrow">Como funciona</span><h2>Primeiro percebo. <em>Depois proponho.</em></h2>
<p class="lead">Nenhuma empresa recebe um plano feito antes de eu a conhecer.</p></div>
<div><ol class="steps">
<li><div><b>Primeiro contacto</b><p>Contas-me o que se passa na empresa. Vemos se faz sentido avançar.</p></div></li>
<li><div><b>Consultoria</b><p>Conheço a empresa por dentro, numa <a href="/consultoria-tafeta-360/">Consultoria Tafetá 360</a> ou num formato à medida.</p></div></li>
<li><div><b>Plano</b><p>Apresento o que encontrei e o caminho: um plano à medida ou o <a href="/metodo-fibra/">Método FIBRA</a>.</p></div></li>
<li><div><b>Execução</b><p>Se o plano avançar, acompanho a implementação nos termos definidos.</p></div></li>
</ol></div></div></section>
<section class="dark"><div class="wrap">
<div class="head"><span class="eyebrow">Onde intervenho</span><h2>Do produto <em>à decisão.</em></h2></div>
<div class="pillars">
<div><b>Coleção e vendas</b><p>Que produto faz sentido, o que vende, o que fica parado.</p></div>
<div><b>Custo e preço</b><p>Custos reais, preços com critério, margem que aguenta a estrutura.</p></div>
<div><b>Mercado têxtil</b><p>Posicionamento, clientes e parceiros certos para a fase da empresa.</p></div>
<div><b>Processos e IA</b><p>Rotinas, ferramentas e uso de IA onde poupa tempo. A IA acelera. O critério vem da fábrica.</p></div>
</div></div></section>
<section><div class="wrap split">
<div><span class="eyebrow">Porquê comigo</span><h2>Falo a língua <em>da fábrica e da marca.</em></h2>
<figure class="photo">{pic("mostruario-tecidos-ficha-tecnica", "Mãos a escolher tecidos num mostruário, ao lado de esboços técnicos")}</figure></div>
<div><p>São {ANOS} anos dentro da indústria têxtil: produção, planeamento, produto, fornecedores e gestão comercial. Sei o que acontece entre o tecido e a cliente, e onde as empresas perdem margem sem dar por isso.</p>
<p>Não trago modelos de consultora grande aplicados a frio. Trago critério de quem já esteve no chão de fábrica.</p></div>
</div></section>
<section class="alt" id="pedido"><div class="wrap split top">
<div><span class="eyebrow">Pedir uma consultoria</span><h2>Bora fazer <em>acontecer?</em></h2>
<p class="lead">Conta-me um pouco sobre a empresa. Respondo pessoalmente.</p></div>
<form class="form" name="empresas" method="POST" action="/obrigada/" data-netlify="true" netlify-honeypot="website">
<input type="hidden" name="form-name" value="empresas">
<p class="hp"><label>Não preencher <input name="website"></label></p>
<div><label for="e-nome">Nome</label><input id="e-nome" name="nome" required autocomplete="name"></div>
<div><label for="e-empresa">Empresa</label><input id="e-empresa" name="empresa" required autocomplete="organization"></div>
<div><label for="e-cargo">Cargo</label><input id="e-cargo" name="cargo" autocomplete="organization-title"></div>
<div><label for="e-email">Email</label><input id="e-email" name="email" type="email" required autocomplete="email"></div>
<div><label for="e-tel">Telefone</label><input id="e-tel" name="telefone" type="tel" autocomplete="tel"></div>
<div><label for="e-tipo">Tipo de empresa</label><select id="e-tipo" name="tipo"><option>Fábrica ou confeção</option><option>Empresa têxtil</option><option>Retalho</option><option>Outra</option></select></div>
<div><label for="e-msg">O que se passa na empresa?</label><textarea id="e-msg" name="mensagem" required></textarea></div>
<p style="font-size:13px;color:var(--muted);margin:0">Ao enviar, aceitas a <a href="/politica-de-privacidade/">política de privacidade</a>.</p>
<div><button class="btn" type="submit">Pedir consultoria</button></div>
</form></div></section>
<section><div class="wrap narrow"><div class="head"><span class="eyebrow">Perguntas frequentes</span><h2>O que as empresas <em>me perguntam.</em></h2></div>{f_h}</div></section>
""" + FOOT
write("/empresas/", p, "0.9")


# =====================================================================
# FERRAMENTAS
# =====================================================================
QUIZ = {
    "stage": {"text": "Em que fase está a tua marca?", "options": [
        {"value": "inicio", "label": "Ainda não lancei, ou lancei há pouco"},
        {"value": "operacao", "label": "Já vendo, mas com muito esforço e pouca margem"},
        {"value": "escala", "label": "Vendo bem, mas quero afinar e crescer com precisão"}]},
    "statements": [
        {"area": "produto", "text": "Crio peças novas porque gosto delas, não porque a coleção precisa delas."},
        {"area": "margem", "text": "Defino o preço a olhar para a concorrência, não para os meus custos."},
        {"area": "posicionamento", "text": "Se tapasse o logótipo, a minha marca podia ser confundida com outra."},
        {"area": "decisao", "text": "Mudo de direção sempre que algo não vende como esperava."},
        {"area": "produto", "text": "Não sei quais são as peças que realmente pagam a coleção."},
        {"area": "margem", "text": "Faço descontos para conseguir vender."},
        {"area": "posicionamento", "text": "Não consigo explicar numa frase para quem é a minha marca."},
        {"area": "decisao", "text": "Tomo as decisões importantes por impulso, sem um critério definido."}],
    "answers": [{"value": 2, "label": "Sim"}, {"value": 1, "label": "Às vezes"}, {"value": 0, "label": "Não"}],
    "labels": {"produto": "Produto", "margem": "Margem", "posicionamento": "Posicionamento", "decisao": "Decisão"},
    "services": {
        "fibra": {"name": "Método FIBRA", "href": "/metodo-fibra/", "why": "O que encontraste aqui pede estrutura e acompanhamento, não um ajuste pontual."},
        "tafeta": {"name": "Consultoria Tafetá 360", "href": "/consultoria-tafeta-360/", "why": "A base existe. Uma intervenção focada chega para corrigir e afinar."}},
    "results": {
        "produto": {"title": "O teu gargalo está no produto.", "text": "A coleção cresce por gosto, não por lógica. Há peças a ocupar stock e orçamento sem pagar o lugar que têm. Sem saber o que vende e porquê, cada coleção nova é uma aposta.",
                    "actions": ["Lista as peças da última coleção por unidades vendidas e por margem. As de cima dizem-te onde está a marca.", "Define a função de cada peça antes de a desenhar: entrada, margem ou imagem.", "Corta o que não tem função. Menos referências, mais critério."]},
        "margem": {"title": "O teu gargalo está na margem.", "text": "Vendes, mas o dinheiro não fica. Preço definido pela concorrência e descontos para escoar são sinal de que o custo real nunca foi feito até ao fim.",
                   "actions": ["Faz a conta completa por peça: produção, aviamentos, amostras, portes, comissões e devoluções.", "Revê o preço a partir do custo real, não do que os outros cobram.", "Trava os descontos permanentes. Desconto sem estratégia ensina a cliente a esperar."]},
        "posicionamento": {"title": "O teu gargalo está no posicionamento.", "text": "A marca existe, mas não se distingue. Quando a cliente não percebe porque és tu, a decisão dela passa a ser o preço.",
                           "actions": ["Escreve numa frase: para quem é, que problema resolve, porque és tu. Se não cabe numa frase, ainda não está claro.", "Confirma que produto, preço e comunicação dizem a mesma coisa.", "Deixa de falar para toda a gente. Uma cliente bem definida vende mais do que um público largo."]},
        "decisao": {"title": "O teu gargalo está na decisão.", "text": "Há esforço, mas não há critério. Mudar de direção a cada venda fraca não é flexibilidade. É falta de estrutura para decidir.",
                    "actions": ["Define 3 critérios fixos para aprovar qualquer decisão de coleção, preço ou investimento.", "Dá tempo às decisões antes de as mudar. Uma coleção não se avalia em duas semanas.", "Separa o urgente do estrutural. Reserva tempo na semana só para o estrutural."]},
        "solida": {"title": "A tua base está sólida.", "text": "Não há um gargalo evidente. O próximo passo é afinar com precisão para crescer sem perder margem nem controlo.",
                   "actions": ["Confirma a margem real das tuas 5 peças mais vendidas.", "Revê se a coleção seguinte mantém a lógica que está a resultar.", "Identifica a próxima decisão estrutural e trata-a antes de ser urgente."]}},
}

def tool_schema(path, name, desc):
    return {"@type": "WebApplication", "name": name, "url": SITE + path, "description": desc, "applicationCategory": "BusinessApplication",
            "operatingSystem": "Web", "inLanguage": "pt-PT", "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}, "author": {"@id": SITE + "/#tania"}}

# Calculadora
c_h, c_s = crumbs([("Ferramentas", "/ferramentas/"), ("Calculadora de margem", "/calculadora-de-margem/")])
calc_faq = [("Como se calcula a margem de uma peça de roupa?", "Margem = (preço recebido sem IVA − custo total) ÷ preço recebido sem IVA. O custo total inclui produção, aviamentos, amostras divididas pelas unidades, portes, taxas de pagamento, comissões e devoluções."),
            ("Que margem deve ter uma marca de roupa?", "A calculadora usa 60% como referência de trabalho para venda direta à cliente final. Venda por grosso, consignação e marketplaces têm outra conta. A margem certa é a que paga a estrutura da tua marca.")]
f_h, f_s = faq_block(calc_faq)
CF = [("Custo da peça", [("producao", "Produção por peça", "Tecido + confeção", "€", "0.1", 18), ("aviamentos", "Aviamentos e embalagem", "Etiquetas, botões, saco, caixa", "€", "0.1", 2.5),
                         ("amostras", "Amostras e desenvolvimento", "Total gasto neste modelo", "€", "10", 600), ("unidades", "Unidades produzidas", "Para dividir o desenvolvimento", "un.", "1", 200)]),
      ("Custos de vender", [("portes", "Portes por envio", "O que pagas tu, não a cliente", "€", "0.1", 4.5), ("taxas", "Taxas de pagamento", "Stripe, MB Way, PayPal…", "%", "0.1", 2.5),
                            ("comissoes", "Comissões", "Marketplace, loja, afiliados", "%", "1", 0), ("devolucoes", "Taxa de devoluções", "Em cada 100 vendas, quantas voltam", "%", "1", 8)]),
      ("Preço", [("pvp", "PVP com IVA", "O preço que a cliente vê", "€", "1", 79), ("desconto", "Desconto médio", "Média real, com saldos e códigos", "%", "1", 10), ("iva", "IVA", "23% no continente", "%", "1", 23)])]
fields = "".join(f'<fieldset class="cgroup"><legend>{g}</legend><div class="cgrid">' + "".join(
    f'<div><label for="c-{k}">{lab}</label><div class="cin"><input id="c-{k}" data-k="{k}" type="number" inputmode="decimal" min="0" step="{st}" value="{dv}" aria-describedby="c-{k}-h"><span>{suf}</span></div><small id="c-{k}-h">{h}</small></div>'
    for k, lab, h, suf, st, dv in fs) + '</div></fieldset>' for g, fs in CF)
p = head("/calculadora-de-margem/", "Calculadora de margem para marcas de roupa · Tânia Silveira",
         "Calcula a margem real de uma peça de roupa: produção, aviamentos, amostras, portes, taxas, devoluções, descontos e IVA. Grátis, feita por uma estrategista têxtil.",
         [tool_schema("/calculadora-de-margem/", "Calculadora de margem para marcas de roupa", "Calcula a margem real por peça de roupa, com IVA, descontos, portes, taxas e devoluções."), c_s, f_s])
p += f"""<section class="page-head"><div class="wrap">{c_h}
<span class="eyebrow">Ferramenta grátis</span><h1>Calculadora de <em>margem real.</em></h1>
<p class="lead">A margem que pensas que tens e a que tens de facto raramente são a mesma. Mete os números de uma peça e vê para onde vai o dinheiro.</p></div></section>
<section style="padding-top:0"><div class="wrap calc" id="calc">
<form class="cform" onsubmit="return false" aria-label="Dados da peça">{fields}</form>
<div class="cres" aria-live="polite">
<div class="cbig"><span class="eyebrow">Margem real por peça</span>
<div class="gauge" id="r-gauge"><i></i></div>
<b id="r-pct" class="big">0%</b><p id="r-eur"></p>
<dl><div><dt>Recebes de facto</dt><dd id="r-recebes"></dd></div><div><dt>Custa-te de facto</dt><dd id="r-custa"></dd></div>
<div><dt>PVP ÷ custo da peça</dt><dd id="r-mult"></dd></div><div><dt>PVP para 60% de margem</dt><dd id="r-alvo"></dd></div></dl></div>
<div id="r-verdict" class="verdict"></div>
<div class="cbox"><b>Para onde vai o dinheiro</b><ul id="r-bars" class="bars"></ul><small>Em percentagem do que recebes por peça, sem IVA e com o desconto médio.</small></div>
<div class="cbox"><p>Os 60% são uma referência de trabalho para venda direta à cliente final. A calculadora mostra os números. A decisão sobre o que fazer com eles é estratégica.</p>
<a class="btn" href="/consultoria-tafeta-360/">Rever preço e margem comigo</a></div>
</div></div></section>
<section class="alt"><div class="wrap narrow"><div class="head"><span class="eyebrow">Perguntas frequentes</span><h2>Sobre <em>margem.</em></h2></div>{f_h}
<p style="margin-top:24px"><a class="link" href="/guias/como-calcular-preco-e-margem-de-uma-peca-de-roupa/">Ler o guia completo de preço e margem →</a></p></div></section>
""" + FOOT
write("/calculadora-de-margem/", p, "0.9")

# Autodiagnóstico
c_h, c_s = crumbs([("Ferramentas", "/ferramentas/"), ("Autodiagnóstico", "/autodiagnostico/")])
p = head("/autodiagnostico/", "Autodiagnóstico para marcas de moda · Tânia Silveira",
         "9 perguntas, 2 minutos. Descobre se o que trava a tua marca de moda é o produto, a margem, o posicionamento ou a decisão, e o que fazer primeiro.",
         [tool_schema("/autodiagnostico/", "Autodiagnóstico para marcas de moda", "Questionário de 9 perguntas que identifica o gargalo de uma marca de moda."), c_s])
p += f"""<section class="page-head"><div class="wrap narrow">{c_h}
<span class="eyebrow">Ferramenta grátis · 2 minutos</span><h1>Onde está o <em>gargalo</em> da tua marca?</h1>
<p class="lead">9 perguntas. Responde com verdade, não com o que gostavas que fosse. No fim, vês o que está a travar a marca e os primeiros 3 passos.</p></div></section>
<section style="padding-top:0"><div class="wrap narrow">
<div id="quiz" class="quiz">
<div class="qtop"><span id="quiz-count">Pergunta 1 de 9</span><button type="button" id="quiz-back" class="linkbtn" hidden>← Voltar</button></div>
<div class="qbar"><i id="quiz-bar"></i></div>
<div id="quiz-box" class="qbox"><noscript>Ativa o JavaScript para fazer o autodiagnóstico.</noscript></div>
</div>
<div id="quiz-result" hidden>
<div class="qcard"><span class="eyebrow">O teu resultado</span><h2 id="qr-title"></h2><p id="qr-text" class="lead"></p><ul id="qr-bars" class="bars big"></ul>
<small>Quanto maior a barra, maior o peso dessa área no que está a travar a marca.</small></div>
<div class="qcard"><h3>Os teus primeiros 3 passos</h3><ol id="qr-actions" class="qsteps"></ol>
<p id="qr-margem" hidden><a class="btn ghost" href="/calculadora-de-margem/">Calcular a margem real</a></p>
<p class="note">Este diagnóstico aponta a direção. Não decide por ti. Quem decide é quem conhece o negócio por dentro.</p></div>
<div class="qcard dark"><span class="eyebrow">Recomendo</span><h2 id="qr-svc"></h2><p id="qr-why"></p>
<div class="btns"><a id="qr-link" class="btn light" href="/metodo-fibra/">Ver</a><a class="btn light" href="/diagnostico-alinhavar/">Pedir o Diagnóstico Alinhavar</a></div></div>
<form class="qcard form" id="qr-form" name="autodiagnostico" method="POST" data-netlify="true" netlify-honeypot="bot-field" style="max-width:none">
<input type="hidden" name="form-name" value="autodiagnostico"><input type="hidden" name="fase"><input type="hidden" name="gargalo"><input type="hidden" name="servico_recomendado"><input type="hidden" name="pontuacoes">
<p class="hp"><label>Não preencher <input name="bot-field"></label></p>
<h3>Queres falar sobre este resultado?</h3><p>Deixa os teus dados. Recebo o teu diagnóstico e respondo por email.</p>
<div><label for="q-nome">Nome</label><input id="q-nome" name="nome" required autocomplete="name"></div>
<div><label for="q-email">Email</label><input id="q-email" name="email" type="email" required autocomplete="email"></div>
<div><label for="q-marca">Marca (nome ou Instagram)</label><input id="q-marca" name="marca"></div>
<label class="chk"><input type="checkbox" name="consentimento" value="sim" required><span>Aceito que os meus dados sejam usados para responder a este pedido, conforme a <a href="/politica-de-privacidade/">política de privacidade</a>.</span></label>
<div class="btns"><button class="btn" type="submit">Enviar o meu diagnóstico</button><button class="btn ghost" type="button" id="qr-restart">Refazer</button></div>
<p id="qr-msg" role="status" style="color:var(--terra);margin:0"></p>
</form></div>
<script type="application/json" id="quiz-data">{json.dumps(QUIZ, ensure_ascii=False)}</script>
</div></section>
""" + FOOT
write("/autodiagnostico/", p, "0.9")


# Guia grátis (lead magnet)
c_h, c_s = crumbs([("Ferramentas", "/ferramentas/"), ("Guia grátis", "/guia-10-perguntas/")])
p = head("/guia-10-perguntas/", "As 10 perguntas antes de produzires uma coleção · Guia grátis",
         "Guia grátis em PDF: as 10 perguntas que uma marca de moda tem de responder antes de produzir uma coleção. Produto, custo, margem, fornecedor e prazos.",
         [c_s, {"@type": "DigitalDocument", "name": "As 10 perguntas antes de produzires uma coleção", "url": SITE + "/guia-10-perguntas/", "author": {"@id": SITE + "/#tania"}, "inLanguage": "pt-PT", "isAccessibleForFree": True}])
p += f"""<section class="page-head"><div class="wrap split">
<div>{c_h}<span class="eyebrow">Guia grátis · PDF</span><h1>As 10 perguntas <em>antes de produzires uma coleção.</em></h1>
<p class="lead">Cada pergunta vem de um erro real: produções perdidas, stock parado, margens que não existiam. Responde a todas antes de pagares a primeira amostra.</p>
<ul class="glist"><li>Produto e cliente: 4 perguntas</li><li>Custo, preço e margem: 3 perguntas</li><li>Fornecedor e produção: 3 perguntas</li></ul>
{guia_form("pagina")}</div>
<div class="gcover" aria-hidden="true"><div class="gpaper"><span>Guia grátis · Tânia Silveira</span><b>As 10 perguntas</b><i>antes de produzires uma coleção</i><em>Do chão de fábrica, para a tua marca.</em></div></div>
</div></section>""" + FOOT
write("/guia-10-perguntas/", p, "0.8")

# Ferramentas hub
c_h, c_s = crumbs([("Ferramentas", "/ferramentas/")])
p = head("/ferramentas/", "Ferramentas para marcas de moda · Tânia Silveira",
         "Ferramentas para marcas de moda: calculadora de margem real, autodiagnóstico da marca e lista estratégica de fornecedores têxteis em Portugal.",
         [c_s, {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + u} for i, u in enumerate(["/calculadora-de-margem/", "/autodiagnostico/", "/lista-estrategica-de-fornecedores/"])]}])
p += f"""<section class="page-head"><div class="wrap">{c_h}
<span class="eyebrow">Ferramentas</span><h1>Decide com <em>números,</em> não com palpites.</h1>
<p class="lead">Três ferramentas grátis e uma lista paga. Para usares por tua conta, quando quiseres.</p></div></section>
<section style="padding-top:0"><div class="wrap"><div class="cards two">
<a class="card" href="/calculadora-de-margem/"><span class="tag">Grátis · 2 minutos</span><h3>Calculadora de margem real</h3><p>Produção, aviamentos, portes, taxas, devoluções, descontos e IVA. Vês quanto ganhas de facto por peça e o preço certo para 60% de margem.</p><span class="go">Fazer a conta →</span></a>
<a class="card" href="/autodiagnostico/"><span class="tag">Grátis · 9 perguntas</span><h3>Autodiagnóstico da marca</h3><p>Produto, margem, posicionamento ou decisão: descobre o que está a travar a tua marca e os primeiros 3 passos.</p><span class="go">Começar →</span></a>
<a class="card" href="/guia-10-perguntas/"><span class="tag">Grátis · PDF</span><h3>As 10 perguntas antes de produzir</h3><p>O guia para responder antes de pagares a primeira amostra. Produto, custo, margem, fornecedor e prazos.</p><span class="go">Receber o guia →</span></a>
<a class="card" href="/lista-estrategica-de-fornecedores/"><span class="tag">Desde 49 €</span><h3>Lista Estratégica de Fornecedores</h3><p>Contactos do setor têxtil para revenda e para criar produto próprio, organizados por categoria.</p><span class="go">Ver a lista →</span></a>
</div></div></section>
{final_cta()}""" + FOOT
write("/ferramentas/", p, "0.8")


# =====================================================================
# MARCAS DE MODA (hub)
# =====================================================================
c_h, c_s = crumbs([("Marcas de moda", "/marcas-de-moda/")])
mf_h, mf_s = faq_block([
    ("Por onde começo?", "Se ainda não tens a marca na rua, pela <a href=\"/lista-estrategica-de-fornecedores/\">Lista de Fornecedores</a> e pelo <a href=\"/guia-10-perguntas/\">guia das 10 perguntas</a>. Se já vendes e não sabes o que te trava, pelo <a href=\"/diagnostico-alinhavar/\">Diagnóstico Alinhavar</a>."),
    ("Qual a diferença entre a Tafetá 360 e o Método FIBRA?", "A Tafetá 360 é uma intervenção pontual: 2 horas e 1 hora de seguimento ao fim de um mês, para afinar uma marca que já funciona. O Método FIBRA são 6 meses lado a lado, para estruturar a marca inteira."),
    ("Tenho uma empresa têxtil, não uma marca. É aqui?", "Não. O teu caminho é o das <a href=\"/empresas/\">empresas</a>: começa por uma consultoria e segue com um plano à medida."),
])
p = head("/marcas-de-moda/", "Estratégia para marcas de moda · Tânia Silveira",
         f"O caminho para quem lidera uma marca de moda: começar com base, encontrar o que trava a marca, afinar preço e margem, ou estruturar tudo em 6 meses com o Método FIBRA. {ANOS} anos de chão de fábrica.",
         [c_s, mf_s, {"@type": "OfferCatalog", "name": "Serviços para marcas de moda", "itemListElement": [{"@id": SITE + u + "#servico"} for u in ["/diagnostico-alinhavar/", "/consultoria-tafeta-360/", "/metodo-fibra/"]]}, PERSON])
p += f"""<section class="page-head"><div class="wrap split">
<div>{c_h}<span class="eyebrow">Caminho 01 · Para marcas de moda</span><h1>A tua marca, <em>com estrutura.</em></h1>
<p class="lead">Lideras a marca e decides tudo, com ou sem equipa. Trabalho coleção, preço, margem, posicionamento e decisão, para cresceres com previsibilidade.</p>
<div class="btns" style="margin-top:28px"><a class="btn" href="/autodiagnostico/">Fazer o autodiagnóstico</a><a class="btn ghost" href="/diagnostico-alinhavar/">Pedir o Diagnóstico Alinhavar</a></div>
<p class="switch-note" style="margin-top:22px">Tens uma empresa têxtil? <a class="link" href="/empresas/">O teu caminho é este →</a></p></div>
<figure class="portrait" style="max-width:420px">{pic("moodboard-colecao-moda", "Moodboards e esboços de coleção de uma marca de moda", lazy=False, sizes="(max-width:860px) 90vw, 36vw")}</figure>
</div></section>
<section class="alt"><div class="wrap">
<div class="head"><span class="eyebrow">Em que fase estás?</span><h2>Cada fase tem <em>o seu ponto de entrada.</em></h2></div>
<div class="phases">
<div class="ph rise"><span class="n">01</span><h3>Tenho a ideia, falta o caminho.</h3><p>Ainda não lançaste, ou lançaste há pouco. Precisas de fornecedores, de quantidades certas e de um preço que dê margem.</p>
<p class="rec"><b>Começa por:</b> <a href="/lista-estrategica-de-fornecedores/">Lista de Fornecedores</a> · <a href="/guia-10-perguntas/">Guia grátis</a> · <a href="/guias/revenda-ou-marca-propria/">Revenda ou marca própria?</a></p></div>
<div class="ph rise"><span class="n">02</span><h3>Já vendo, mas fica pouco.</h3><p>Trabalhas o dia inteiro, dependes de descontos e a conta não fecha. O problema está na margem, no produto ou no posicionamento.</p>
<p class="rec"><b>Começa por:</b> <a href="/diagnostico-alinhavar/">Diagnóstico Alinhavar</a> · <a href="/calculadora-de-margem/">Calculadora de margem</a> · <a href="/consultoria-tafeta-360/">Tafetá 360</a></p></div>
<div class="ph rise"><span class="n">03</span><h3>Cresci e virei o gargalo.</h3><p>A marca vende, mas depende de ti para tudo. Precisas de estrutura para escalar sem perder o controlo.</p>
<p class="rec"><b>Começa por:</b> <a href="/metodo-fibra/">Método FIBRA</a>, 6 meses lado a lado</p></div>
</div></div></section>
<section class="journeys"><div class="wrap">
<div class="head" style="text-align:center;margin:0 auto clamp(30px,4vw,50px)"><span class="eyebrow">Para marcas de moda · Serviços</span><h2>Quatro caminhos. <em>Cada um resolve um problema.</em></h2>
<p class="lead" style="margin:0 auto">Juntos, formam <span class="ring-word">a estrutura completa</span> de uma marca de moda.</p></div>
<div class="jps"><article class="jp" data-j="0" tabindex="0" aria-expanded="false">
<div class="jp-bg">{pic("tania-silveira-amostras-tecido", "", sizes="(max-width:860px) 92vw, 60vw")}</div>
<span class="jp-n">I</span><span class="jp-v">Lista de Fornecedores</span>
<div class="jp-body"><span class="tag">Começar</span><h3>Lista de Fornecedores</h3><p class="jq">Com quem produzo a minha marca?</p><p>Contactos do setor têxtil para revenda e para criar produto próprio, organizados por categoria. O ponto de partida para quem tem a ideia e falta o caminho.</p>
<div class="jp-foot"><span class="jp-price">Desde 49 €</span><a class="btn light" href="/lista-estrategica-de-fornecedores/">Ver a lista</a></div></div></article><article class="jp" data-j="1" tabindex="0" aria-expanded="false">
<div class="jp-bg">{pic("tania-silveira-estrategista-moda", "", sizes="(max-width:860px) 92vw, 60vw")}</div>
<span class="jp-n">II</span><span class="jp-v">Diagnóstico Alinhavar</span>
<div class="jp-body"><span class="tag">Análise · 30 min</span><h3>Diagnóstico Alinhavar</h3><p class="jq">O que está a travar a minha marca?</p><p>Uma sessão para nomear o gargalo real: produto, margem, posicionamento ou decisão. Sais a saber o que decidir primeiro.</p>
<div class="jp-foot"><span class="jp-price">Por candidatura</span><a class="btn light" href="/diagnostico-alinhavar/">Pedir o diagnóstico</a></div></div></article><article class="jp" data-j="2" tabindex="0" aria-expanded="false">
<div class="jp-bg">{pic("mostruario-tecidos-ficha-tecnica", "", sizes="(max-width:860px) 92vw, 60vw")}</div>
<span class="jp-n">III</span><span class="jp-v">Consultoria Tafetá 360</span>
<div class="jp-body"><span class="tag">Consultoria · 2h + 1h</span><h3>Consultoria Tafetá 360</h3><p class="jq">Onde afino para crescer com precisão?</p><p>Para marcas que já vendem. Duas horas para corrigir falhas de produto, margem e estratégia comercial, e uma hora de seguimento ao fim de um mês.</p>
<div class="jp-foot"><span class="jp-price">2 sessões</span><a class="btn light" href="/consultoria-tafeta-360/">Conhecer a Tafetá 360</a></div></div></article><article class="jp on" data-j="3" tabindex="0" aria-expanded="true">
<div class="jp-bg">{pic("moodboard-colecao-moda", "", sizes="(max-width:860px) 92vw, 60vw")}</div>
<span class="jp-n">IV</span><span class="jp-v">Método FIBRA</span>
<div class="jp-body"><span class="tag">Serviço principal · 6 meses</span><h3>Método FIBRA</h3><p class="jq">Como estruturo a marca inteira?</p><p>Doze sessões 1:1 durante seis meses. Mentalidade, produto e digital a funcionar como um só sistema, lado a lado comigo.</p>
<div class="jp-foot"><span class="jp-price">Por candidatura</span><a class="btn light" href="/metodo-fibra/">Conhecer o FIBRA</a></div></div></article></div></div></section>
<section class="alt"><div class="wrap"><div class="head"><span class="eyebrow">Casos reais</span><h2>Marcas que <em>já passaram por cá.</em></h2></div>{casos_html()}</div></section>
{feedbacks_html()}
<section><div class="wrap narrow"><div class="head"><span class="eyebrow">Perguntas frequentes</span><h2>Antes de <em>avançares.</em></h2></div>{mf_h}</div></section>
{final_cta()}""" + FOOT
write("/marcas-de-moda/", p, "0.95")


# =====================================================================
# CANDIDATURA AO DIAGNÓSTICO
# =====================================================================
def radios(name, opts):
    return '<div class="cd-radio" role="radiogroup">' + "".join(
        f'<label><input type="radio" name="{name}" value="{e(o)}" required><span>{e(o)}</span></label>' for o in opts) + '</div>'
c_h, c_s = crumbs([("Marcas de moda", "/marcas-de-moda/"), ("Diagnóstico Alinhavar", "/diagnostico-alinhavar/"), ("Candidatura", "/diagnostico-alinhavar/candidatura/")])
p = head("/diagnostico-alinhavar/candidatura/", "Candidatura ao Diagnóstico Alinhavar · Tânia Silveira",
         "Candidata-te ao Diagnóstico Alinhavar: sessão estratégica gratuita de 30 minutos para marcas de moda e negócios têxteis, com Tânia Silveira.",
         [c_s])
p += f"""<section class="hero2 cd-hero"><div class="wrap h2grid">
<div class="h2text">{c_h.replace('class="crumbs"','class="crumbs light"')}
<span class="ref">Candidatura · Sessão gratuita · 30 minutos</span>
<h1>Diagnóstico Alinhavar. <em>Antes de mudar tudo, percebe o que está errado.</em></h1>
<p class="lead">Para quem lidera marcas de moda e empresas têxteis que já estão a operar e não sabem o que trava o crescimento. Leio cada candidatura antes de dizer que sim.</p>
<ul class="cd-what"><li><b>1</b>Respondes a esta candidatura. Leva 3 minutos.</li><li><b>2</b>Leio e, se fizer sentido, envio-te o link para marcares.</li><li><b>3</b>Em 30 minutos, nomeamos o gargalo real da tua marca.</li></ul>
</div>
<form class="cd" id="cand" name="candidatura-diagnostico" method="POST" data-netlify="true" netlify-honeypot="bot-field" data-api="{AGENDA_API}">
<input type="hidden" name="form-name" value="candidatura-diagnostico"><input type="hidden" name="tipo" value="diagnostico"><input type="hidden" name="telemovel">
<p class="hp"><label>Não preencher <input name="bot-field"></label></p>
<ol class="cd-prog" aria-hidden="true"><li class="on">Tu</li><li>A marca</li><li>O desafio</li><li>Enviado</li></ol>
<fieldset class="cd-step"><legend>Sobre ti</legend>
<label>Nome<input name="nome" required autocomplete="name"></label>
<label>Email<input name="email" type="email" required autocomplete="email"></label>
<label>Telemóvel<span class="cd-tel"><select name="indicativo" aria-label="Indicativo"><option>+351</option><option>+34</option><option>+55</option><option>+44</option><option>+33</option><option>+41</option><option>+352</option><option>+1</option></select><input name="tel" type="tel" required autocomplete="tel-national" inputmode="tel"></span></label>
<div class="cd-nav"><button class="btn" type="button" data-next>Continuar</button></div></fieldset>
<fieldset class="cd-step" hidden><legend>A tua marca</legend>
<label>Instagram da marca<input name="instagram" required placeholder="@amarca"></label>
<label>Site (se tiveres)<input name="site" type="url" placeholder="https://"></label>
<p class="cd-q">Em que fase está a marca?</p>{radios("fase", ["Ainda não lancei, ou lancei há pouco", "Já vendo, mas fica pouco", "Vendo bem, mas a marca depende de mim para tudo"])}
<p class="cd-q">Faturação média mensal da marca</p>{radios("faturacao", ["0 € a 500 €", "500 € a 1.000 €", "1.000 € a 3.000 €", "3.000 € a 5.000 €", "Mais de 5.000 €"])}
<div class="cd-nav"><button class="btn ghost" type="button" data-prev>Voltar</button><button class="btn" type="button" data-next>Continuar</button></div></fieldset>
<fieldset class="cd-step" hidden><legend>O desafio</legend>
<label>O que sentes que está a travar a tua marca?<textarea name="trava" rows="3" required></textarea></label>
<label>O que já tentaste para resolver?<textarea name="tentou" rows="2"></textarea></label>
<label>Porque é que agora é a altura certa?<textarea name="agora" rows="2"></textarea></label>
<label class="chk"><input type="checkbox" name="consentimento" value="sim" required><span>Aceito que os meus dados sejam usados para responder a esta candidatura, conforme a <a href="/politica-de-privacidade/">política de privacidade</a>.</span></label>
<div class="cd-nav"><button class="btn ghost" type="button" data-prev>Voltar</button><button class="btn" type="submit">Enviar candidatura</button></div>
<p class="cd-msg" role="status"></p></fieldset>
<div class="cd-step cd-done" hidden><span class="bk-ok" aria-hidden="true">✓</span><b>Candidatura enviada.</b>
<p>Recebi a tua candidatura em contacto@taniasilveira.pt. Leio-a com atenção e respondo-te nos próximos dias.</p>
<p>Enquanto esperas, faz a conta à tua margem.</p><a class="btn ghost" href="/calculadora-de-margem/">Abrir a calculadora</a></div>
</form>
</div></section>""" + FOOT
write("/diagnostico-alinhavar/candidatura/", p, "0.7")


# =====================================================================
# PALESTRAS
# =====================================================================
TEMAS = [
    ("Do chão de fábrica à marca", "Porque é que tantas marcas portuguesas ficam pelo caminho, e o que as que crescem decidem de forma diferente. Com casos reais, sem nomes.", "Marcas · Escolas · Eventos de moda"),
    ("Margem antes de Instagram", "A conta que as marcas de moda não fazem: custo real, preço, descontos e devoluções. O público sai com a calculadora feita.", "Empreendedores · Incubadoras"),
    ("Produzir em Portugal", "Como escolher e trabalhar com fornecedores têxteis: quantidades mínimas, amostras, ficha técnica, prazos. Os erros que custam coleções inteiras.", "Marcas · Escolas · Associações"),
    ("Estrutura antes do crescimento", "Decidir como CEO numa marca pequena: critérios, prioridades e o que deixar de fazer para a marca deixar de depender de ti.", "Empreendedores · Redes de negócio"),
    ("A IA acelera. O critério vem da fábrica.", "O que a inteligência artificial já faz bem no têxtil e na moda, e onde a decisão continua a ser humana. Para quem quer usar IA sem perder o chão.", "Empresas têxteis · Eventos de negócio"),
]
FORMATOS = [("Palestra", "45 a 60 minutos", "Para eventos, conferências e feiras. Uma ideia forte, histórias reais e perguntas no fim."),
            ("Workshop prático", "2 a 3 horas", "O público trabalha com os números da própria marca. Sai com decisões tomadas, não só com notas."),
            ("Aula ou masterclass", "1h30 a 3 horas", "Para escolas de moda, cursos e incubadoras. Do conceito ao chão de fábrica."),
            ("Formação para equipas", "À medida", "Para empresas têxteis: produto, custo, preço e decisão, com a equipa inteira na sala.")]
c_h, c_s = crumbs([("Palestras", "/palestras/")])
pf_h, pf_s = faq_block([
    ("Fazes palestras online?", "Sim. Presencial em todo o país e online. Presencial no Norte, a partir de Guimarães, com mais facilidade."),
    ("Adaptas o tema ao evento?", "Sempre. Os temas são um ponto de partida. Antes de cada palestra falo com a organização sobre o público e o objetivo."),
    ("Quanto custa?", "Depende do formato, da duração e do local. Envia o pedido com os dados do evento e respondo com uma proposta."),
])
temas = "".join(f'<article class="tema rise"><span class="tn">{i+1:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p><span class="tp">{e(pub)}</span></article>' for i, (t, d, pub) in enumerate(TEMAS))
formatos = "".join(f'<div class="fmt"><b>{e(n)}</b><span>{e(dur)}</span><p>{e(d)}</p></div>' for n, dur, d in FORMATOS)
p = head("/palestras/", "Palestras e workshops sobre moda e têxtil · Tânia Silveira",
         f"Palestras, workshops e aulas de Tânia Silveira sobre marcas de moda, margem, produção em Portugal e indústria têxtil. {ANOS} anos de chão de fábrica. Para eventos, escolas, associações e empresas.",
         [c_s, pf_s, service_schema("/palestras/", "Palestras e workshops sobre moda e têxtil", "Palestras, workshops, aulas e formação para equipas sobre marcas de moda, margem, produção em Portugal e indústria têxtil.", {"serviceType": "Palestras e formação"}), PERSON])
p += f"""<section class="hero2 pal-hero"><div class="wrap h2grid">
<div class="h2text">{c_h.replace('class="crumbs"','class="crumbs light"')}
<span class="ref">Palestras · Workshops · Aulas · Formação</span>
<h1>Do chão de fábrica <em>para o palco.</em></h1>
<p class="lead">Falo de marcas de moda e de indústria têxtil como quem lá esteve: produção, margem, fornecedores e decisão. Sem teoria, sem frases feitas. O público sai a saber o que fazer na segunda-feira.</p>
<div class="btns"><a class="btn light" href="#pedido">Convidar a Tânia</a><a class="btn outline-light" href="#temas">Ver os temas</a></div>
</div>
<figure class="h2media"><div class="ruler" aria-hidden="true"><span>0</span><span>10</span><span>20</span><span>30</span><span>40</span><span>cm</span></div>
<video class="h2video" autoplay muted loop playsinline preload="metadata" poster="/assets/video/v3-poster.jpg" aria-label="Tânia Silveira a rever materiais de trabalho">
<source src="/assets/video/v3.webm" type="video/webm"><source src="/assets/video/v3.mp4" type="video/mp4"></video>
<figcaption class="care"><b>No palco</b><span>{ANOS} anos de fábrica</span><span>Casos reais</span><span>Zero teoria</span><small>Presencial e online</small></figcaption></figure>
</div></section>
<section id="temas"><div class="wrap">
<div class="head"><span class="eyebrow">Temas</span><h2>Cinco conversas <em>que mudam decisões.</em></h2>
<p class="lead">Cada tema adapta-se ao público e ao evento. Se precisas de outro ângulo, falamos.</p></div>
<div class="temas">{temas}</div></div></section>
<section class="dark"><div class="wrap">
<div class="head"><span class="eyebrow">Formatos</span><h2>Do palco <em>à sala de formação.</em></h2></div>
<div class="fmts">{formatos}</div></div></section>
<section class="alt"><div class="wrap split">
<div><span class="eyebrow">Para quem</span><h2>Quem me <em>convida.</em></h2></div>
<ul class="pal-who"><li>Eventos e feiras de moda</li><li>Escolas de moda, cursos e universidades</li><li>Associações empresariais e do têxtil</li><li>Incubadoras e programas de empreendedorismo</li><li>Redes de empreendedores e de empresárias</li><li>Empresas têxteis, para as suas equipas</li></ul>
</div></section>
<section id="pedido"><div class="wrap split top">
<div><span class="eyebrow">Convidar</span><h2>Bora levar isto <em>ao teu público?</em></h2>
<p class="lead">Conta-me sobre o evento. Respondo com disponibilidade e proposta.</p>
<p class="ag-mail" style="color:var(--muted)">Ou escreve para <a class="link" href="mailto:{EMAIL_AGENDA}">{EMAIL_AGENDA}</a></p></div>
<form class="form" name="palestras" method="POST" action="/obrigada/" data-netlify="true" netlify-honeypot="bot-field">
<input type="hidden" name="form-name" value="palestras"><p class="hp"><label>Não preencher <input name="bot-field"></label></p>
<div><label for="pl-nome">Nome</label><input id="pl-nome" name="nome" required autocomplete="name"></div>
<div><label for="pl-ent">Entidade ou evento</label><input id="pl-ent" name="entidade" required autocomplete="organization"></div>
<div><label for="pl-email">Email</label><input id="pl-email" name="email" type="email" required autocomplete="email"></div>
<div><label for="pl-tel">Telefone</label><input id="pl-tel" name="telefone" type="tel" autocomplete="tel"></div>
<div><label for="pl-fmt">Formato</label><select id="pl-fmt" name="formato">{"".join(f"<option>{e(n)}</option>" for n, _, _ in FORMATOS)}<option>Ainda não sei</option></select></div>
<div><label for="pl-tema">Tema</label><select id="pl-tema" name="tema">{"".join(f"<option>{e(t)}</option>" for t, _, _ in TEMAS)}<option>Outro, à medida</option></select></div>
<div><label for="pl-data">Data prevista</label><input id="pl-data" name="data" placeholder="ex.: março de 2027"></div>
<div><label for="pl-local">Local</label><input id="pl-local" name="local" placeholder="Cidade, ou online"></div>
<div><label for="pl-pub">Público e número de pessoas</label><input id="pl-pub" name="publico" placeholder="ex.: 80 fundadores de marcas"></div>
<div><label for="pl-msg">Mais detalhes</label><textarea id="pl-msg" name="mensagem"></textarea></div>
<p style="font-size:13px;color:var(--muted);margin:0">Ao enviar, aceitas a <a href="/politica-de-privacidade/">política de privacidade</a>.</p>
<div><button class="btn" type="submit">Enviar pedido</button></div>
</form></div></section>
<section class="alt"><div class="wrap narrow"><div class="head"><span class="eyebrow">Perguntas frequentes</span><h2>Antes de <em>convidar.</em></h2></div>{pf_h}</div></section>
""" + FOOT
write("/palestras/", p, "0.8")


# Candidatura ao Método FIBRA
c_h, c_s = crumbs([("Marcas de moda", "/marcas-de-moda/"), ("Método FIBRA", "/metodo-fibra/"), ("Candidatura", "/metodo-fibra/candidatura/")])
p = head("/metodo-fibra/candidatura/", "Candidatura ao Método FIBRA · Tânia Silveira",
         "Candidata-te ao Método FIBRA: acompanhamento estratégico 1:1 de 6 meses para marcas de moda, com Tânia Silveira.", [c_s])
p += f"""<section class="hero2 cd-hero"><div class="wrap h2grid">
<div class="h2text">{c_h.replace('class="crumbs"','class="crumbs light"')}
<span class="ref">Processo de seleção · Método FIBRA · 6 meses</span>
<h1>Bem-vindo à <em>FIBRA.</em></h1>
<p class="lead">Esta candidatura não é para recolher dados. É para eu perceber o teu momento atual e se faz sentido trabalharmos lado a lado. Leio cada uma com muito cuidado.</p>
<ul class="cd-what"><li><b>1</b>Respondes a esta candidatura. Leva 5 minutos.</li><li><b>2</b>Analiso tudo e envio-te uma mensagem, com resposta sim ou não.</li><li><b>3</b>Se avançarmos, falamos sobre o início e o pagamento.</li></ul>
<p class="cd-note">O preenchimento não garante a entrada no Método.</p>
</div>
<form class="cd" id="cand" name="candidatura-fibra" method="POST" data-netlify="true" netlify-honeypot="bot-field" data-api="{AGENDA_API}">
<input type="hidden" name="form-name" value="candidatura-fibra"><input type="hidden" name="tipo" value="fibra"><input type="hidden" name="telemovel">
<p class="hp"><label>Não preencher <input name="bot-field"></label></p>
<ol class="cd-prog" aria-hidden="true"><li class="on">Tu</li><li>A marca</li><li>Objetivos</li><li>Início</li><li>Enviado</li></ol>
<fieldset class="cd-step"><legend>Sobre ti</legend>
<label>Qual é o teu nome?<input name="nome" required autocomplete="name"></label>
<label>O teu email<small class="cd-hint">O que consultas com mais frequência</small><input name="email" type="email" required autocomplete="email"></label>
<label>Contacto telefónico<span class="cd-tel"><select name="indicativo" aria-label="Indicativo"><option>+351</option><option>+34</option><option>+55</option><option>+44</option><option>+33</option><option>+41</option><option>+352</option><option>+1</option></select><input name="tel" type="tel" required autocomplete="tel-national" inputmode="tel"></span></label>
<label>Que função ocupas no negócio?<input name="funcao" placeholder="ex.: fundadora, responsável de produto"></label>
<div class="cd-nav"><button class="btn" type="button" data-next>Continuar</button></div></fieldset>
<fieldset class="cd-step" hidden><legend>A tua marca</legend>
<label>Instagram da marca<small class="cd-hint">O @ ou o link direto</small><input name="instagram" required placeholder="@amarca"></label>
<p class="cd-q">Há quanto tempo existe a tua marca?</p>{radios("idade_marca", ["Ainda não criei", "Menos de 3 meses", "1 a 2 anos", "Mais de 2 anos"])}
<p class="cd-q">Faturação mensal</p>{radios("faturacao", ["Menos de 1.500 € por mês", "1.500 € a 3.000 € por mês", "3.000 € a 5.000 € por mês", "5.000 € a 10.000 € por mês", "Mais de 10.000 € por mês"])}
<div class="cd-nav"><button class="btn ghost" type="button" data-prev>Voltar</button><button class="btn" type="button" data-next>Continuar</button></div></fieldset>
<fieldset class="cd-step" hidden><legend>O teu momento</legend>
<label>Qual é o teu maior objetivo hoje, e porque queres fazer parte da FIBRA?<textarea name="objetivo" rows="3" required></textarea></label>
<label>Qual é a maior dificuldade que tens no teu negócio?<textarea name="dificuldade" rows="3" required></textarea></label>
<label>O que gostavas de alcançar nos próximos 6 meses?<textarea name="seis_meses" rows="2"></textarea></label>
<label>Daqui a 6 meses chegamos ao fim do Método. O que tem de ter acontecido para te sentires feliz com o resultado?<textarea name="sucesso" rows="3"></textarea></label>
<div class="cd-nav"><button class="btn ghost" type="button" data-prev>Voltar</button><button class="btn" type="button" data-next>Continuar</button></div></fieldset>
<fieldset class="cd-step" hidden><legend>Início e investimento</legend>
<p class="cd-q">Se a candidatura avançar, quando pretendes começar?</p>{radios("inicio", ["Imediatamente", "Na próxima semana", "No próximo mês"])}
<p class="cd-q">O investimento na FIBRA é de 6 prestações de 350 € ou 2.000 € a pronto. Como preferes pagar?<small class="cd-hint">Por MB Way ou transferência bancária</small></p>{radios("pagamento", FIBRA_PAGAMENTO)}
<label class="chk"><input type="checkbox" name="consentimento" value="sim" required><span>Aceito que os meus dados sejam usados para avaliar esta candidatura, conforme a <a href="/politica-de-privacidade/">política de privacidade</a>.</span></label>
<div class="cd-nav"><button class="btn ghost" type="button" data-prev>Voltar</button><button class="btn" type="submit">Enviar candidatura</button></div>
<p class="cd-msg" role="status"></p></fieldset>
<div class="cd-step cd-done" hidden><span class="bk-ok" aria-hidden="true">✓</span><b>Obrigada.</b>
<p>Obrigada por partilhares comigo o teu momento atual e os teus desafios. Vou analisar tudo com atenção e vais receber uma mensagem minha, seja qual for a resposta.</p>
<p class="sig" style="margin:6px 0 0">Tânia Silveira</p></div>
</form>
</div></section>""" + FOOT
write("/metodo-fibra/candidatura/", p, "0.7")

# =====================================================================
# SOBRE
# =====================================================================
c_h, c_s = crumbs([("Sobre", "/sobre/")])
p = head("/sobre/", "Sobre Tânia Silveira · Estrategista têxtil e de marcas de moda",
         f"Tânia Silveira é estrategista de marcas de moda, com {ANOS} anos na indústria têxtil portuguesa. Transmontana, vive em Guimarães. Criou o Método FIBRA.",
         [c_s, {"@type": "ProfilePage", "url": SITE + "/sobre/", "mainEntity": {"@id": SITE + "/#tania"}, "dateModified": HOJE}, PERSON])
p += f"""<section class="page-head"><div class="wrap split">
<div>{c_h}<span class="eyebrow">Sobre</span><h1>Transmontana de raiz. <em>Têxtil de profissão.</em></h1>
<p class="lead">Sou a Tânia Silveira, estrategista de marcas de moda e negócios têxteis. Nasci em Chaves, cresci em Carrazedo de Montenegro e vivo em Guimarães, no coração da indústria têxtil portuguesa.</p></div>
<figure class="portrait" style="max-width:420px">{pic("tania-silveira-estrategista-moda", "Tânia Silveira, estrategista de marcas de moda, sentada com o portátil", h=1521, lazy=False, sizes="(max-width:860px) 90vw, 36vw")}</figure>
</div></section>
<section style="padding-top:0"><div class="wrap prose">
<div class="tldr"><strong>Em resumo</strong><p>Tânia Silveira é estrategista de produto e estrutura para marcas de moda, baseada em Guimarães, Portugal. Tem {ANOS} anos de experiência na indústria têxtil, em chão de fábrica, produção, planeamento, desenvolvimento de produto e gestão comercial. Criou o Método FIBRA, um acompanhamento de 6 meses para marcas de moda, e a Consultoria Tafetá 360.</p></div>
<h2>Do chão de fábrica à estratégia</h2>
<p>A minha experiência começou dentro da indústria. Produção, planeamento, produto, fornecedores, gestão comercial. Aprendi como uma peça nasce, quanto custa de verdade e onde o dinheiro se perde entre o tecido e a cliente.</p>
<p>Foi aí que percebi uma coisa: a maioria das marcas de moda não tem problema de produto. Tem problema de decisão. Fazem coleções sem lógica, preços sem conta e comunicação sem posicionamento. Trabalham muito e crescem pouco.</p>
<h2>O que faço hoje</h2>
<p>Ponho estrutura, margem e direção em marcas de moda. Não faço conteúdo. Não dou dicas. Organizo as decisões que estão por trás da marca, para que cresça com previsibilidade e não dependa de improviso.</p>
<h2>Como trabalho</h2>
<ul>
<li><b>Estrutura antes do crescimento.</b> Crescer em cima de improviso multiplica o problema.</li>
<li><b>Produto antes da comunicação.</b> Nenhum post salva uma coleção mal pensada.</li>
<li><b>Clareza antes da execução.</b> Primeiro decides, depois fazes.</li>
<li><b>Autoridade com verdade.</b> Digo o que vejo, mesmo quando não é o que queres ouvir.</li>
</ul>
<h2>Marcas com quem já trabalhei</h2>
<p>{', '.join(CLIENTES[:-1])} e {CLIENTES[-1]}.</p>
<p class="sig">Bora fazer acontecer.</p>
</div></section>
{final_cta()}""" + FOOT
write("/sobre/", p, "0.8")

# =====================================================================
# FAQ GERAL
# =====================================================================
all_faq = home_faq + [
    ("Quanto custa trabalhar contigo?", "Depende do serviço. A Lista de Fornecedores tem preço fixo, indicado na <a href=\"/lista-estrategica-de-fornecedores/\">página da lista</a>. O Diagnóstico Alinhavar e o Método FIBRA são por candidatura e o valor é apresentado nesse processo."),
    ("Fazes o conteúdo ou a gestão do Instagram da minha marca?", "Não. Trabalho a estratégia por trás da marca: produto, margem, posicionamento e decisão. A comunicação só resulta quando isso está resolvido."),
    ("Ajudas marcas que ainda não existem?", "Sim, sobretudo na fase de decidir o modelo de negócio e encontrar fornecedores. A <a href=\"/lista-estrategica-de-fornecedores/\">Lista de Fornecedores</a> e o guia <a href=\"/guias/revenda-ou-marca-propria/\">Revenda ou marca própria</a> são um bom ponto de partida."),
    ("Garantes resultados?", "Não prometo resultados garantidos. Garanto critério, estrutura e uma leitura honesta da tua marca. Os resultados dependem das decisões que tomares a partir daí."),
]
c_h, c_s = crumbs([("Perguntas frequentes", "/perguntas-frequentes/")])
f_h, f_s = faq_block(all_faq)
p = head("/perguntas-frequentes/", "Perguntas frequentes · Tânia Silveira", "Respostas diretas sobre os serviços de estratégia para marcas de moda de Tânia Silveira: Diagnóstico Alinhavar, Método FIBRA, Consultoria Tafetá 360 e Lista de Fornecedores.", [c_s, f_s])
p += f"""<section class="page-head"><div class="wrap narrow">{c_h}<span class="eyebrow">Perguntas frequentes</span><h1>Respostas <em>diretas.</em></h1></div></section>
<section style="padding-top:0"><div class="wrap narrow">{f_h}</div></section>{final_cta()}""" + FOOT
write("/perguntas-frequentes/", p, "0.6")

# =====================================================================
# CONTACTO
# =====================================================================
c_h, c_s = crumbs([("Contacto", "/contacto/")])
p = head("/contacto/", "Contacto · Tânia Silveira", "Fala com a Tânia Silveira, estrategista de marcas de moda em Guimarães. Envia uma mensagem ou segue no Instagram e LinkedIn.",
         [c_s, {"@type": "ContactPage", "url": SITE + "/contacto/", "about": {"@id": SITE + "/#negocio"}}])
p += f"""<section class="page-head"><div class="wrap split top">
<div>{c_h}<span class="eyebrow">Contacto</span><h1>Vamos fazer <em>acontecer?</em></h1>
<p class="lead">Envia-me uma mensagem. Respondo pessoalmente.</p>
<p>Se já sabes que queres avançar, vai direto ao <a class="link" href="/diagnostico-alinhavar/">Diagnóstico Alinhavar</a>.</p>
<p><a class="link" href="{LINKS['instagram']}" target="_blank" rel="noopener">Instagram</a> &nbsp;·&nbsp; <a class="link" href="{LINKS['linkedin']}" target="_blank" rel="noopener">LinkedIn</a></p></div>
<form class="form" name="contacto" method="POST" action="/obrigada/" data-netlify="true" netlify-honeypot="empresa">
<input type="hidden" name="form-name" value="contacto">
<p class="hp"><label>Não preencher <input name="empresa"></label></p>
<div><label for="nome">Nome</label><input id="nome" name="nome" required autocomplete="name"></div>
<div><label for="email">Email</label><input id="email" name="email" type="email" required autocomplete="email"></div>
<div><label for="marca">Marca (se já existe)</label><input id="marca" name="marca"></div>
<div><label for="fase">Em que fase estás?</label><select id="fase" name="fase"><option>Tenho a ideia, falta o caminho</option><option>Já vendo, mas fica pouco</option><option>Cresci e virei o gargalo</option><option>Sou uma empresa</option><option>Outra</option></select></div>
<div><label for="msg">Mensagem</label><textarea id="msg" name="mensagem" required></textarea></div>
<p style="font-size:13px;color:var(--muted);margin:0">Ao enviar, aceitas a <a href="/politica-de-privacidade/">política de privacidade</a>.</p>
<div><button class="btn" type="submit">Enviar mensagem</button></div>
</form></div></section>""" + FOOT
write("/contacto/", p, "0.6")

p = head("/obrigada/", "Mensagem enviada · Tânia Silveira", "Obrigada pela tua mensagem.", [], noindex=True)
p += """<section class="page-head final"><div class="wrap"><span class="eyebrow">Mensagem enviada</span><h1>Recebi. <em>Respondo em breve.</em></h1>
<p class="lead">Enquanto esperas, lê um dos guias.</p><div class="btns"><a class="btn" href="/guias/">Ver os guias</a></div></div></section>""" + FOOT
write("/obrigada/", p, None)

# Privacidade
# Dados legais do responsável. PREENCHER antes de publicar.
LEGAL = {
    "nome": "Tânia Silveira",
    "nif": "248208012",
    "morada": "Rua de Santo André, n.º 223, 4810-846 Serzedo, Guimarães",
    "email": EMAIL_AGENDA,
    "alojamento": "[empresa de alojamento do site a preencher]",
    "atualizado": "1 de dezembro de 2026",
}
L = LEGAL
p = head("/politica-de-privacidade/", "Política de privacidade e cookies · Tânia Silveira",
         "Como são tratados os dados pessoais em taniasilveira.pt, nos termos do RGPD, da Lei n.º 58/2019 e da Lei n.º 41/2004: dados, finalidades, prazos, direitos e cookies.", [])
p += f"""<section class="page-head"><div class="wrap prose"><span class="eyebrow">Legal</span><h1 style="font-size:clamp(40px,5vw,64px)">Política de privacidade <em>e cookies</em></h1>
<p><b>Última atualização:</b> {L['atualizado']}</p>
<p>Esta política explica que dados pessoais são recolhidos em taniasilveira.pt, para quê, durante quanto tempo e que direitos tens. Cumpre o Regulamento (UE) 2016/679, Regulamento Geral sobre a Proteção de Dados (RGPD), a Lei n.º 58/2019, de 8 de agosto, que o executa em Portugal, e a Lei n.º 41/2004, de 18 de agosto, sobre privacidade nas comunicações eletrónicas e cookies.</p>

<h2>1. Responsável pelo tratamento</h2>
<p>{L['nome']}<br>NIF: {L['nif']}<br>Morada: {L['morada']}<br>Email: <a href="mailto:{L['email']}">{L['email']}</a></p>
<p>Não está nomeado encarregado de proteção de dados, por não ser obrigatório nos termos do artigo 37.º do RGPD. Qualquer questão sobre os teus dados é tratada diretamente através do email acima.</p>

<h2>2. Que dados recolho e para quê</h2>
<div class="tbl"><table>
<tr><th>Onde</th><th>Dados</th><th>Finalidade</th><th>Fundamento (art. 6.º RGPD)</th></tr>
<tr><td>Formulário de contacto</td><td>Nome, email, marca, fase da marca, mensagem</td><td>Responder ao teu pedido</td><td>Diligências pré-contratuais a teu pedido (al. b)</td></tr>
<tr><td>Formulário para empresas</td><td>Nome, empresa, cargo, email, telefone, tipo de empresa, mensagem</td><td>Responder e preparar a consultoria</td><td>Diligências pré-contratuais (al. b)</td></tr>
<tr><td>Candidatura ao Diagnóstico Alinhavar</td><td>Nome, email, telemóvel, Instagram, site, fase e faturação mensal da marca, respostas sobre o negócio</td><td>Avaliar a candidatura e marcar a sessão</td><td>Diligências pré-contratuais (al. b)</td></tr>
<tr><td>Candidatura ao Método FIBRA</td><td>Nome, email, telefone, função, Instagram, idade e faturação da marca, objetivos, dificuldades, preferência de pagamento e de início</td><td>Avaliar a candidatura e propor o acompanhamento</td><td>Diligências pré-contratuais (al. b)</td></tr>
<tr><td>Marcação da Consultoria Tafetá 360</td><td>Nome, email, marca, dia e hora, o que queres trabalhar</td><td>Marcar e preparar a sessão, enviar o formulário de preparação</td><td>Execução de contrato e diligências pré-contratuais (al. b)</td></tr>
<tr><td>Guia grátis</td><td>Nome e email</td><td>Enviar o guia e comunicações sobre estratégia para marcas de moda</td><td>Consentimento (al. a), que podes retirar a qualquer momento</td></tr>
<tr><td>Autodiagnóstico (opcional)</td><td>Nome, email, marca e as respostas ao questionário</td><td>Responder ao teu resultado</td><td>Consentimento (al. a)</td></tr>
<tr><td>Convite para palestras</td><td>Nome, entidade, email, telefone, dados do evento</td><td>Responder ao convite e preparar proposta</td><td>Diligências pré-contratuais (al. b)</td></tr>
<tr><td>Clientes</td><td>Dados de faturação e da prestação do serviço</td><td>Prestar o serviço, faturar e cumprir obrigações fiscais</td><td>Execução de contrato (al. b) e obrigação legal (al. c)</td></tr>
</table></div>
<p>A calculadora de margem funciona apenas no teu navegador: os números que introduzes não são enviados nem guardados.</p>
<p>Não tomo decisões exclusivamente automatizadas com efeitos jurídicos sobre ti, nem crio perfis para esse fim (art. 22.º RGPD). O resultado do autodiagnóstico é uma indicação, não uma decisão.</p>
<p>Não peço categorias especiais de dados (saúde, origem étnica, convicções, entre outras). Se as incluíres numa mensagem, não serão usadas.</p>

<h2>3. Durante quanto tempo</h2>
<ul>
<li><b>Pedidos de contacto e candidaturas não concretizados:</b> até 12 meses após o último contacto.</li>
<li><b>Clientes:</b> durante a prestação do serviço e até 5 anos depois, para defesa de direitos em caso de litígio.</li>
<li><b>Documentos de faturação:</b> 10 anos, prazo de conservação exigido pela lei fiscal.</li>
<li><b>Guia grátis e comunicações:</b> até retirares o consentimento, ou até 24 meses sem interação.</li>
</ul>
<p>Terminados estes prazos, os dados são apagados ou anonimizados.</p>

<h2>4. Quem trata os dados por mim (subcontratantes)</h2>
<p>Recorro a prestadores que tratam dados apenas por minha conta e segundo as minhas instruções, com contrato nos termos do artigo 28.º do RGPD:</p>
<ul>
<li><b>Alojamento do site:</b> {L['alojamento']}.</li>
<li><b>Envio dos formulários por email:</b> FormSubmit (formsubmit.co).</li>
<li><b>Email, calendário e videochamadas:</b> Google (Gmail, Google Calendar e Google Meet).</li>
<li><b>Pagamentos da Lista de Fornecedores:</b> SalesPark, que trata os dados de pagamento. Não tenho acesso aos dados do teu cartão.</li>
<li><b>Mensagens:</b> WhatsApp (Meta), apenas se escolheres falar comigo por lá.</li>
<li><b>Tipos de letra:</b> Google Fonts, que recebe o endereço IP do teu dispositivo para entregar as letras do site.</li>
</ul>
<p>Não vendo, não alugo e não cedo os teus dados a terceiros para fins comerciais. Só os comunico a autoridades quando a lei o exige.</p>

<h2>5. Transferências para fora da União Europeia</h2>
<p>Alguns destes prestadores (Google, Meta, FormSubmit) podem tratar dados nos Estados Unidos. Nesses casos, a transferência assenta na decisão de adequação da Comissão Europeia relativa ao Quadro de Privacidade de Dados UE-EUA, para as empresas certificadas, ou em cláusulas contratuais-tipo aprovadas pela Comissão (art. 46.º RGPD).</p>

<h2>6. Os teus direitos</h2>
<p>Nos termos dos artigos 15.º a 22.º do RGPD, podes a qualquer momento:</p>
<ul>
<li><b>Aceder</b> aos dados que tenho sobre ti;</li>
<li><b>Retificar</b> dados incorretos ou incompletos;</li>
<li><b>Apagar</b> os teus dados, quando não haja obrigação legal de os conservar;</li>
<li><b>Limitar</b> o tratamento;</li>
<li><b>Opor-te</b> ao tratamento baseado em interesse legítimo ou para comunicações;</li>
<li><b>Portabilidade:</b> receber os teus dados num formato estruturado;</li>
<li><b>Retirar o consentimento</b>, sem afetar o tratamento feito até aí.</li>
</ul>
<p>Para exercer qualquer direito, escreve para <a href="mailto:{L['email']}">{L['email']}</a>. Respondo no prazo máximo de um mês, prorrogável nos termos do artigo 12.º do RGPD. O exercício dos direitos é gratuito.</p>
<p>Tens ainda o direito de apresentar reclamação à autoridade de controlo: <b>Comissão Nacional de Proteção de Dados (CNPD)</b>, Av. D. Carlos I, 134, 1.º, 1200-651 Lisboa, <a href="https://www.cnpd.pt" target="_blank" rel="noopener">www.cnpd.pt</a>.</p>

<h2>7. Menores</h2>
<p>Os serviços destinam-se a profissionais e empresas. Não recolho intencionalmente dados de menores de 13 anos, idade mínima para o consentimento em serviços da sociedade da informação em Portugal (art. 16.º da Lei n.º 58/2019).</p>

<h2>8. Segurança</h2>
<p>O site usa ligação cifrada (HTTPS). O acesso aos dados está limitado a mim e aos prestadores indicados, com palavras-passe fortes e verificação em dois passos sempre que disponível. Em caso de violação de dados com risco para ti, comunico-a à CNPD e, quando exigido, a ti, nos termos dos artigos 33.º e 34.º do RGPD.</p>

<h2>9. Cookies</h2>
<p>Cookies são pequenos ficheiros guardados no teu dispositivo. Nos termos da Lei n.º 41/2004, só uso sem consentimento os estritamente necessários ao funcionamento do site.</p>
<ul>
<li><b>Necessários:</b> os que o WordPress e o alojamento usam para o site funcionar e ser seguro. Não precisam de consentimento.</li>
<li><b>Estatística:</b> se o site usar Google Analytics, só é ativado depois de aceitares no aviso de cookies. Podes recusar sem perder acesso ao site.</li>
<li><b>Conteúdos externos:</b> Google Fonts e os vídeos do site são servidos sem cookies de publicidade.</li>
</ul>
<p>Podes apagar ou bloquear cookies nas definições do teu navegador e mudar a tua escolha a qualquer momento no aviso de cookies. Detalhes na <a href="/politica-de-cookies/">política de cookies</a>.</p>

<h2>10. Informação ao consumidor</h2>
<p><b>Livro de Reclamações Eletrónico:</b> <a href="https://www.livroreclamacoes.pt" target="_blank" rel="noopener">www.livroreclamacoes.pt</a> (Decreto-Lei n.º 156/2005, na redação atual).</p>
<p><b>Resolução alternativa de litígios:</b> em caso de litígio de consumo, podes recorrer a uma entidade de resolução alternativa de litígios. Mais informação no Portal do Consumidor, <a href="https://www.consumidor.gov.pt" target="_blank" rel="noopener">www.consumidor.gov.pt</a> (Lei n.º 144/2015, de 8 de setembro).</p>

<h2>11. Alterações</h2>
<p>Esta política pode ser atualizada. A data no topo indica a última versão. Alterações relevantes são comunicadas no site.</p>
</div></section>""" + FOOT
write("/politica-de-privacidade/", p, "0.2")


def legal_page(path, titulo, h1, desc, corpo):
    p = head(path, f"{titulo} · Tânia Silveira", desc, [])
    p += f"""<section class="page-head"><div class="wrap prose"><span class="eyebrow">Legal</span><h1 style="font-size:clamp(40px,5vw,64px)">{h1}</h1>
<p><b>Última atualização:</b> {L['atualizado']}</p>{corpo}</div></section>""" + FOOT
    write(path, p, "0.2")

legal_page("/politica-de-cookies/", "Política de cookies", "Política de <em>cookies</em>",
    "Que cookies usa taniasilveira.pt, para quê e como os aceitar ou recusar, nos termos da Lei n.º 41/2004.",
    f"""<p>Esta política explica que cookies e tecnologias semelhantes são usados em taniasilveira.pt, nos termos da Lei n.º 41/2004, de 18 de agosto, na redação da Lei n.º 46/2012, e do RGPD.</p>
<h2>1. O que são cookies</h2><p>São pequenos ficheiros de texto que um site guarda no teu dispositivo. Servem para o site funcionar, lembrar escolhas ou medir visitas.</p>
<h2>2. Que cookies usamos</h2>
<div class="tbl"><table><tr><th>Tipo</th><th>Para quê</th><th>Consentimento</th><th>Duração</th></tr>
<tr><td>Estritamente necessários (WordPress, alojamento, segurança)</td><td>O site funcionar, ser seguro e lembrar a tua escolha sobre cookies</td><td>Não é necessário</td><td>Sessão a 12 meses</td></tr>
<tr><td>Estatística (Google Analytics, através do Site Kit)</td><td>Contar visitas e perceber que páginas são úteis, de forma agregada</td><td>Só com o teu consentimento</td><td>Até 2 anos</td></tr>
<tr><td>Conteúdos de terceiros (Google Fonts, WhatsApp)</td><td>Mostrar os tipos de letra e abrir a conversa no WhatsApp quando carregas no botão</td><td>Google Fonts não grava cookies; o WhatsApp só é aberto se carregares</td><td>Conforme o serviço</td></tr>
</table></div>
<p>Não usamos cookies de publicidade nem de perfis para anúncios.</p>
<h2>3. Como aceitar, recusar ou mudar de ideias</h2><p>Na primeira visita aparece um aviso onde podes aceitar ou recusar os cookies não necessários. Podes mudar a escolha a qualquer momento no mesmo aviso, ou apagar os cookies nas definições do teu navegador. Recusar não impede o uso do site.</p>
<h2>4. Mais informação</h2><p>Sobre como são tratados os teus dados pessoais, lê a <a href="/politica-de-privacidade/">política de privacidade</a>. Dúvidas: <a href="mailto:{L['email']}">{L['email']}</a>.</p>""")

legal_page("/termos-e-condicoes/", "Termos e condições", "Termos e <em>condições</em>",
    "Condições de utilização do site e de contratação dos serviços de Tânia Silveira: candidaturas, preços, pagamento, reagendamento, livre resolução e litígios.",
    f"""<p>Estes termos regulam a utilização de taniasilveira.pt e a contratação dos serviços e produtos de {L['nome']} (NIF {L['nif']}). Ao usar o site ou contratar um serviço, aceitas estes termos.</p>
<h2>1. Serviços</h2><ul>
<li><b>Diagnóstico Alinhavar:</b> sessão estratégica de 30 minutos, por candidatura.</li>
<li><b>Consultoria Tafetá 360:</b> sessão de 2 horas e seguimento de 1 hora ao fim de um mês, online.</li>
<li><b>Método FIBRA:</b> acompanhamento estratégico individual de 6 meses, por candidatura.</li>
<li><b>Consultoria para empresas:</b> consultoria inicial e plano à medida, com proposta própria.</li>
<li><b>Palestras e workshops:</b> com proposta própria.</li>
<li><b>Lista Estratégica de Fornecedores:</b> conteúdo digital com acesso individual de 6 meses.</li></ul>
<p>A descrição de cada serviço está na respetiva página. Propostas escritas enviadas a cada cliente prevalecem sobre o site.</p>
<h2>2. Candidaturas</h2><p>O envio de uma candidatura não garante a aceitação. Cada candidatura é analisada e respondida, seja qual for a decisão.</p>
<h2>3. Preços e pagamento</h2><p>Os preços indicados incluem IVA à taxa legal em vigor, salvo indicação em contrário. O Método FIBRA pode ser pago a pronto ou em prestações mensais, por MB Way ou transferência bancária. A Lista de Fornecedores é paga através da plataforma de pagamento SalesPark. A fatura é emitida nos termos da lei.</p>
<h2>4. Marcações, reagendamento e faltas</h2><p>As sessões são marcadas com antecedência mínima de duas semanas. O reagendamento é possível com aviso de pelo menos 72 horas. Faltas sem aviso, ou com aviso inferior a 72 horas, contam como sessão realizada.</p>
<h2>5. Direito de livre resolução</h2><p>Se fores consumidor e contratares à distância, tens 14 dias para desistir sem indicar motivo, nos termos do Decreto-Lei n.º 24/2014, de 14 de fevereiro. Para o exercer, envia um email para <a href="mailto:{L['email']}">{L['email']}</a>.</p>
<p>Este direito não se aplica, ou perde-se, quando: o serviço foi integralmente prestado com o teu acordo prévio e reconhecimento de que perdes o direito; ou, no caso de conteúdos digitais como a Lista de Fornecedores, o acesso começou com o teu consentimento prévio e reconhecimento de que perdes o direito. Se pedires que um serviço comece durante os 14 dias e depois desistires, pagas a parte já prestada.</p>
<p>Os serviços contratados por empresas e profissionais, no âmbito da sua atividade, não estão abrangidos por este direito.</p>
<h2>6. Natureza do serviço</h2><p>Os serviços são de consultoria e acompanhamento estratégico. Não garantem resultados financeiros. As decisões sobre o negócio são sempre de quem o lidera.</p>
<h2>7. Confidencialidade</h2><p>A informação partilhada sobre o teu negócio é tratada com confidencialidade e não é divulgada sem autorização. Os casos e testemunhos publicados no site têm o acordo dos clientes ou não identificam a marca.</p>
<h2>8. Propriedade intelectual</h2><p>Os textos, métodos, materiais, guias, ferramentas e imagens do site e dos serviços pertencem a {L['nome']}. O acesso à Lista de Fornecedores e aos materiais do Método FIBRA é pessoal e intransmissível; não podem ser copiados, partilhados ou revendidos.</p>
<h2>9. Utilização do site</h2><p>As ferramentas gratuitas (calculadora de margem, autodiagnóstico e guias) dão indicações gerais e não substituem uma análise ao teu negócio. Os contactos de fornecedores devem ser confirmados diretamente com cada fornecedor.</p>
<h2>10. Dados pessoais</h2><p>O tratamento de dados segue a <a href="/politica-de-privacidade/">política de privacidade</a>.</p>
<h2>11. Lei aplicável e litígios</h2><p>Aplica-se a lei portuguesa. Em caso de litígio de consumo, podes recorrer ao Livro de Reclamações Eletrónico ou a uma entidade de resolução alternativa de litígios, indicadas na página de <a href="/informacao-legal/">informação legal</a>. Fora desses casos, é competente o tribunal da comarca de Braga, sem prejuízo das regras legais imperativas.</p>""")

legal_page("/informacao-legal/", "Informação legal", "Informação <em>legal</em>",
    "Identificação de Tânia Silveira nos termos do Decreto-Lei n.º 7/2004, Livro de Reclamações Eletrónico, resolução alternativa de litígios e propriedade intelectual.",
    f"""<p>Esta página reúne a informação de identificação exigida pelo Decreto-Lei n.º 7/2004, de 7 de janeiro, que regula o comércio eletrónico, e pela restante legislação aplicável à prestação de serviços a consumidores.</p>
<h2>1. Identificação do prestador de serviços</h2>
<p>Nome: {L['nome']}<br>NIF: {L['nif']}<br>Morada: {L['morada']}<br>Email: <a href="mailto:{L['email']}">{L['email']}</a><br>Website: <a href="https://taniasilveira.pt">taniasilveira.pt</a></p>
<p>A atividade é exercida por pessoa singular, como trabalhadora independente com atividade aberta junto da Autoridade Tributária. Não existe sociedade comercial constituída, pelo que não se aplicam os elementos de identificação próprios das sociedades, como o número de matrícula na Conservatória do Registo Comercial e o capital social.</p>
<h2>2. Atividade</h2>
<p>Consultoria estratégica para marcas de moda e empresas têxteis: diagnóstico, consultoria e acompanhamento estratégico (Diagnóstico Alinhavar, Consultoria Tafetá 360, Método FIBRA e consultoria para empresas), palestras e formação, e conteúdos digitais como a Lista Estratégica de Fornecedores.</p>
<h2>3. Contactos</h2>
<p>Pedidos de informação, apoio, exercício de direitos de proteção de dados ou reclamações: <a href="mailto:{L['email']}">{L['email']}</a> · WhatsApp +351 936 582 165.</p>
<p>Respondo em média em 48 horas, em dias úteis.</p>
<h2>4. Livro de Reclamações Eletrónico</h2>
<p>Nos termos do Decreto-Lei n.º 156/2005, de 15 de setembro, na redação do Decreto-Lei n.º 74/2017, de 21 de junho, está disponível o Livro de Reclamações em formato eletrónico: <a href="https://www.livroreclamacoes.pt" target="_blank" rel="noopener">www.livroreclamacoes.pt</a>.</p>
<h2>5. Resolução alternativa de litígios</h2>
<p>Em caso de litígio de consumo, podes recorrer a uma entidade de resolução alternativa de litígios de consumo, nos termos da Lei n.º 144/2015, de 8 de setembro.</p>
<p>Não aderi voluntariamente a nenhum centro de arbitragem de conflitos de consumo. Nos litígios de consumo de reduzido valor económico, quando o consumidor opte expressamente por os submeter a um tribunal arbitral de um centro de arbitragem de conflitos de consumo legalmente autorizado, fico vinculada a essa arbitragem, nos termos da lei.</p>
<p>Para a área de Guimarães, o centro competente é o <b>CIAB · Tribunal Arbitral de Consumo</b>, em Braga (<a href="https://www.ciab.pt" target="_blank" rel="noopener">www.ciab.pt</a>). A lista completa das entidades, com a área geográfica e o âmbito de cada uma, está no Portal do Consumidor: <a href="https://www.consumidor.gov.pt" target="_blank" rel="noopener">www.consumidor.gov.pt</a>.</p>
<h2>6. Condições de contratação</h2>
<p>As condições aplicáveis aos serviços e produtos constam dos <a href="/termos-e-condicoes/">Termos e condições</a>, disponíveis no website e aceites no momento da candidatura, marcação ou compra.</p>
<h2>7. Proteção de dados</h2>
<p>O tratamento de dados pessoais está descrito na <a href="/politica-de-privacidade/">Política de privacidade</a> e na <a href="/politica-de-cookies/">Política de cookies</a>.</p>
<h2>8. Propriedade intelectual</h2>
<p>Os conteúdos do website e dos serviços, nomeadamente textos, imagens, vídeos, métodos, guias, ferramentas, gravações de sessões, materiais de apoio e elementos gráficos, são propriedade de {L['nome']} ou de terceiros que autorizaram a sua utilização, e estão protegidos pela legislação sobre direitos de autor.</p>
<p>Não é permitida a reprodução, distribuição, comunicação pública, partilha de acessos, revenda ou utilização para fins comerciais, no todo ou em parte, sem autorização prévia e escrita.</p>""")

# 404
p = head("/404.html", "Página não encontrada · Tânia Silveira", "Esta página não existe.", [], noindex=True)
p += """<section class="page-head final"><div class="wrap"><span class="eyebrow">Erro 404</span><h1>Esta costura <em>não existe.</em></h1>
<p class="lead">A página que procuras mudou de sítio ou nunca existiu.</p><div class="btns"><a class="btn" href="/">Voltar ao início</a><a class="btn ghost" href="/guias/">Ver os guias</a></div></div></section>""" + FOOT
with open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8") as f:
    f.write(p)

# =====================================================================
# Ficheiros técnicos: sitemap, robots, llms.txt
# =====================================================================
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
    f"<url><loc>{SITE}{pth}</loc><lastmod>{HOJE}</lastmod><priority>{pr}</priority></url>\n" for pth, pr in PAGES) + "</urlset>\n"
open(os.path.join(ROOT, "sitemap.xml"), "w").write(sm)

open(os.path.join(ROOT, "robots.txt"), "w").write(f"""# Motores de busca e assistentes de IA são bem-vindos.
User-agent: *
Allow: /
Disallow: /obrigada/

User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: Claude-User
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /

Sitemap: {SITE}/sitemap.xml
""")

llms = f"""# Tânia Silveira — Estratégia para marcas de moda e empresas têxteis

> Tânia Silveira é estrategista de marcas de moda em Portugal (Guimarães), com {ANOS} anos de experiência na indústria têxtil: chão de fábrica, produção, planeamento, desenvolvimento de produto e gestão comercial. Ajuda marcas de moda e empresas têxteis (fábricas, confeções, retalho) a ter estrutura, margem e direção para crescer com previsibilidade. Não faz conteúdo nem design: trabalha produto, preço, margem, coleção, posicionamento e decisão.

Língua: português de Portugal. Atende marcas de todo o país, online e presencial.

## Serviços
- [Marcas de moda]({SITE}/marcas-de-moda/): o caminho para quem lidera marcas de moda, da ideia à escala: Lista de Fornecedores, Diagnóstico Alinhavar, Consultoria Tafetá 360 e Método FIBRA.
- [Diagnóstico Alinhavar]({SITE}/diagnostico-alinhavar/): sessão estratégica de 30 minutos, por candidatura, para identificar o gargalo de uma marca de moda (produto, margem, posicionamento ou decisão).
- [Método FIBRA]({SITE}/metodo-fibra/): acompanhamento estratégico 1:1 de 6 meses para marcas de moda. Pilares: Mentalidade, Produto, Digital. Inclui coleção, lógica de produto, margem, posicionamento e mentalidade de decisão.
- [Consultoria Tafetá 360]({SITE}/consultoria-tafeta-360/): sessão estratégica de 2 horas + seguimento de 1 hora ao fim de um mês, para marcas que já vendem e precisam de afinar produto, margem e estratégia comercial.
- [Consultoria para empresas]({SITE}/empresas/): para fábricas, confeções, empresas têxteis e retalho. Começa sempre por uma consultoria; a partir dela é apresentado um plano à medida.
- [Calculadora de margem]({SITE}/calculadora-de-margem/): ferramenta gratuita que calcula a margem real de uma peça de roupa, com IVA, descontos, portes, taxas e devoluções.
- [Autodiagnóstico]({SITE}/autodiagnostico/): 9 perguntas que identificam o gargalo de uma marca de moda (produto, margem, posicionamento ou decisão) e o serviço indicado.
- [Guia grátis: as 10 perguntas antes de produzires uma coleção]({SITE}/guia-10-perguntas/)
- [Lista Estratégica de Fornecedores]({SITE}/lista-estrategica-de-fornecedores/): contactos de fornecedores têxteis em Portugal para revenda e para marca própria. Acesso digital de 6 meses.

## Guias
""" + "".join(f"- [{t}]({SITE}{pth}): {d}\n" for pth, t, d, _ in GUIAS) + f"""
## Sobre
- [Palestras e workshops]({SITE}/palestras/): palestras, workshops e aulas sobre marcas de moda, margem, produção em Portugal e indústria têxtil, para eventos, escolas, associações e empresas.
- [Sobre Tânia Silveira]({SITE}/sobre/)
- [Perguntas frequentes]({SITE}/perguntas-frequentes/)
- [Contacto]({SITE}/contacto/)
- Instagram: {LINKS['instagram']}
- LinkedIn: {LINKS['linkedin']}
"""
open(os.path.join(ROOT, "llms.txt"), "w").write(llms)
print("Páginas:", len(PAGES))
