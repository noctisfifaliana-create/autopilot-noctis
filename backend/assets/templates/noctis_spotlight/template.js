/* Noctis Spotlight — high-contrast dark frosted pill captions (1080x1920 @ 30fps). */
(function () {
  'use strict';

  var state = {};
  var root = document.getElementById('stage');
  var mctx = document.createElement('canvas').getContext('2d');

  function esc(v) {
    return String(v || '').replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;' }[c];
    });
  }

  function measureW(text, sz, weight) {
    mctx.font = (weight || 700) + ' ' + sz + 'px "Inter", "Noto Sans CJK SC", "Helvetica Neue", sans-serif';
    return Math.max(1, mctx.measureText(text).width);
  }

  function activeCueAt(fill, t) {
    var cues = Array.isArray(fill && fill.cues) ? fill.cues : [];
    for (var i = 0; i < cues.length; i++) {
      var c = cues[i];
      if (!c) continue;
      var s = Number(c.start);
      var e = Number(c.end);
      if (isFinite(s) && isFinite(e) && t >= s && t <= e) return c;
    }
    return null;
  }

  window.setData = function (fill) {
    state = fill || {};
  };

  window.renderFrame = function (tSeconds) {
    var t = Number(tSeconds) || 0;
    var vars = state.vars || {};
    var accent = (typeof vars.accent_color === 'string' && /^#[0-9a-fA-F]{6}$/.test(vars.accent_color))
      ? vars.accent_color
      : '#A855F7';
    var fScale = ({ S: 0.86, M: 1.0, L: 1.15 })[String(vars.font_scale || 'M').toUpperCase()] || 1.0;

    var titleText = (state.title_lines || []).join(' ').trim();
    var kicker = typeof state.kicker === 'string' ? state.kicker.trim() : '';
    var cue = activeCueAt(state, t);

    var svg = '<defs>'
      + '<filter id="noctisSh" x="-15%" y="-20%" width="130%" height="150%">'
      + '<feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#000000" flood-opacity="0.38"/>'
      + '</filter></defs>';

    var hookAlpha = t < 2.4 ? 1 : (t < 2.9 ? Math.max(0, 1 - (t - 2.4) / 0.5) : 0);
    var hookStep = hookAlpha > 0 ? hookAlpha.toFixed(2) : '0';
    var headDigest = '';
    if (hookAlpha > 0.01 && (titleText || kicker)) {
      var label = kicker ? (kicker + ' · ' + titleText) : titleText;
      var hsz = 34;
      var hw = measureW(label, hsz, 700);
      if (hw > 760) {
        hsz = Math.max(24, Math.floor((hsz * 760) / hw));
        hw = measureW(label, hsz, 700);
      }
      var pw = Math.min(860, Math.round(hw + 56));
      var ph = Math.round(hsz * 1.85);
      var px = Math.round(540 - pw / 2);
      var py = 176;
      svg += '<g opacity="' + hookStep + '" filter="url(#noctisSh)">'
        + '<rect x="' + px + '" y="' + py + '" width="' + pw + '" height="' + ph + '" rx="' + Math.round(ph / 2) + '" fill="#0F1016" fill-opacity="0.88" stroke="' + accent + '" stroke-width="2.5"/>'
        + '<text x="540" y="' + (py + Math.round(ph / 2 + hsz * 0.34)) + '" text-anchor="middle" font-size="' + hsz + '" font-weight="700" fill="#F8FAFC">' + esc(label) + '</text>'
        + '</g>';
      headDigest = label + '@' + hookStep;
    }

    var capDigest = '';
    var raw = cue && typeof cue.text === 'string' ? cue.text.trim() : '';
    if (raw) {
      var csz = Math.round(42 * fScale);
      var cw = measureW(raw, csz, 700);
      if (cw > 820) {
        csz = Math.max(26, Math.floor((csz * 820) / cw));
        cw = measureW(raw, csz, 700);
      }
      var boxW = Math.min(920, Math.round(cw + 54));
      var boxH = Math.round(csz * 1.76);
      var bx = Math.round(540 - boxW / 2);
      var by = 1410;
      svg += '<g filter="url(#noctisSh)">'
        + '<rect x="' + bx + '" y="' + by + '" width="' + boxW + '" height="' + boxH + '" rx="16" fill="#0F1016" fill-opacity="0.90" stroke="' + accent + '" stroke-width="2"/>'
        + '<text x="540" y="' + (by + Math.round(boxH / 2 + csz * 0.34)) + '" text-anchor="middle" font-size="' + csz + '" font-weight="700" fill="#FFFFFF">' + esc(raw) + '</text>'
        + '</g>';
      capDigest = raw;
    }

    root.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">' + svg + '</svg>';
    return headDigest + '||' + capDigest;
  };

  window.occupiedRects = function () {
    return [
      { slot: 'hook', x: 110, y: 170, w: 860, h: 72 },
      { slot: 'caption', x: 80, y: 1400, w: 920, h: 90 },
    ];
  };
})();
