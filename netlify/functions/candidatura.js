// POST /.netlify/functions/candidatura — candidaturas (Diagnóstico Alinhavar e Método FIBRA).
// Envia tudo para contacto@taniasilveira.pt e uma confirmação à candidata, ambas de contacto@.
const { enviar, moldura, linha, esc } = require('./_email');

const TIPOS = {
  diagnostico: { nome: 'Diagnóstico Alinhavar', resposta: 'Se a tua marca for para este diagnóstico, respondo-te nos próximos dias com o link para marcares a sessão.' },
  fibra: { nome: 'Método FIBRA', resposta: 'Vou analisar tudo com atenção e vais receber uma mensagem minha, quer sejas ou não selecionada.' }
};
const INTERNOS = new Set(['form-name', 'bot-field', 'tipo', 'indicativo', 'tel', 'consentimento']);
const ROTULOS = {
  nome: 'Nome', email: 'Email', telemovel: 'Telemóvel', instagram: 'Instagram', site: 'Site', funcao: 'Função no negócio',
  idade_marca: 'Idade da marca', fase: 'Fase', faturacao: 'Faturação mensal', trava: 'O que trava', tentou: 'Já tentou', agora: 'Porquê agora',
  objetivo: 'Objetivo e porquê a FIBRA', dificuldade: 'Maior dificuldade', seis_meses: 'O que quer alcançar em 6 meses',
  sucesso: 'O que tem de acontecer para ficar feliz', pagamento: 'Pagamento', inicio: 'Quando quer começar'
};

exports.handler = async (event) => {
  if (event.httpMethod !== 'POST') return { statusCode: 405, body: '' };
  const f = Object.fromEntries(new URLSearchParams(event.body || ''));
  if (f['bot-field']) return { statusCode: 200, body: 'ok' };
  const t = TIPOS[f.tipo] || TIPOS.diagnostico;
  if (!f.nome || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email || '')) return { statusCode: 400, body: 'dados em falta' };
  const linhas = Object.keys(f).filter(k => !INTERNOS.has(k) && f[k]).map(k => linha(ROTULOS[k] || k, esc(f[k]).replace(/\n/g, '<br>'))).join('');
  try {
    await enviar({ para: 'contacto@taniasilveira.pt', responderA: f.email, assunto: `Candidatura ${t.nome}: ${f.nome}`,
      html: moldura(`Candidatura · ${t.nome}`, `<table role="presentation" width="100%" cellpadding="0" cellspacing="0">${linhas}</table>`) });
    await enviar({ para: f.email, assunto: `Recebi a tua candidatura ao ${t.nome}`,
      html: moldura('Recebi a tua candidatura.', `<p style="margin:0 0 18px">Olá ${esc(f.nome.split(' ')[0])},</p>
<p style="margin:0 0 18px">Obrigada por partilhares comigo o teu momento atual e os teus desafios.</p>
<p style="margin:0 0 18px">${t.resposta}</p>
<p style="margin:0">A tua estrategista,<br><span style="font:italic 22px Georgia,serif;color:#b26d47">Tânia Silveira</span></p>`) });
    return { statusCode: 200, body: '{"ok":true}' };
  } catch (e) { console.error(e); return { statusCode: 500, body: 'erro' }; }
};
