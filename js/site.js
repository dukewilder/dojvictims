// DOJ Victims. The rolling list of names and a preview form that checks its answers and sends nothing.
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- John Hancock's signature ----------
     img/hancock.png holds the traced signature. Its green channel is the ink, and its red channel is the moment
     the pen reaches each pixel (0 to 250 across the signing). Each frame shows the ink the pen has reached. */
  var sig = document.querySelector('.sig');
  if (sig && sig.getContext) {
    var sigImg = new Image();
    sigImg.onload = function () {
      var w = sigImg.naturalWidth, h = sigImg.naturalHeight;
      var off = document.createElement('canvas');
      off.width = w; off.height = h;
      var octx = off.getContext('2d');
      octx.drawImage(sigImg, 0, 0);
      var src = octx.getImageData(0, 0, w, h).data;
      var ctx = sig.getContext('2d');
      var out = ctx.createImageData(w, h);
      var px = out.data;
      var at = [], when = [], ink = [];
      for (var i = 0, n = w * h; i < n; i++) {
        var a = src[i * 4 + 1];
        if (!a) continue;
        at.push(i * 4 + 3); when.push(src[i * 4]); ink.push(a);
        px[i * 4] = 201; px[i * 4 + 1] = 169; px[i * 4 + 2] = 97;
      }
      var ms = +sig.dataset.ms || 4800;
      function paint(level) {
        for (var k = 0; k < at.length; k++) {
          var v = level - when[k];
          px[at[k]] = v >= 1.5 ? ink[k] : v <= 0 ? 0 : ink[k] * v / 1.5;
        }
        ctx.putImageData(out, 0, 0);
      }
      if (reduce) { paint(260); return; }
      var start = null;
      function frame(t) {
        if (start === null) start = t;
        var level = (t - start) / ms * 250;
        paint(level);
        if (level < 252) requestAnimationFrame(frame);
      }
      setTimeout(function () { requestAnimationFrame(frame); }, 250);
    };
    sigImg.src = sig.dataset.src;
  }

  /* ---------- The list ---------- */
  var roll = document.querySelector('[data-roll]');
  if (roll && !reduce) startRoll(roll);

  // The names sit on a 3D drum that turns slowly and never stops. Each name is tilted to its angle on the drum,
  // so names curve away, shrink and dim toward the top and bottom.
  // Screen readers get the plain list, which stays in the page but out of sight.
  function startRoll(box) {
    var names = Array.prototype.map.call(box.querySelectorAll('.names li'), function (li) { return li.textContent; });
    var n = names.length;
    if (n < 4) return;

    box.classList.add('live');
    var wheel = document.createElement('div');
    wheel.className = 'wheel';
    wheel.setAttribute('aria-hidden', 'true');
    box.appendChild(wheel);

    var SLOTS = 13;                         // more than can ever be in view at once
    var spans = [];
    for (var i = 0; i < SLOTS; i++) { var sp = document.createElement('span'); wheel.appendChild(sp); spans.push(sp); }

    var SPEED = 1 / 3.2;                    // names per second
    var row, radius, step;
    function measure() {
      var h = box.clientHeight;
      var rows = parseFloat(getComputedStyle(box).getPropertyValue('--rows')) || 6;
      row = h / rows;
      radius = (h / 2) / Math.sin(80 * Math.PI / 180);
      step = row / radius;                  // radians between names, so the front of the drum keeps normal spacing
      wheel.style.setProperty('--persp', (radius * 1.8).toFixed(0) + 'px');
    }
    measure();
    window.addEventListener('resize', measure);

    var offset = 0;
    var last = null;
    function frame(t) {
      if (last !== null) offset += Math.min(t - last, 100) / 1000 * SPEED;
      last = t;
      var base = Math.floor(offset);
      for (var j = 0; j < SLOTS; j++) {
        var k = base + j - 6;               // which name this slot shows
        var ang = (k - offset) * step;
        var sp = spans[j];
        if (Math.abs(ang) > 1.5) { sp.style.opacity = 0; continue; }
        var c = Math.cos(ang);
        sp.textContent = names[((k % n) + n) % n];
        sp.style.transform = 'translateZ(' + (-radius).toFixed(1) + 'px) rotateX(' + (-ang).toFixed(4) + 'rad) translateZ(' + radius.toFixed(1) + 'px) scale(' + Math.sqrt(c).toFixed(4) + ')';
        sp.style.opacity = Math.pow(c, 1.4).toFixed(3);
      }
      requestAnimationFrame(frame);
    }
    document.addEventListener('visibilitychange', function () { last = null; });
    requestAnimationFrame(frame);
  }

  /* ---------- The tally under the list ----------
     Names are counted from the list. Time served adds up, to the second, the time since each person
     on the list went into custody (data-since on their name). */
  (function () {
    var items = document.querySelectorAll('.names li');
    var nEl = document.querySelector('[data-tally="names"]');
    var cEl = document.querySelector('[data-tally="served"]');
    if (nEl) nEl.textContent = items.length;
    var since = [];
    Array.prototype.forEach.call(items, function (li) {
      if (li.dataset.since) since.push(new Date(li.dataset.since + 'T12:00:00').getTime());
    });
    if (!cEl || !since.length) return;
    function pad(v) { return (v < 10 ? '0' : '') + v; }
    function tick() {
      var now = Date.now(), total = 0;
      since.forEach(function (t) { if (now > t) total += now - t; });
      var sec = Math.floor(total / 1000);
      var days = Math.floor(sec / 86400), years = Math.floor(days / 365);
      days -= years * 365;
      var rest = sec % 86400;
      var h = Math.floor(rest / 3600), m = Math.floor(rest % 3600 / 60), s = rest % 60;
      cEl.innerHTML = years + '<span class="u">' + (years === 1 ? 'year' : 'years') + '</span>' +
        days + '<span class="u">' + (days === 1 ? 'day' : 'days') + '</span>' +
        '<span class="s">' + pad(h) + ':' + pad(m) + ':' + pad(s) + '</span>';
      cEl.setAttribute('aria-label', years + ' years ' + days + ' days');
    }
    // The total grows by one second per person serving, every second, so with 12 people serving it
    // climbs 12 seconds a second. Redraw on every frame so each of those seconds shows.
    var shown = -1;
    (function loop() {
      var sec = Math.floor(since.reduce(function (a, t) { return a + Math.max(0, Date.now() - t); }, 0) / 1000);
      if (sec !== shown) { shown = sec; tick(); }
      requestAnimationFrame(loop);
    })();
  })();

  /* ---------- The form ---------- */
  var form = document.getElementById('case-form');
  if (!form) return;
  var summary = document.getElementById('error-summary');
  var summaryList = document.getElementById('error-list');
  var sent = document.getElementById('sent');
  var reveal = document.getElementById('your-name');
  var yourName = document.getElementById('f-your-name');
  var EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  // Family member or friend: ask for their own name too.
  function syncReveal() {
    var other = form.querySelector('input[name="submitter"][value="other"]');
    var show = other.checked;
    reveal.hidden = !show;
    other.setAttribute('aria-expanded', show ? 'true' : 'false');
    yourName.required = show;
    if (!show) clearField(reveal);
  }
  // In prison: offer the inmate number box.
  var inmate = document.getElementById('inmate');
  function syncInmate() {
    var yes = form.querySelector('input[name="currently_incarcerated"][value="Yes"]');
    inmate.hidden = !yes.checked;
    yes.setAttribute('aria-expanded', yes.checked ? 'true' : 'false');
  }
  form.addEventListener('change', function (e) {
    if (e.target.name === 'submitter') syncReveal();
    if (e.target.name === 'currently_incarcerated') syncInmate();
  });
  syncReveal();
  syncInmate();

  // Each checked question: the wrapper that shows the error, the control to focus, and the message.
  function questions() {
    var out = [];
    var seen = {};
    Array.prototype.forEach.call(form.querySelectorAll('[required]'), function (el) {
      if (el.type === 'radio') {
        if (seen[el.name]) return;
        seen[el.name] = true;
      }
      out.push(el);
    });
    return out;
  }

  function problem(el) {
    if (el.type === 'radio') {
      return form.querySelector('input[name="' + el.name + '"]:checked') ? '' : el.dataset.msg;
    }
    if (el.type === 'checkbox') return el.checked ? '' : el.dataset.msg;
    var v = el.value.trim();
    if (!v) return el.dataset.msg;
    if (el.type === 'email' && !EMAIL.test(v)) return el.dataset.msgFormat;
    return '';
  }

  function wrapperOf(el) { return el.closest('.field'); }

  function errorEl(wrap) {
    for (var i = 0; i < wrap.children.length; i++) {
      if (wrap.children[i].classList.contains('error')) return wrap.children[i];
    }
    return null;
  }

  function setField(el, msg) {
    var wrap = wrapperOf(el);
    var err = errorEl(wrap);
    wrap.classList.add('has-error');
    err.hidden = false;
    err.innerHTML = '<span class="vh">Error: </span>' + msg;
    var targets = el.type === 'radio' ? form.querySelectorAll('input[name="' + el.name + '"]') : [el];
    Array.prototype.forEach.call(targets, function (t) {
      t.setAttribute('aria-invalid', 'true');
      var ids = (t.getAttribute('aria-describedby') || '').split(' ').filter(Boolean);
      if (ids.indexOf(err.id) < 0) ids.push(err.id);
      t.setAttribute('aria-describedby', ids.join(' '));
    });
  }

  function clearField(wrap) {
    var err = errorEl(wrap);
    wrap.classList.remove('has-error');
    if (err) { err.hidden = true; err.textContent = ''; }
    Array.prototype.forEach.call(wrap.querySelectorAll('[aria-invalid]'), function (t) {
      t.removeAttribute('aria-invalid');
    });
  }

  // Three steps, one on screen at a time. Without JS, all three show and the form still works.
  var steps = Array.prototype.slice.call(form.querySelectorAll('fieldset.group'));
  var bar = form.querySelector('.steps');
  var bars = bar.querySelectorAll('li');
  var back = form.querySelector('.back'), next = form.querySelector('.next'), send = form.querySelector('.send');
  var current = 0;
  var count = form.querySelector('.step-count');
  var pips = count.querySelectorAll('i'), countNow = count.querySelector('.now'), countUp = count.querySelector('.up');
  form.classList.add('stepped');
  bar.hidden = false;
  count.hidden = false;
  function show(i, focus) {
    current = i;
    steps.forEach(function (st, k) { st.classList.toggle('current', k === i); });
    Array.prototype.forEach.call(bars, function (li, k) {
      li.classList.toggle('done', k < i);
      if (k === i) li.setAttribute('aria-current', 'step'); else li.removeAttribute('aria-current');
    });
    Array.prototype.forEach.call(pips, function (p, k) { p.classList.toggle('on', k <= i); });
    countNow.textContent = 'Step ' + (i + 1) + ' of ' + steps.length;
    countUp.textContent = i < steps.length - 1 ? 'Next: ' + bars[i + 1].textContent : 'Last step';
    back.hidden = i === 0;
    next.hidden = i === steps.length - 1;
    send.hidden = i !== steps.length - 1;
    summary.hidden = true;
    if (focus) {
      document.getElementById('submit').scrollIntoView({ block: 'start', behavior: reduce ? 'auto' : 'smooth' });
      var leg = steps[i].querySelector('legend');
      leg.setAttribute('tabindex', '-1');
      leg.focus({ preventScroll: true });
    }
  }
  show(0, false);
  next.addEventListener('click', function () { if (check(steps[current])) show(current + 1, true); });
  back.addEventListener('click', function () { show(current - 1, true); });

  function check(scope) {
    var problems = [];
    questions().forEach(function (el) {
      if (!scope.contains(el)) return;
      var msg = problem(el);
      clearField(wrapperOf(el));
      if (msg) { setField(el, msg); problems.push({ el: el, msg: msg }); }
    });

    if (problems.length) {
      summaryList.innerHTML = '';
      problems.forEach(function (p) {
        var li = document.createElement('li');
        var a = document.createElement('a');
        a.href = '#' + (p.el.id || p.el.name);
        a.textContent = p.msg;
        a.addEventListener('click', function (ev) {
          ev.preventDefault();
          wrapperOf(p.el).scrollIntoView({ block: 'center' });
          p.el.focus({ preventScroll: true });
        });
        li.appendChild(a);
        summaryList.appendChild(li);
      });
      summary.hidden = false;
      summary.focus();
      return false;
    }
    summary.hidden = true;
    return true;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (current < steps.length - 1) { next.click(); return; }   // Enter on an early step means Continue
    for (var i = 0; i < steps.length; i++) {
      if (!check(steps[i])) { if (i !== current) { show(i, false); check(steps[i]); } return; }
    }
    form.hidden = true;
    sent.hidden = false;
    sent.focus();
  });

  // Once a question is answered correctly, take its error away. Never add errors while someone is typing.
  function recheck(e) {
    var el = e.target;
    var wrap = wrapperOf(el);
    if (!wrap || !wrap.classList.contains('has-error')) return;
    var req = el.required ? el : form.querySelector('input[name="' + el.name + '"][required]');
    if (req && !problem(req)) clearField(wrap);
  }
  form.addEventListener('input', recheck);
  form.addEventListener('change', recheck);

  document.getElementById('sent-back').addEventListener('click', function () {
    sent.hidden = true;
    form.hidden = false;
    show(0, false);
    document.getElementById('f-name').focus();
  });
})();
