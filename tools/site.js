(function () {
  'use strict';
  var WA = '237693859935';
  var LOTS = window.LOTS || [];
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); };
  var fmt = function (n) { return n.toLocaleString('fr-FR').replace(/[\u202f\u00a0]/g, ' '); };
  var waLink = function (text) { return 'https://wa.me/' + WA + '?text=' + encodeURIComponent(text); };

  /* mobile nav */
  var burger = $('.burger'), nav = $('#nav');
  if (burger && nav) burger.addEventListener('click', function () {
    var o = nav.classList.toggle('open');
    burger.setAttribute('aria-expanded', o ? 'true' : 'false');
  });

  /* booking dialog */
  var dlg = $('#booking');
  if (dlg) {
    var form = $('#bk-form', dlg), done = $('#bk-done', dlg), err = $('#bk-err', dlg);
    var sel = $('#bk-lot', dlg), slot = 'Matin (9h–12h)';
    var d = new Date(), p = function (x) { return String(x).padStart(2, '0'); };
    $('#bk-date', dlg).min = d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate());
    $$('.slots .chip', dlg).forEach(function (b) {
      b.addEventListener('click', function () {
        slot = b.textContent;
        $$('.slots .chip', dlg).forEach(function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
      });
    });
    var open = function (ref) {
      form.hidden = false; done.hidden = true; err.hidden = true;
      if (ref !== undefined) sel.value = ref || '';
      if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
    };
    document.addEventListener('click', function (e) {
      var t = e.target.closest('[data-book]');
      if (!t) return;
      e.preventDefault();
      if (nav) nav.classList.remove('open');
      open(t.getAttribute('data-book'));
    });
    $$('[data-close]', dlg).forEach(function (b) { b.addEventListener('click', function () { dlg.close(); }); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = $('#bk-name', dlg).value.trim(), tel = $('#bk-phone', dlg).value.trim();
      if (!name || tel.replace(/\D/g, '').length < 9) {
        err.textContent = 'Indiquez votre nom et un numéro de téléphone valide (9 chiffres minimum).';
        err.hidden = false; return;
      }
      var lot = LOTS.filter(function (l) { return l.ref === sel.value; })[0];
      var date = $('#bk-date', dlg).value;
      var msg = 'Bonjour LandAccess, je souhaite réserver une visite de terrain.\n' +
        'Terrain : ' + (lot ? lot.name + ' [' + lot.ref + ']' : 'à définir avec un conseiller') + '\n' +
        'Nom : ' + name + '\nTéléphone : ' + tel + '\n' +
        'Date souhaitée : ' + (date ? date.split('-').reverse().join('/') : 'à convenir') + ' – ' + slot +
        ($('#bk-msg', dlg).value.trim() ? '\nMessage : ' + $('#bk-msg', dlg).value.trim() : '');
      $('#bk-summary', dlg).textContent = msg.split('\n').slice(1).join('\n');
      $('#bk-send', dlg).href = waLink(msg);
      form.hidden = true; done.hidden = false;
    });
  }

  /* catalogue */
  var cat = $('#catalogue');
  if (cat) {
    var INIT = { region: 'all', sect: 'all', quartier: 'all', budget: 'all', surface: 'all', use: 'all', hot: false, promo: false, tr: false, q: '', sort: 'reco' };
    var s = Object.assign({}, INIT);
    try { var u = new URLSearchParams(location.search); if (u.get('cat') === 'opportunite') s.hot = true; if (u.get('region')) s.region = u.get('region'); if (u.get('sect')) s.sect = u.get('sect'); } catch (e) {}
    var REG = { centre: 'Centre (Yaoundé et environs)', sud: 'Sud – Kribi' };
    var SECT = { yde: 'Yaoundé ville', peri: 'Périphérie de Yaoundé', kribi: 'Kribi' };
    var match = function (t, skip) {
      var q = s.q.trim().toLowerCase();
      return (skip === 'region' || s.region === 'all' || t.region === s.region) &&
        (skip === 'sect' || s.sect === 'all' || t.sect === s.sect) &&
        (skip === 'quartier' || s.quartier === 'all' || t.ref === s.quartier) &&
        (s.budget === 'all' || (s.budget === 'lo' ? t.price < 10000 : s.budget === 'mid' ? t.price >= 10000 && t.price <= 25000 : t.price > 25000)) &&
        (s.surface === 'all' || (s.surface === 's' ? t.min <= 500 : s.surface === 'm' ? t.min <= 1000 && t.max >= 500 : t.max > 1000)) &&
        (s.use === 'all' || t.use.indexOf(s.use) > -1) &&
        (!s.hot || t.hot) && (!s.promo || t.promo) && (!s.tr || t.tr) &&
        (!q || (t.name + ' ' + t.place + ' ' + t.ref + ' ' + t.quartier).toLowerCase().indexOf(q) > -1);
    };
    var chips = function (el, key, opts) {
      el.innerHTML = opts.map(function (o) {
        return '<button type="button" class="chip" data-k="' + key + '" data-v="' + esc(o[0]) + '" aria-pressed="' + (s[key] === o[0]) + '"' + (o[3] ? ' disabled' : '') + '>' + esc(o[1]) + (o[2] !== undefined ? ' <span class="n">' + esc(o[2]) + '</span>' : '') + '</button>';
      }).join('');
    };
    var card = function (t) {
      return '<article class="card lot">' +
        '<div class="lot-media"><img src="' + t.img + '" alt="' + esc('Terrain à ' + t.name) + '" loading="lazy" width="720" height="540">' +
        '<span class="tag tag-ref">' + t.ref + '</span>' + (t.promo ? '<span class="tag tag-hot">Promotion</span>' : t.hot ? '<span class="tag tag-hot">Opportunité du moment</span>' : '') +
        '<span class="tag tag-area">' + esc(SECT[t.sect]) + '</span></div>' +
        '<div class="card-body"><h3><a href="' + t.url + '">' + esc(t.name) + '</a></h3><div class="place">' + esc(t.place) + '</div>' +
        '<div class="price"><strong>' + fmt(t.price) + '</strong><span>FCFA/m²</span>' + (t.old ? '<s>' + fmt(t.old) + '</s>' : '') + '</div>' +
        '<div class="facts"><div class="fact"><small>Surface</small><b>' + esc(t.surf) + '</b></div><div class="fact"><small>Goudron</small><b>' + esc(t.road) + '</b></div></div>' +
        '<div class="pills">' + t.tags.map(function (g) { return '<span class="pill">' + esc(g) + '</span>'; }).join('') + '</div>' +
        '<div class="lot-actions"><button type="button" class="btn btn-primary" data-book="' + t.ref + '">' + ICAL + 'Réserver une visite</button>' +
        '<a class="btn btn-ghost btn-icon" href="' + t.wa + '" target="_blank" rel="noopener" aria-label="Écrire sur WhatsApp à propos de ' + esc(t.name) + '">' + IWA + '</a></div></div></article>';
    };
    var ICAL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>';
    var IWA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12a9 9 0 0 1-13.5 7.8L3 21l1.3-4.4A9 9 0 1 1 21 12z"/></svg>';
    var render = function () {
      var cnt = function (f) { return LOTS.filter(f).length; };
      chips($('#f-region'), 'region', [['all', 'Toutes', LOTS.length], ['centre', REG.centre, cnt(function (t) { return t.region === 'centre'; })], ['sud', REG.sud, cnt(function (t) { return t.region === 'sud'; })], ['littoral', 'Littoral – Douala', 'bientôt', true]]);
      var inR = LOTS.filter(function (t) { return s.region === 'all' || t.region === s.region; });
      var sects = s.region === 'sud' ? [['all', 'Tous', inR.length], ['kribi', 'Kribi', inR.length]] :
        [['all', 'Tous', inR.length], ['yde', 'Yaoundé ville', inR.filter(function (t) { return t.sect === 'yde'; }).length], ['peri', 'Périphérie', inR.filter(function (t) { return t.sect === 'peri'; }).length]];
      chips($('#f-sect'), 'sect', sects);
      var inS = inR.filter(function (t) { return s.sect === 'all' || t.sect === s.sect; });
      chips($('#f-quartier'), 'quartier', [['all', 'Tous les quartiers', inS.length]].concat(inS.map(function (t) { return [t.ref, t.quartier, t.ref]; })));
      chips($('#f-budget'), 'budget', [['all', 'Tous'], ['lo', 'Moins de 10 000 F'], ['mid', '10 000 – 25 000 F'], ['hi', 'Plus de 25 000 F']]);
      chips($('#f-surface'), 'surface', [['all', 'Toutes'], ['s', "Jusqu'à 500 m²"], ['m', '500 – 1 000 m²'], ['l', 'Plus de 1 000 m²']]);
      chips($('#f-use'), 'use', [['all', 'Tous'], ['hab', 'Habitation'], ['inv', 'Investissement'], ['agri', 'Agricole / réserve']]);
      $$('#f-toggles .chip').forEach(function (b) { b.setAttribute('aria-pressed', s[b.getAttribute('data-t')] ? 'true' : 'false'); });
      var LBL = {
        region: s.region === 'all' ? 'Toutes' : REG[s.region].replace(' (Yaoundé et environs)', ''),
        sect: s.sect === 'all' ? 'Tous' : SECT[s.sect],
        quartier: s.quartier === 'all' ? 'Tous' : LOTS.filter(function (t) { return t.ref === s.quartier; })[0].quartier,
        budget: { all: 'Tous', lo: '< 10 000 F/m²', mid: '10 000 – 25 000 F/m²', hi: '> 25 000 F/m²' }[s.budget],
        surface: { all: 'Toutes', s: "≤ 500 m²", m: '500 – 1 000 m²', l: '> 1 000 m²' }[s.surface],
        use: { all: 'Tous', hab: 'Habitation', inv: 'Investissement', agri: 'Agricole' }[s.use]
      };
      var nt = ['hot', 'promo', 'tr'].filter(function (k) { return s[k]; }).length;
      LBL.toggles = nt ? nt + ' active' + (nt > 1 ? 's' : '') : 'Aucune';
      Object.keys(LBL).forEach(function (k) {
        $('#v-' + k).textContent = LBL[k];
        $('#b-' + k).classList.toggle('on', k === 'toggles' ? nt > 0 : s[k] !== 'all');
      });
      var list = LOTS.filter(function (t) { return match(t); });
      if (s.sort === 'asc') list.sort(function (a, b) { return a.price - b.price; });
      if (s.sort === 'desc') list.sort(function (a, b) { return b.price - a.price; });
      $('#results').innerHTML = list.map(card).join('');
      $('#empty').hidden = list.length > 0;
      $('#count').textContent = list.length + (list.length > 1 ? ' terrains disponibles' : ' terrain disponible');
      var act = [];
      if (s.region !== 'all') act.push(REG[s.region]);
      if (s.sect !== 'all') act.push(SECT[s.sect]);
      if (s.quartier !== 'all') act.push(LOTS.filter(function (t) { return t.ref === s.quartier; })[0].quartier);
      if (s.budget !== 'all') act.push({ lo: 'moins de 10 000 FCFA/m²', mid: '10 000 à 25 000 FCFA/m²', hi: 'plus de 25 000 FCFA/m²' }[s.budget]);
      if (s.surface !== 'all') act.push({ s: "jusqu'à 500 m²", m: '500 à 1 000 m²', l: 'plus de 1 000 m²' }[s.surface]);
      if (s.use !== 'all') act.push({ hab: 'habitation', inv: 'investissement', agri: 'agricole / réserve' }[s.use]);
      if (s.hot) act.push('opportunités du moment');
      if (s.promo) act.push('en promotion');
      if (s.tr) act.push('paiement en tranches');
      if (s.q.trim()) act.push('« ' + s.q.trim() + ' »');
      $('#summary').textContent = act.length ? act.join(' · ') : 'Toutes les régions';
      $('#reset').hidden = !act.length && s.sort === 'reco';
    };
    cat.addEventListener('click', function (e) {
      var b = e.target.closest('.chip');
      if (!b || b.disabled) return;
      var k = b.getAttribute('data-k'), t = b.getAttribute('data-t');
      if (t) s[t] = !s[t];
      else if (k) {
        s[k] = b.getAttribute('data-v');
        if (k === 'region') { s.sect = 'all'; s.quartier = 'all'; }
        if (k === 'sect') s.quartier = 'all';
      } else return;
      render();
      if (!t) closeAll();
    });
    var closeAll = function (except) {
      $$('.dd', cat).forEach(function (d) {
        if (d === except) return;
        $('.ddp', d).hidden = true; $('.ddb', d).setAttribute('aria-expanded', 'false');
      });
      document.body.classList.toggle('dd-open', !!except);
    };
    $$('.dd', cat).forEach(function (d) {
      $('.ddb', d).addEventListener('click', function () {
        var p = $('.ddp', d), o = p.hidden;
        closeAll(d); p.hidden = !o; this.setAttribute('aria-expanded', o ? 'true' : 'false'); document.body.classList.toggle('dd-open', o);
        if (o) { var f = $('.chip[aria-pressed=true]', p) || $('.chip', p); if (f) f.focus(); }
      });
    });
    document.addEventListener('click', function (e) { if (!e.target.closest('.dd')) closeAll(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { var open = $('.ddp:not([hidden])', cat); closeAll(); if (open) open.parentNode.querySelector('.ddb').focus(); } });
    ['#f-q', '#f-q2'].forEach(function (id) { $(id).addEventListener('input', function (e) { s.q = e.target.value; $('#f-q').value = $('#f-q2').value = s.q; render(); }); });
    ['#f-sort', '#f-sort2'].forEach(function (id) { $(id).addEventListener('change', function (e) { s.sort = e.target.value; $('#f-sort').value = $('#f-sort2').value = s.sort; render(); }); });
    var reset = function () { s = Object.assign({}, INIT); $('#f-q').value = $('#f-q2').value = ''; $('#f-sort').value = $('#f-sort2').value = 'reco'; render(); };
    $('#reset').addEventListener('click', reset);
    $('#reset2').addEventListener('click', reset);
    render();
  }

  /* gallery */
  $$('.gallery').forEach(function (g) {
    var imgs = JSON.parse(g.getAttribute('data-imgs')), i = 0, main = $('.g-main img', g), c = $('.g-count', g);
    var show = function (n) {
      i = (n + imgs.length) % imgs.length;
      main.src = imgs[i];
      if (c) c.textContent = (i + 1) + ' / ' + imgs.length;
      $$('.thumbs button', g).forEach(function (b, k) { b.setAttribute('aria-current', k === i ? 'true' : 'false'); if (k === i) b.scrollIntoView({ block: 'nearest', inline: 'nearest' }); });
    };
    $$('.thumbs button', g).forEach(function (b, k) { b.addEventListener('click', function () { show(k); }); });
    var pv = $('.g-prev', g), nx = $('.g-next', g);
    if (pv) pv.addEventListener('click', function () { show(i - 1); });
    if (nx) nx.addEventListener('click', function () { show(i + 1); });
    g.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft') show(i - 1); if (e.key === 'ArrowRight') show(i + 1); });
    $('.g-main img', g).addEventListener('click', function () { lightbox(imgs, i); });
  });

  /* lightbox */
  var lb = $('#lb'), lbI = 0, lbList = [];
  function lightbox(list, k) {
    if (!lb) return;
    lbList = list; lbI = k; $('img', lb).src = list[k]; lb.classList.add('open'); $('.x', lb).focus();
  }
  if (lb) {
    var mv = function (d) { lbI = (lbI + d + lbList.length) % lbList.length; $('img', lb).src = lbList[lbI]; };
    $('.x', lb).addEventListener('click', function () { lb.classList.remove('open'); });
    $('.g-prev', lb).addEventListener('click', function () { mv(-1); });
    $('.g-next', lb).addEventListener('click', function () { mv(1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) lb.classList.remove('open'); });
    document.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') lb.classList.remove('open');
      if (e.key === 'ArrowLeft') mv(-1);
      if (e.key === 'ArrowRight') mv(1);
    });
  }
  $$('.photos').forEach(function (p) {
    var list = $$('button', p).map(function (b) { return b.getAttribute('data-full'); });
    $$('button', p).forEach(function (b, k) { b.addEventListener('click', function () { lightbox(list, k); }); });
  });

  /* lite youtube */
  $$('.video button').forEach(function (b) {
    b.addEventListener('click', function () {
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + b.getAttribute('data-yt') + '?autoplay=1&rel=0';
      f.allow = 'autoplay; encrypted-media; picture-in-picture'; f.allowFullscreen = true; f.title = b.getAttribute('aria-label');
      b.replaceWith(f);
    });
  });

  /* cookie */
  var ck = $('.cookie');
  try { if (ck && !localStorage.getItem('la-cookie')) ck.classList.add('show'); } catch (e) {}
  if (ck) $('button', ck).addEventListener('click', function () { ck.classList.remove('show'); try { localStorage.setItem('la-cookie', '1'); } catch (e) {} });
})();
