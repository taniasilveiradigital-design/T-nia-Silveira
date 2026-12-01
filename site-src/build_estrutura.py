# Página nova "Estrutura" (inspirada na sequência da Vinci, com a voz e a identidade da Tânia).
# Não mexe no site atual. Gera um ficheiro único, autónomo, para ver e para colar no Elementor.
import base64, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "site", "assets", "img")

def img(name):
    return "data:image/webp;base64," + base64.b64encode(open(os.path.join(IMG, name), "rb").read()).decode()

src = open(os.path.join(ROOT, "site-src", "build.py"), encoding="utf-8").read()
import ast
ns = {}
for node in ast.parse(src).body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("ANOS", "LINKS", "FEEDBACKS", "CLIENTES", "WHATSAPP", "CASOS"):
        ns[node.targets[0].id] = ast.literal_eval(node.value)
ANOS, LINKS, FEEDBACKS, CLIENTES, WHATSAPP, CASOS = (ns[k] for k in ("ANOS", "LINKS", "FEEDBACKS", "CLIENTES", "WHATSAPP", "CASOS"))
NIF, MORADA = "248208012", "Rua de Santo André, n.º 223, 4810-846 Serzedo, Guimarães"

HERO = img("tania-silveira-amostras-tecido-1100.webp")
TANIA = img("tania-silveira-estrategista-moda-1100.webp")
FITA = img("tania-silveira-fita-metrica-1100.webp")
TECIDOS = img("mostruario-tecidos-ficha-tecnica-600.webp")
MOOD = img("moodboard-colecao-moda-600.webp")

def fb(t):
    return re.sub(r"\[\[(.*?)\]\]", r"<u>\1</u>", t)

quotes = "".join(f'<figure><blockquote>“{fb(t)}”</blockquote><figcaption>{q}</figcaption></figure>' for t, q, _ in FEEDBACKS)
CASOS = [(t, (lambda z: z[:1].upper() + z[1:])(re.sub(r"^(ROMEO|Little Lefkot): ", "", h)),
          x.replace("A Little Lefkot queria", "Queria"), q) for t, h, x, q in CASOS]
cases = "".join(f'<article class="clip rv"><div class="bar">{t}</div><h3>{h}</h3><p>{x}</p><p class="q">{q}</p></article>' for t, h, x, q in CASOS)
FAQ = [
 ("Trabalhas com marcas pequenas ou só com empresas?", "Com as duas. Marcas de moda em arranque ou já a vender, e empresas têxteis que precisam de estrutura de produto e comercial."),
 ("Qual a diferença entre o Método FIBRA e a Tafetá 360?", "O Método FIBRA são 6 meses lado a lado: construímos a estrutura juntos. A Tafetá 360 é uma sessão estratégica de 2 horas com seguimento ao fim de um mês, para quem já tem base e quer afinar."),
 ("Por onde começo?", "Pelo Diagnóstico Alinhavar. Antes de mudar tudo, percebemos onde está o problema real e o que tens de fazer primeiro."),
 ("É presencial ou online?", "Os dois. Presencial em Guimarães, online para todo o país."),
 ("Fazes o trabalho por mim?", "Não. Dou método, direção e acompanho a execução. As decisões passam a ser tuas, com critério. É isso que fica quando o acompanhamento acaba."),
 ("Quanto custa?", "O Método FIBRA são 6 prestações de 350 € por mês ou 2.000 € a pronto. A Tafetá 360 são 300 €. O valor certo para ti percebe-se no diagnóstico."),
]
faq = "".join(f'<details class="rv"><summary><span class="n">{i:02d}</span><span>{q}</span><i></i></summary><p>{a}</p></details>' for i, (q, a) in enumerate(FAQ, 1))
logos = "".join(f"<span>{c}</span><i>🧵</i>" for c in CLIENTES)

