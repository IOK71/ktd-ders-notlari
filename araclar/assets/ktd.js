/* KTD Ders Notları — sayfa davranışları */
(function () {
  'use strict';
  function ready(fn) { if (document.readyState !== 'loading') fn(); else document.addEventListener('DOMContentLoaded', fn); }
  ready(function () {
    var body = document.body;
    /* menü (telefon) */
    var md = document.getElementById('menu-dugme');
    if (md) md.addEventListener('click', function () { body.classList.toggle('menu-acik'); });
    document.querySelectorAll('#yan a').forEach(function (a) {
      a.addEventListener('click', function () { body.classList.remove('menu-acik'); });
    });
    /* okuma ilerlemesi */
    var bar = document.getElementById('ilerleme');
    function prog() {
      var h = document.documentElement;
      var p = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight);
      bar.style.width = (100 * p).toFixed(1) + '%';
    }
    window.addEventListener('scroll', prog, { passive: true }); prog();
    /* yan menüde görünen kısmı işaretle */
    var links = Array.prototype.slice.call(document.querySelectorAll('.yan-kisimlar a[data-hedef]'));
    var heads = links.map(function (a) { return document.getElementById(a.dataset.hedef); });
    function spy() {
      var y = window.scrollY + 90, cur = -1;
      heads.forEach(function (h, i) { if (h && h.offsetTop <= y) cur = i; });
      links.forEach(function (a, i) { a.classList.toggle('gorunur', i === cur); });
    }
    if (links.length) { window.addEventListener('scroll', spy, { passive: true }); spy(); }
    var akt = document.querySelector('.yan-bolumler li.aktif');
    if (akt) akt.scrollIntoView({ block: 'start' });
    /* şekilleri ekran yazısına göre büyüt (SVG'ler basılı boyutta) */
    document.querySelectorAll('figure.sekil img').forEach(function (im) {
      function fit() { if (im.naturalWidth) im.style.width = Math.round(im.naturalWidth * Number(im.dataset.olcek || 1.3)) + 'px'; }
      if (im.complete) fit(); else im.addEventListener('load', fit);
    });
    /* bütün çözümleri aç/kapat */
    var btn = document.getElementById('cozum-ac');
    var acik = false;
    var ds = document.querySelectorAll('details.ornek-cozum, details.cevap, details.tam-cozum');
    if (!ds.length && btn) btn.style.display = 'none';
    if (btn) btn.addEventListener('click', function () {
      acik = !acik;
      ds.forEach(function (d) { d.open = acik; });
      btn.textContent = acik ? 'Çözümleri kapat' : 'Çözümleri aç';
    });
    /* bağlantı bir açılır kutunun içini gösteriyorsa kutuyu aç */
    function openTarget() {
      var id = decodeURIComponent(location.hash.slice(1));
      if (!id) return;
      var el = document.getElementById(id);
      if (!el) return;
      var d = el.closest('details');
      while (d) { d.open = true; d = d.parentElement && d.parentElement.closest('details'); }
      el.classList.add('vurgu');
      setTimeout(function () { el.scrollIntoView({ block: 'start' }); }, 50);
    }
    window.addEventListener('hashchange', openTarget);
    openTarget();
  });
})();
