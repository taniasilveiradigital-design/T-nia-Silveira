/* Envio de formulários: Netlify ('/') ou, no WordPress/Elementor, o endereço em window.TS_FORM_ENDPOINT */
window.TS_POST = function (form, apiUrl) {
  if (apiUrl) return fetch(apiUrl, { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(new FormData(form)).toString() });
  if (window.TS_FORM_ENDPOINT) {
    var fd = new FormData(form); fd.delete('form-name'); fd.delete('bot-field');
    if (!fd.get('_subject')) fd.append('_subject', 'Site · ' + (form.getAttribute('name') || 'formulário'));
    return fetch(window.TS_FORM_ENDPOINT, { method: 'POST', headers: { Accept: 'application/json' }, body: fd });
  }
  return fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(new FormData(form)).toString() });
};
(function(){
  var b=document.getElementById('burger'),n=document.getElementById('nav');
  if(b&&n){b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)});}
  var els=document.querySelectorAll('.rise');
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})},{threshold:.15});
    els.forEach(function(el){io.observe(el)});
  } else els.forEach(function(el){el.classList.add('in')});
})();