CSS = """
#tv{--esc:#5c3b2e;--terra:#b26d47;--terra2:#ba8166;--bege:#bfa795;--noite:#1c120d;--choc:#2b1c16;--choc2:#3a261d;--creme:#f6ede4;
 --serif:"Cormorant Garamond",Georgia,serif;--sans:Raleway,system-ui,Arial,sans-serif;--script:"Dr Sugiyama",cursive;
 background:var(--noite);color:var(--creme);font-family:var(--sans);font-size:17px;line-height:1.6;overflow-x:hidden;-webkit-font-smoothing:antialiased}
#tv *{box-sizing:border-box;margin:0;padding:0}
#tv a{color:inherit;text-decoration:none}
#tv img{display:block;max-width:100%}
#tv .w{width:min(1180px,100% - 32px);margin:0 auto}
#tv h1,#tv h2,#tv h3{font-family:var(--serif);font-weight:500;line-height:.95;letter-spacing:-.01em}
#tv .kick{font:600 12px/1.4 var(--sans);letter-spacing:.24em;text-transform:uppercase;color:var(--terra2)}
#tv .script{font-family:var(--script);font-weight:400}
#tv .btn{display:inline-flex;align-items:center;gap:12px;font:600 13px/1 var(--sans);letter-spacing:.16em;text-transform:uppercase;padding:20px 30px;transition:transform .2s,background .2s,color .2s}
#tv .btn:hover{transform:translateY(-2px)}
#tv .btn.t{background:var(--terra);color:#fff}#tv .btn.t:hover{background:#c27a52}
#tv .btn.c{background:var(--creme);color:var(--esc)}#tv .btn.c:hover{background:#fff}
#tv .btn.l{border:1px solid rgba(246,237,228,.45);color:var(--creme)}#tv .btn.l:hover{border-color:var(--creme)}
#tv .btn svg{width:18px;height:18px}
/* topo */
#tv .top{position:absolute;inset:0 0 auto;z-index:5}
#tv .top .w{display:flex;align-items:center;justify-content:space-between;height:84px}
#tv .brand{font-family:var(--serif);font-size:28px;line-height:1;color:#fff}
#tv .brand small{display:block;font:600 9.5px/1 var(--sans);letter-spacing:.28em;text-transform:uppercase;color:var(--bege);margin-top:7px}
#tv .top nav{display:flex;gap:28px;font-size:14px}
#tv .top nav a{opacity:.85}#tv .top nav a:hover{opacity:1;color:var(--terra2)}
/* hero */
#tv .hero{position:relative;min-height:min(100vh,920px);display:flex;align-items:center;text-align:center;padding:130px 0 90px;isolation:isolate;overflow:hidden}
#tv .hero .bg{position:absolute;inset:0;z-index:-2;background:var(--bgimg) center/cover;filter:saturate(.8) contrast(1.05);transform:scale(1.06);animation:tvzoom 18s ease-out forwards}
#tv .hero:before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(28,18,13,.82),rgba(43,28,22,.7) 45%,rgba(28,18,13,.96))}
@keyframes tvzoom{to{transform:scale(1)}}
#tv .hero h1{font-size:clamp(38px,11vw,176px);text-transform:uppercase;font-weight:400;color:var(--creme);letter-spacing:-.02em}
#tv .hero h1 em{font-style:italic;color:var(--terra2);text-transform:none;font-weight:400}
#tv .hero .sub{font-size:clamp(18px,2.3vw,30px);text-transform:uppercase;letter-spacing:.02em;line-height:1.25;margin:34px auto 0;max-width:900px;font-weight:500}
#tv .hero .sub b{color:var(--terra2);font-weight:600}
#tv .hero .txt{max-width:640px;margin:20px auto 40px;color:#e3d2c4;font-size:17px}
#tv .hero .sign{font-size:clamp(30px,4vw,46px);color:var(--bege);margin-bottom:18px;display:block}
#tv .stitch{position:absolute;left:0;right:0;height:120px;z-index:-1;pointer-events:none;opacity:.7}
#tv .stitch path{stroke:var(--terra2);stroke-width:2;fill:none;stroke-dasharray:10 9;animation:tvsew 30s linear infinite}
@keyframes tvsew{to{stroke-dashoffset:-760}}
/* secções */
#tv section{padding:clamp(72px,10vw,130px) 0;position:relative}
#tv .h2{font-size:clamp(40px,6vw,82px);text-transform:uppercase;text-align:center;color:var(--terra2);font-weight:500;max-width:1000px;margin:0 auto}
#tv .lead{text-align:center;color:#d9c6b8;max-width:640px;margin:22px auto 0;font-size:18px}
/* passos */
#tv .steps{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:64px}
#tv .step{background:var(--terra);color:#fff;padding:34px 30px 32px;display:grid;grid-template-columns:auto 1fr;gap:6px 22px;align-items:start;transition:transform .25s,background .25s}
#tv .step:hover{transform:translateY(-6px);background:#bd774f}
#tv .step .n{font:600 clamp(64px,7vw,96px)/.8 var(--sans);letter-spacing:-.05em;grid-row:span 3}
#tv .step h3{font:700 17px/1.2 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--noite)}
#tv .step p{font-size:15.5px;line-height:1.5}
#tv .step small{font:600 11px/1 var(--sans);letter-spacing:.2em;text-transform:uppercase;opacity:.8;margin-top:10px}
/* porquê agora */
#tv .now{padding-top:20px}
#tv .panel{background:var(--choc);position:relative;padding:clamp(40px,7vw,96px) clamp(24px,6vw,90px) 0;overflow:visible}
#tv .panel .cut{position:absolute;right:clamp(-10px,2vw,40px);top:-60px;width:min(40%,470px);aspect-ratio:3/4;background:var(--photo) center/cover;clip-path:polygon(6% 2%,97% 0,100% 94%,3% 100%);box-shadow:0 30px 60px rgba(0,0,0,.4);transform:rotate(2.5deg)}
#tv .panel .cut:after{content:"";position:absolute;inset:14px;border:1px dashed rgba(246,237,228,.6)}
#tv .panel h2{font-size:clamp(38px,5.4vw,74px);max-width:640px;color:var(--creme);line-height:1}
#tv .panel h2 em{color:var(--terra2)}
#tv .forces{list-style:none;max-width:600px;margin:30px 0 0;display:grid;gap:14px}
#tv .forces li{padding-left:34px;position:relative;color:#e3d2c4}
#tv .forces li:before{content:"";position:absolute;left:0;top:12px;width:20px;border-top:2px dashed var(--terra2)}
#tv .forces b{color:#fff;font-weight:600}
#tv .vs{display:grid;grid-template-columns:1fr 1fr;gap:clamp(18px,3vw,46px);max-width:900px;margin:56px 0 0;position:relative;top:clamp(40px,6vw,80px)}
#tv .col{padding:34px clamp(20px,3vw,36px) 26px;text-align:center}
#tv .col h3{font:700 clamp(20px,2.2vw,26px)/1.2 var(--sans);margin-bottom:18px}
#tv .col li{list-style:none;padding:15px 0;border-bottom:1px solid currentColor;border-color:rgba(43,28,22,.35);font-size:16.5px}
#tv .col .res{margin-top:22px;padding:20px 18px;font-size:16px;line-height:1.45}
#tv .col .res b{display:block;margin-bottom:4px}
#tv .col.a{background:var(--creme);color:var(--choc)}
#tv .col.a .res{background:var(--choc);color:var(--creme)}
#tv .col.b{background:var(--terra);color:#fff}
#tv .col.b li{border-color:rgba(255,255,255,.4)}
#tv .col.b .res{background:#fff;color:var(--choc)}
#tv .col.a li s{text-decoration-color:var(--terra);text-decoration-thickness:2px}
/* provas */
#tv .proof{padding:clamp(110px,11vw,140px) 0 40px}
#tv .nums{display:grid;grid-template-columns:repeat(3,1fr);border-top:1px solid rgba(191,167,149,.3);border-bottom:1px solid rgba(191,167,149,.3)}
#tv .nums div{padding:34px 20px;text-align:center}
#tv .nums div+div{border-left:1px solid rgba(191,167,149,.3)}
#tv .nums b{display:block;white-space:nowrap;font:500 clamp(38px,4.2vw,58px)/1 var(--serif);color:var(--terra2)}
#tv .nums span{font-size:14px;letter-spacing:.06em;color:#d9c6b8}
#tv .marq{overflow:hidden;margin-top:34px;mask-image:linear-gradient(90deg,transparent,#000 10%,#000 90%,transparent)}
#tv .marq .r{display:flex;gap:34px;align-items:center;width:max-content;animation:tvmq 38s linear infinite}
#tv .marq span{font:500 clamp(26px,3vw,40px)/1 var(--serif);color:var(--bege);white-space:nowrap}
#tv .marq i{font-style:normal;opacity:.6}
@keyframes tvmq{to{transform:translateX(-50%)}}
/* soluções */
#tv .offer{margin-top:56px;padding:clamp(34px,5vw,64px) clamp(22px,5vw,72px)}
#tv .offer.f{background:var(--choc2)}
#tv .offer.t{background:var(--terra);margin-top:26px}
#tv .ohead{display:grid;grid-template-columns:auto 1fr;gap:clamp(20px,4vw,48px);align-items:center}
#tv .oname{font:400 clamp(54px,8vw,110px)/.85 var(--serif);text-transform:uppercase;color:#fff;letter-spacing:-.02em}
#tv .oname b{display:block;font:800 .6em/1 var(--sans);letter-spacing:-.03em}
#tv .offer.f .oname b{color:var(--terra2)}
#tv .offer.t .oname b{color:var(--noite)}
#tv .odesc{font-size:clamp(19px,2.1vw,27px);line-height:1.3;max-width:520px}
#tv .odesc small{display:block;font-size:14px;letter-spacing:.06em;margin-top:12px;opacity:.85}
#tv .tiles{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin:40px 0 28px}
#tv .offer.t .tiles{grid-template-columns:repeat(4,1fr)}
#tv .tile{min-height:150px;padding:20px;display:flex;flex-direction:column;justify-content:center;text-align:center;font:700 16.5px/1.3 var(--sans);transition:transform .2s}
#tv .tile:hover{transform:translateY(-4px)}
#tv .tile small{display:block;font-weight:500;font-size:13.5px;margin-top:8px;opacity:.85}
#tv .offer.f .tile{background:#4a3025;color:var(--terra2)}
#tv .offer.f .tile small{color:#e3d2c4}
#tv .offer.t .tile{background:var(--choc);color:#fff}
#tv .entry{text-align:center;margin-top:30px;color:#d9c6b8}
#tv .entry a{color:var(--terra2);border-bottom:1px solid;font-weight:600}
/* quem */
#tv .who{display:grid;grid-template-columns:1.05fr 1fr;gap:clamp(28px,5vw,70px);align-items:center;margin-top:60px}
#tv .who .ph{border:3px solid var(--terra);aspect-ratio:4/5;background:var(--photo) center 20%/cover}
#tv .who h3{font:800 clamp(34px,4.4vw,58px)/.95 var(--sans);text-transform:uppercase;color:var(--terra2);letter-spacing:-.02em}
#tv .who .at{color:var(--bege);margin:8px 0 22px;display:inline-block}
#tv .who .role{font-weight:700;color:#fff;margin-bottom:14px}
#tv .who p{color:#e3d2c4;margin-bottom:14px}
#tv .who .sig{font-size:44px;color:var(--terra2);margin-top:10px}
#tv .strip{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:22px}
#tv .strip div{aspect-ratio:1;background:var(--photo) center/cover;border:1px solid rgba(191,167,149,.35)}
/* vozes */
#tv .voices{overflow:hidden;margin-top:56px}
#tv .voices .r{display:flex;gap:18px;width:max-content;animation:tvmq 70s linear infinite}
#tv .voices:hover .r{animation-play-state:paused}
#tv .voices figure{width:340px;background:var(--creme);color:var(--choc);padding:26px 24px;flex:none}
#tv .voices blockquote{font:500 22px/1.25 var(--serif)}
#tv .voices u{text-decoration-color:var(--terra);text-decoration-thickness:2px;text-underline-offset:3px}
#tv .voices figcaption{font:600 11px/1 var(--sans);letter-spacing:.18em;text-transform:uppercase;color:var(--terra);margin-top:16px}
/* fecho */
#tv .end{background:var(--terra);text-align:center}
#tv .end h2{font-size:clamp(42px,6.4vw,92px);text-transform:uppercase;color:#fff;max-width:1000px;margin:0 auto}
#tv .end h2 em{color:var(--noite);text-transform:none}
#tv .end p{max-width:560px;margin:22px auto 36px;font-size:18px}
#tv .end .btns{display:flex;gap:14px;justify-content:center;flex-wrap:wrap}
#tv .end .btn.l{border-color:rgba(255,255,255,.6)}
#tv .foot{padding:34px 0;font-size:13px;color:#a8917f}
#tv .foot .w{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
#tv .foot a:hover{color:var(--terra2)}

/* casos */
#tv .clips{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin-top:56px}
#tv .clip{background:#fff;color:var(--choc);border:4px solid #fff;outline:1px solid rgba(191,167,149,.4);display:flex;flex-direction:column;transition:transform .25s}
#tv .clip:hover{transform:translateY(-6px) rotate(-.4deg)}
#tv .clip .bar{background:var(--esc);color:var(--creme);font:700 12px/1 var(--sans);letter-spacing:.22em;text-transform:uppercase;padding:16px 18px;text-align:center}
#tv .clip:nth-child(2) .bar{background:var(--terra)}#tv .clip:nth-child(3) .bar{background:var(--noite)}#tv .clip:nth-child(4) .bar{background:var(--terra2)}
#tv .clip h3{font:600 25px/1.1 var(--serif);padding:20px 18px 10px}
#tv .clip p{font-size:14.5px;line-height:1.55;padding:0 18px;color:#5a463c}
#tv .clip .q{margin-top:auto;padding:16px 18px 20px;font:500 italic 19px/1.2 var(--serif);color:var(--terra)}
/* diagnóstico */
#tv .diag{background:var(--choc);display:grid;grid-template-columns:1fr 1fr;gap:clamp(30px,5vw,70px);align-items:center;padding:clamp(40px,7vw,90px) clamp(22px,6vw,80px)}
#tv .diag h2{font-size:clamp(46px,6.4vw,96px);color:var(--terra2);line-height:.92}
#tv .diag p{font-size:clamp(18px,1.8vw,23px);color:#e3d2c4;margin:24px 0 34px;line-height:1.4}
#tv .mock{background:var(--noite);position:relative;min-height:450px}
#tv .sheet{position:absolute;background:var(--creme);color:var(--choc);padding:18px 20px;box-shadow:0 24px 50px rgba(0,0,0,.45);font-size:12.5px;line-height:1.4}
#tv .sheet h4{font:700 10.5px/1 var(--sans);letter-spacing:.2em;text-transform:uppercase;color:var(--terra);margin-bottom:12px}
#tv .sheet.s1{left:4%;top:6%;width:52%;transform:rotate(-3deg);background:var(--esc);color:var(--creme)}
#tv .sheet.s1 h4{color:var(--bege)}
#tv .sheet.s1 b{display:block;font:500 24px/1.05 var(--serif);color:#fff;margin-bottom:8px}
#tv .sheet.s2{right:4%;top:30%;width:39%;transform:rotate(2.5deg)}
#tv .meter{margin:6px 0 12px}
#tv .meter span{display:block;height:10px;background:#e6d6c8;position:relative;margin-top:5px}
#tv .meter span i{position:absolute;inset:0 auto 0 0;background:var(--terra)}
#tv .sheet.s3{left:8%;bottom:6%;width:50%;transform:rotate(-1deg);border-top:4px solid var(--terra)}
#tv .sheet ol{padding-left:18px}#tv .sheet li{margin:3px 0}
#tv .tagx{position:absolute;right:8%;bottom:8%;font-size:40px;color:var(--terra2);transform:rotate(-6deg)}
/* perguntas */
#tv .faqh{font:400 clamp(26px,3vw,38px)/1 var(--sans);text-transform:uppercase;color:var(--terra2);letter-spacing:.02em}
#tv .faqh b{font-weight:800}
#tv .faq{display:grid;gap:14px;margin-top:34px}
#tv .faq details{background:var(--choc);border-radius:22px;overflow:hidden}
#tv .faq summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:clamp(18px,4vw,50px);padding:clamp(22px,3vw,38px) clamp(22px,4vw,60px);font-size:clamp(18px,1.9vw,24px);color:var(--terra2)}
#tv .faq summary::-webkit-details-marker{display:none}
#tv .faq .n{font:800 clamp(36px,4.4vw,60px)/1 var(--sans);letter-spacing:-.04em;min-width:1.5em}
#tv .faq summary span:nth-child(2){flex:1}
#tv .faq summary i{width:22px;height:22px;position:relative;flex:none}
#tv .faq summary i:before,#tv .faq summary i:after{content:"";position:absolute;background:var(--terra2);left:0;right:0;top:9px;height:4px;transition:transform .3s}
#tv .faq summary i:after{transform:rotate(90deg)}
#tv .faq details[open] summary i:after{transform:rotate(0)}
#tv .faq details p{padding:0 clamp(22px,4vw,60px) 32px calc(clamp(22px,4vw,60px) + 1.5em + clamp(18px,4vw,50px));color:#e3d2c4;max-width:900px}
/* rodapé */
#tv .foot2{background:#150d09;padding:60px 0 30px;font-size:15px;color:var(--creme)}
#tv .foot2 .row{display:flex;justify-content:space-between;align-items:flex-end;gap:30px;flex-wrap:wrap;padding-bottom:34px;border-bottom:1px solid rgba(246,237,228,.4)}
#tv .foot2 .logo{font:400 42px/1 var(--serif);color:#fff;margin-bottom:6px}
#tv .foot2 .logo + .script{font-size:30px;color:var(--terra2);margin-bottom:24px}
#tv .foot2 p{margin-top:8px;color:#e3d2c4}
#tv .icons{display:flex;gap:16px}
#tv .icons a{width:44px;height:44px;border:1px solid rgba(246,237,228,.35);display:grid;place-items:center;transition:background .2s,border-color .2s}
#tv .icons a:hover{background:var(--terra);border-color:var(--terra)}
#tv .icons svg{width:20px;height:20px}
#tv .foot2 .base{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;padding-top:24px;font-size:14px}
#tv .foot2 .base a{text-decoration:underline;text-underline-offset:3px}
#tv .foot2 .base a:hover{color:var(--terra2)}
@media (max-width:1000px){#tv .clips{grid-template-columns:1fr 1fr}}
@media (max-width:900px){#tv .diag{grid-template-columns:1fr}#tv .mock{min-height:430px}}
@media (max-width:560px){#tv .clips{grid-template-columns:1fr}#tv .sheet{font-size:11.5px}#tv .sheet.s1 b{font-size:19px}#tv .faq details p{padding-left:clamp(22px,4vw,60px)}}
/* animação de entrada */
#tv .rv{opacity:0;transform:translateY(28px);transition:opacity .8s ease,transform .8s ease}
#tv .rv.on{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){#tv *{animation:none!important;transition:none!important}#tv .rv{opacity:1;transform:none}}
/* telemóvel */
@media (max-width:900px){
 #tv .top nav{display:none}
 #tv .steps,#tv .vs,#tv .who{grid-template-columns:1fr}
 #tv .panel .cut{position:relative;right:auto;top:auto;width:78%;margin:0 0 30px auto;transform:rotate(2deg)}
 #tv .panel{display:flex;flex-direction:column}
 #tv .panel .cut{order:-1;margin-top:-40px}
 #tv .tiles,#tv .offer.t .tiles{grid-template-columns:1fr 1fr}
 #tv .tile{min-height:110px}
 #tv .ohead{grid-template-columns:1fr}
 #tv .nums{grid-template-columns:1fr}
 #tv .nums div+div{border-left:0;border-top:1px solid rgba(191,167,149,.3)}
 #tv .vs{top:40px}
}
@media (max-width:520px){
 #tv .tiles,#tv .offer.t .tiles{grid-template-columns:1fr}
 #tv .step{grid-template-columns:1fr}
 #tv .step .n{grid-row:auto;margin-bottom:8px}
 #tv .voices figure{width:280px}
 #tv .btn{width:100%;justify-content:center}
}
/* Elementor / tema: esconder cabeçalho e rodapé do tema e tirar margens */
body:has(#tv)::before,body:has(#tv)::after{display:none!important;content:none!important}
body:has(#tv){background:#1c120d!important}
body:has(#tv) header.header,body:has(#tv) .header-main,body:has(#tv) footer.site-footer,body:has(#tv) .nv-page-title-wrap,body:has(#tv) .nv-page-title{display:none!important}
body:has(#tv) .neve-main,body:has(#tv) .container,body:has(#tv) .single-page-container{max-width:none!important;padding:0!important;margin:0!important;width:100%!important}
.e-con:has(#tv),.e-con-inner:has(#tv),.elementor-section:has(#tv),.elementor-container:has(#tv),.elementor-column:has(#tv),.elementor-widget-wrap:has(#tv),.elementor-element:has(#tv),.elementor-widget-container:has(#tv){max-width:none!important;width:100%!important;padding:0!important;margin:0!important;--padding-top:0px;--padding-right:0px;--padding-bottom:0px;--padding-left:0px;--container-max-width:100%;--content-width:100%;--gap:0px}
"""

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
WA = f"https://wa.me/{WHATSAPP}"

