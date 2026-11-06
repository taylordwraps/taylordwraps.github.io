// Try a wrap colour: paints the van drawing in a colour and a finish. Vanilla JS, no network, no storage.
// The look lives only in the address (#c=ec4899&f=gloss), so a link carries it and nothing is kept anywhere.
(function () {
  'use strict';

  // Plain names for plain colours; none of them is a film maker's product name.
  var COLOURS = [
    ['ec4899', 'Shop magenta'], ['a855f7', 'Grape'], ['2dd4bf', 'Teal'], ['06b6d4', 'Cyan'],
    ['facc15', 'Sunshine yellow'], ['f97316', 'Tangerine'], ['dc2626', 'Fire red'], ['166534', 'Forest green'],
    ['1e3a8a', 'Midnight blue'], ['6b7280', 'Gunmetal'], ['111827', 'Black'], ['f8fafc', 'Arctic white']
  ];
  var FINISHES = [
    ['gloss', 'Gloss', 'shiny, deep'], ['satin', 'Satin', 'a soft sheen'], ['matte', 'Matte', 'flat, no shine'],
    ['metallic', 'Metallic', 'bands of light'], ['shift', 'Colour-shift', 'slides to a new hue']
  ];

  var $ = function (id) { return document.getElementById(id); };
  var paint = $('van-paint'), sheen = $('van-sheen');
  if (!paint || !sheen) return;
  var paintStops = paint.querySelectorAll('stop'), sheenStops = sheen.querySelectorAll('stop');
  var state = { c: 'ec4899', f: 'gloss' };

  function hexToHsl(hex) {
    var r = parseInt(hex.slice(0, 2), 16) / 255, g = parseInt(hex.slice(2, 4), 16) / 255, b = parseInt(hex.slice(4, 6), 16) / 255;
    var max = Math.max(r, g, b), min = Math.min(r, g, b), l = (max + min) / 2, h = 0, s = 0, d = max - min;
    if (d) {
      s = d / (1 - Math.abs(2 * l - 1));
      h = max === r ? ((g - b) / d) % 6 : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
      h = (h * 60 + 360) % 360;
    }
    return [h, s * 100, l * 100];
  }
  function hsl(h, s, l) {
    l = Math.max(3, Math.min(97, l));
    return 'hsl(' + Math.round((h + 360) % 360) + ' ' + Math.round(s) + '% ' + Math.round(l) + '%)';
  }

  // Each finish is four paint stops (top to bottom) and seven sheen opacities (a diagonal streak over the body).
  function look(hex, finish) {
    var c = hexToHsl(hex), h = c[0], s = c[1], l = c[2];
    var p, sh, diag = false;
    if (finish === 'satin') {
      p = [hsl(h, s, l + 9), hsl(h, s, l + 3), hsl(h, s, l - 3), hsl(h, s, l - 10)];
      sh = [0, 0, .12, .18, .12, 0, 0];
    } else if (finish === 'matte') {
      p = [hsl(h, s * .92, l + 2), hsl(h, s * .92, l), hsl(h, s * .92, l - 2), hsl(h, s * .92, l - 6)];
      sh = [0, 0, 0, 0, 0, 0, 0];
    } else if (finish === 'metallic') {
      p = [hsl(h, s, l + 24), hsl(h, s, l - 10), hsl(h, s, l + 14), hsl(h, s, l - 20)];
      sh = [0, .18, .45, 0, .2, .35, 0];
    } else if (finish === 'shift') {
      p = [hsl(h, s, l + 6), hsl(h + 45, s, l), hsl(h + 95, s, l - 4), hsl(h + 140, s, l - 10)];
      sh = [0, 0, .45, 0, 0, .2, 0];
      diag = true;
    } else {
      p = [hsl(h, s, l + 18), hsl(h, s, l + 4), hsl(h, s, l - 6), hsl(h, s, l - 18)];
      sh = [0, 0, .55, 0, 0, .22, 0];
    }
    return { p: p, sh: sh, diag: diag };
  }

  function nameOf(hex) {
    for (var i = 0; i < COLOURS.length; i++) if (COLOURS[i][0] === hex) return COLOURS[i][1];
    return 'Your own colour (#' + hex + ')';
  }
  function finishName(f) {
    for (var i = 0; i < FINISHES.length; i++) if (FINISHES[i][0] === f) return FINISHES[i][1];
    return 'Gloss';
  }

  function apply(writeAddress) {
    var L = look(state.c, state.f);
    for (var i = 0; i < paintStops.length; i++) paintStops[i].setAttribute('stop-color', L.p[i]);
    for (var j = 0; j < sheenStops.length; j++) sheenStops[j].setAttribute('stop-opacity', L.sh[j]);
    paint.setAttribute('x2', L.diag ? '1' : '0');
    $('chip').style.background = '#' + state.c;
    $('readout').textContent = finishName(state.f) + ' · ' + nameOf(state.c);
    $('own').value = '#' + state.c;
    var r = document.querySelector('input[name="colour"][value="' + state.c + '"]');
    var rs = document.querySelectorAll('input[name="colour"]');
    for (var k = 0; k < rs.length; k++) rs[k].checked = rs[k] === r;
    var fr = document.querySelector('input[name="finish"][value="' + state.f + '"]');
    if (fr) fr.checked = true;
    if (writeAddress && window.history && history.replaceState) {
      try { history.replaceState(null, '', '#c=' + state.c + '&f=' + state.f); } catch (e) { /* a sandboxed preview: the look still shows */ }
    }
  }

  function build() {
    var sw = $('swatches');
    sw.textContent = '';
    COLOURS.forEach(function (c, i) {
      var id = 'c-' + c[0], input = document.createElement('input'), label = document.createElement('label'), dot = document.createElement('span');
      input.type = 'radio'; input.name = 'colour'; input.value = c[0]; input.id = id; input.className = 'sr';
      label.htmlFor = id; dot.className = 'dot'; dot.style.background = '#' + c[0];
      label.appendChild(dot); label.appendChild(document.createTextNode(c[1]));
      input.addEventListener('change', function () { state.c = c[0]; apply(true); });
      sw.appendChild(input); sw.appendChild(label);
    });
    var fi = $('finishes');
    FINISHES.forEach(function (f) {
      var id = 'f-' + f[0], input = document.createElement('input'), label = document.createElement('label'), wrap = document.createElement('span'), small = document.createElement('small');
      input.type = 'radio'; input.name = 'finish'; input.value = f[0]; input.id = id; input.className = 'sr';
      label.htmlFor = id; wrap.textContent = f[1]; small.textContent = f[2]; wrap.appendChild(small); label.appendChild(wrap);
      input.addEventListener('change', function () { state.f = f[0]; apply(true); });
      fi.appendChild(input); fi.appendChild(label);
    });
    $('own').addEventListener('input', function (e) {
      var v = String(e.target.value || '').replace('#', '').toLowerCase();
      if (/^[0-9a-f]{6}$/.test(v)) { state.c = v; apply(true); }
    });
    $('surprise').addEventListener('click', function () {
      var c, f;
      do { c = COLOURS[Math.floor(Math.random() * COLOURS.length)][0]; f = FINISHES[Math.floor(Math.random() * FINISHES.length)][0]; }
      while (c === state.c && f === state.f);
      state.c = c; state.f = f; apply(true);
    });
    $('copy').addEventListener('click', function () {
      var url = location.href.split('#')[0] + '#c=' + state.c + '&f=' + state.f, st = $('status');
      function done() { st.textContent = 'Link copied: ' + finishName(state.f) + ' · ' + nameOf(state.c) + '.'; }
      function fallback() {
        var t = document.createElement('textarea');
        t.value = url; t.setAttribute('readonly', ''); t.style.position = 'fixed'; t.style.opacity = '0';
        document.body.appendChild(t); t.select();
        var ok = false;
        try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
        document.body.removeChild(t);
        st.textContent = ok ? 'Link copied.' : 'Copy this link: ' + url;
      }
      if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(url).then(done, fallback);
      else fallback();
    });
  }

  function readAddress() {
    var m = /c=([0-9a-fA-F]{6})/.exec(location.hash), n = /f=([a-z]+)/.exec(location.hash);
    if (m) state.c = m[1].toLowerCase();
    if (n && FINISHES.some(function (f) { return f[0] === n[1]; })) state.f = n[1];
  }

  build();
  readAddress();
  apply(false);
  window.addEventListener('hashchange', function () { readAddress(); apply(false); });
})();
