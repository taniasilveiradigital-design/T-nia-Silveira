// POST /.netlify/functions/candidatura — candidatura ao Diagnóstico Alinhavar.
// Envia a candidatura para contacto@taniasilveira.pt e uma confirmação à candidata, ambas de contacto@.
const { enviar, moldura, linha, esc } = require('./_email');

exports.handler = async (event) => {
  if (event.httpMethod !== 'POST') return { statusCode: 405, body: '' };
  const f = Object.fromEntries(new URLSearchParams(event.body || ''));
  if (f['bot-field']) return { statusCode: 200, body: 'ok' };
  if (!f.nome || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email || '')) return { statusCode: 400, body: 'dados em falta' };
  const campos = [['Nome', f.nome], ['Email', f.email], ['Telemóvel', f.telemovel], ['Instagram', f.instagram], ['Site', f.site],
    ['Fase', f.fase], ['Faturação mensal', f.faturacao], ['O que trava', f.trava], ['Já tentou', f.tentou], ['Porquê agora', f.agora]];
  try {
    await enviar({
      para: 'contacto@taniasilveira.pt', responderA: f.email,
      assunto: `Candidatura ao Diagnóstico: ${f.nome}`,
      html: moldura('Nova candidatura', `<table role="presentation" width="100%" cellpadding="0" cellspacing="0">${campos.map(([a, b]) => linha(a, esc(b) || '—')).join('')}</table>`)
    });
    await enviar({
      para: f.email, assunto: 'Recebi a tua candidatura ao Diagnóstico Alinhavar',
      html: moldura('Recebi a tua candidatura.', `<p style="margin:0 0 18px">Olá ${esc(f.nome.split(' ')[0])},</p>
<p style="margin:0 0 18px">Obrigada por te candidatares ao Diagnóstico Alinhavar. Leio cada candidatura com atenção, antes de dizer que sim.</p>
<p style="margin:0 0 18px">Se a tua marca for para este diagnóstico, respondo-te nos próximos dias com o link para marcares a sessão.</p>
<p style="margin:0">Bora fazer acontecer.</p>`)
    });
    return { statusCode: 200, body: '{"ok":true}' };
  } catch (e) { console.error(e); return { statusCode: 500, body: 'erro' }; }
};