HTML = f"""<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400;1,500&family=Raleway:wght@400;500;600;700;800&family=Dr+Sugiyama&display=swap">
<style>{CSS}</style>
<div id="tv">

<header class="top"><div class="w">
  <a class="brand" href="/">Tânia Silveira<small>Estratégia para moda e têxtil</small></a>
  <nav><a href="/marcas-de-moda/">Marcas de moda</a><a href="/empresas/">Empresas</a><a href="/servicos/">Serviços</a><a href="/blog/">Blog</a><a href="/sobre/">Sobre</a></nav>
</div></header>

<div class="hero">
  <div class="bg" style="--bgimg:url({HERO})"></div>
  <svg class="stitch" style="top:22%" viewBox="0 0 1440 120" preserveAspectRatio="none"><path d="M-20 90 C 300 10, 520 120, 760 60 S 1200 0, 1460 70"/></svg>
  <svg class="stitch" style="bottom:12%" viewBox="0 0 1440 120" preserveAspectRatio="none"><path d="M-20 30 C 260 110, 600 0, 860 70 S 1240 110, 1460 20"/></svg>
  <div class="w">
    <span class="script sign rv">feito no chão de fábrica</span>
    <h1 class="rv">Estrutura<br><em>antes do</em> crescimento</h1>
    <p class="sub rv">Construo marcas de moda e empresas têxteis com <b>margem, direção e decisão</b></p>
    <p class="txt rv">{ANOS} anos de produto, produção e gestão comercial aplicados ao teu negócio. Sem teoria. Com critério.</p>
    <a class="btn t rv" href="{LINKS['diagnostico']}">Quero perceber o meu negócio {ARROW}</a>
  </div>
</div>

<section>
  <div class="w">
    <h2 class="h2 rv">O trabalho começa no teu negócio. Não no teu feed.</h2>
    <div class="steps">
      <div class="step rv"><span class="n">01</span><h3>Diagnóstico</h3><p>Encontro o gargalo real: produto, margem, posicionamento ou decisão.</p><small>Primeiro passo</small></div>
      <div class="step rv"><span class="n">02</span><h3>Estrutura</h3><p>Desenho a lógica de coleção, preço, fornecedores e prioridades.</p><small>Plano com números</small></div>
      <div class="step rv"><span class="n">03</span><h3>Implementação</h3><p>Acompanho a execução até a decisão passar a ser tua.</p><small>Lado a lado</small></div>
    </div>
  </div>
</section>

<section class="now">
  <div class="w">
    <div class="panel">
      <div class="cut rv" style="--photo:url({FITA})"></div>
      <span class="kick rv">Porquê agora</span>
      <h2 class="rv" style="margin-top:16px">O têxtil está a mudar de regras. <em>Quem não tem estrutura sente primeiro.</em></h2>
      <ul class="forces rv">
        <li><b>Preço esmagado.</b> A moda ultra rápida baixou a fasquia. Competir no preço já não paga a produção.</li>
        <li><b>Custos a subir.</b> Matéria-prima, mão de obra e energia. Sem margem calculada, cada encomenda é um risco.</li>
        <li><b>Regras europeias novas.</b> As grandes empresas já não podem destruir roupa por vender e o passaporte digital do produto está a caminho. Stock parado passa a ser um problema maior.</li>
        <li><b>Clientes mais exigentes.</b> Querem saber onde, como e por quem foi feito. Isso pede produto e cadeia organizados.</li>
      </ul>
      <div class="vs">
        <div class="col a rv">
          <h3>Como a maioria tenta crescer:</h3>
          <ul><li>Coleção decidida por gosto</li><li>Preço feito a olho</li><li>Fornecedor escolhido à pressa</li><li>Stock parado no armazém</li><li>Mais seguidores, as mesmas vendas</li></ul>
          <div class="res"><b>Resultado:</b>muito trabalho, margem apertada e decisões a apagar fogos.</div>
        </div>
        <div class="col b rv">
          <h3>Como cresce uma marca com estrutura:</h3>
          <ul><li>Coleção com lógica de produto</li><li>Preço com margem calculada</li><li>Fornecedor certo para o volume certo</li><li>Produção alinhada com a venda</li><li>Comunicação com produto que a sustenta</li></ul>
          <div class="res"><b>Resultado:</b>margem que paga o negócio, decisões com critério e crescimento previsível.</div>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="proof">
  <div class="w">
    <div class="nums rv">
      <div><b>{ANOS} anos</b><span>de chão de fábrica</span></div>
      <div><b>+30</b><span>empreendedores trocaram o improviso por estratégia</span></div>
      <div><b>Moda e têxtil</b><span>de Guimarães para todo o país</span></div>
    </div>
  </div>
  <div class="marq" aria-label="Marcas acompanhadas"><div class="r">{logos}{logos}</div></div>
</section>

<section>
  <div class="w">
    <h2 class="h2 rv">As minhas soluções</h2>
    <p class="lead rv">Para marcas de moda e empresas têxteis. Cada uma começa por perceber o teu negócio.</p>

    <div class="offer f rv">
      <div class="ohead">
        <div class="oname">Método<b>FIBRA</b></div>
        <p class="odesc">O acompanhamento 1:1 para a tua marca ou empresa ganhar direção, margem e decisões com critério.<small>Mentalidade · Produto · Digital</small></p>
      </div>
      <div class="tiles">
        <div class="tile">Diagnóstico profundo<small>onde está o gargalo</small></div>
        <div class="tile">Produto e coleção<small>lógica, não gosto</small></div>
        <div class="tile">Preço e margem<small>números que fecham</small></div>
        <div class="tile">Fornecedores e produção<small>o parceiro certo</small></div>
        <div class="tile">6 meses<small>lado a lado</small></div>
      </div>
      <a class="btn c" href="/metodo-fibra/">Quero conhecer o Método FIBRA {ARROW}</a>
    </div>

    <div class="offer t rv">
      <div class="ohead">
        <div class="oname">Tafetá<b>360</b></div>
        <p class="odesc">A consultoria para quem já tem base e quer saber exatamente onde afinar.<small>Para marcas e empresas</small></p>
      </div>
      <div class="tiles">
        <div class="tile">Sessão estratégica de 2 horas</div>
        <div class="tile">Plano de ação claro</div>
        <div class="tile">Seguimento ao fim de 1 mês</div>
        <div class="tile">Presencial ou online</div>
      </div>
      <a class="btn c" href="/consultoria-tafeta-360/">Quero conhecer a Tafetá 360 {ARROW}</a>
    </div>

    <p class="entry rv">Não sabes por onde começar? <a href="/diagnostico-alinhavar/">Começa pelo Diagnóstico Alinhavar</a>.</p>
  </div>
</section>

<section style="padding-top:20px">
  <div class="w">
    <h2 class="h2 rv">Quem está contigo</h2>
    <p class="lead rv">Uma pessoa. Do primeiro diagnóstico à última decisão.</p>
    <div class="who">
      <div class="rv"><div class="ph" style="--photo:url({TANIA})"></div></div>
      <div class="rv">
        <h3>Tânia Silveira</h3>
        <a class="at" href="{LINKS['instagram']}" target="_blank" rel="noopener">@taniasilveira.pt</a>
        <p class="role">Estrategista de marcas de moda e negócios têxteis.</p>
        <p>{ANOS} anos dentro da indústria: produto, produção, planeamento e gestão comercial. Sei como uma peça nasce, quanto custa e onde se perde dinheiro.</p>
        <p>Nasci em Chaves, cresci em Carrazedo de Montenegro e trabalho a partir de Guimarães. Não dou ideias soltas. Dou método.</p>
        <div class="strip"><div style="--photo:url({TECIDOS})"></div><div style="--photo:url({MOOD})"></div></div>
        <div class="script sig">Bora fazer acontecer</div>
      </div>
    </div>
  </div>
  <div class="voices" aria-label="Mensagens de clientes"><div class="r">{quotes}{quotes}</div></div>
</section>

<section>
  <div class="w">
    <h2 class="h2 rv">O método no terreno</h2>
    <p class="lead rv">Casos reais, contados como aconteceram. Sem números inventados.</p>
    <div class="clips">{cases}</div>
  </div>
</section>

<section style="padding-top:0">
  <div class="w">
    <div class="diag">
      <div>
        <h2 class="rv">Queres perceber o que trava a tua marca?</h2>
        <p class="rv">Pede o Diagnóstico Alinhavar. Analiso o momento do teu negócio e mostro-te o gargalo real e o que tens de fazer primeiro.</p>
        <a class="btn t rv" href="{LINKS['diagnostico']}">Quero o diagnóstico {ARROW}</a>
      </div>
      <div class="mock rv" aria-hidden="true">
        <div class="sheet s1"><h4>O gargalo central</h4><b>Não é falta de vendas. É preço sem margem.</b>Peças a vender bem, a 38% de margem real.</div>
        <div class="sheet s2"><h4>Margem por peça</h4>Atual<div class="meter"><span><i style="width:38%"></i></span></div>Alvo<div class="meter"><span><i style="width:62%;background:var(--esc)"></i></span></div></div>
        <div class="sheet s3"><h4>Prioridades</h4><ol><li>Rever custo e preço das 5 peças principais</li><li>Cortar referências que não pagam o stock</li><li>Renegociar mínimos com o fornecedor</li></ol></div>
        <span class="script tagx">alinhavar</span>
      </div>
    </div>
  </div>
</section>

<section style="padding-top:0">
  <div class="w">
    <h2 class="faqh rv">Tira as tuas <b>dúvidas</b></h2>
    <div class="faq">{faq}</div>
  </div>
</section>

<footer class="foot2"><div class="w">
  <div class="row">
    <div>
      <div class="logo">Tânia Silveira</div>
      <div class="script">estratégia para moda e têxtil</div>
      <p>NIF {NIF}</p>
      <p>{MORADA}</p>
    </div>
    <div class="icons">
      <a href="mailto:contacto@taniasilveira.pt" aria-label="Email"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="5" width="18" height="14" rx="1"/><path d="m3 7 9 6 9-6"/></svg></a>
      <a href="{WA}" target="_blank" rel="noopener" aria-label="WhatsApp"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7a2.8 2.8 0 0 0 1.8-1.3 2.3 2.3 0 0 0 .2-1.3c-.1-.1-.2-.2-.4-.3Z"/></svg></a>
      <a href="{LINKS['instagram']}" target="_blank" rel="noopener" aria-label="Instagram"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg></a>
      <a href="{LINKS['linkedin']}" target="_blank" rel="noopener" aria-label="LinkedIn"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM3 9.5h4V21H3zM9.5 9.5h3.8v1.6h.1a4.2 4.2 0 0 1 3.8-2c4 0 4.8 2.6 4.8 6V21h-4v-5.2c0-1.2 0-2.9-1.8-2.9s-2 1.4-2 2.8V21h-4z"/></svg></a>
    </div>
  </div>
  <div class="base"><span>© 2026 Tânia Silveira | Todos os direitos reservados</span><span><a href="/politica-de-privacidade/">Privacidade</a> · <a href="/politica-de-cookies/">Cookies</a> · <a href="/termos-e-condicoes/">Termos</a> · <a href="/informacao-legal/">Informação legal</a> · <a href="https://www.livroreclamacoes.pt" target="_blank" rel="noopener">Livro de Reclamações</a></span></div>
</div></footer>

</div>
<script>
(function(){{var els=document.querySelectorAll('#tv .rv');
if(!('IntersectionObserver' in window)){{els.forEach(function(e){{e.classList.add('on')}});return}}
var io=new IntersectionObserver(function(en){{en.forEach(function(x){{if(x.isIntersecting){{x.target.classList.add('on');io.unobserve(x.target)}}}})}},{{threshold:.12}});
els.forEach(function(e,i){{e.style.transitionDelay=(i%4)*80+'ms';io.observe(e)}});}})();
</script>
"""

out_paste = os.path.join(ROOT, "paginas-html", "nova-estrutura.html")
open(out_paste, "w", encoding="utf-8").write(HTML)
d = os.path.join(ROOT, "site", "nova-estrutura")
os.makedirs(d, exist_ok=True)
open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
    '<!doctype html><html lang="pt-PT"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<meta name="robots" content="noindex"><title>Tânia Silveira · Estrutura antes do crescimento</title></head><body style="margin:0">'
    + HTML + "</body></html>")
print(out_paste, os.path.getsize(out_paste) // 1024, "KB")
