/* Candidatura ao Diagnóstico Alinhavar — formulário por passos */
(function () {
  var f = document.getElementById('cand'); if (!f) return;
  var steps = f.querySelectorAll('.cd-step'), prog = document.querySelectorAll('.cd-prog li'), i = 0;
  function go(n) {
    i = n; steps.forEach(function (s, k) { s.hidden = k !== n; });
    prog.forEach(function (li, k) { li.classList.toggle('on', k <= n); });
    var first = steps[n].querySelector('input,select,textarea'); if (first && n) first.focus({ preventScroll: true });
    f.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function valid(s) {
    var ok = true; s.querySelectorAll('input,select,textarea').forEach(function (el) { if (!el.checkValidity()) { if (ok) el.reportValidity(); ok = false; } });
    if (s.querySelector('.cd-radio') && !s.querySelector('.cd-radio input:checked')) { ok = false; s.querySelector('.cd-radio').classList.add('err'); }
    return ok;
  }
  f.addEventListener('change', function (e) { var r = e.target.closest('.cd-radio'); if (r) r.classList.remove('err'); });
  f.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.next !== undefined) { e.preventDefault(); if (valid(steps[i])) go(i + 1); }
    if (b.dataset.prev !== undefined) { e.preventDefault(); go(i - 1); }
  });
  f.addEventListener('submit', function (e) {
    e.preventDefault(); if (!valid(steps[i])) return;
    var btn = f.querySelector('button[type=submit]'), msg = f.querySelector('.cd-msg'); btn.disabled = true; msg.textContent = '';
    var tel = f.elements.indicativo.value + ' ' + f.elements.tel.value; f.elements.telemovel.value = tel;
    var api = f.dataset.api, body = new URLSearchParams(new FormData(f)).toString();
    fetch(api ? api + '/candidatura' : '/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: body })
      .then(function (r) { if (!r.ok) throw 0; go(steps.length - 1); })
      .catch(function () { btn.disabled = false; msg.textContent = 'Não foi possível enviar agora. Tenta de novo ou escreve para contacto@taniasilveira.pt.'; });
  });
})();
