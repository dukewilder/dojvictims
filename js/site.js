// DOJ Victims. The rolling list of names and a preview form that checks its answers and sends nothing.
(function () {
  'use strict';

  /* ---------- The list ---------- */
  var roll = document.querySelector('[data-roll]');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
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
      row = h / 6;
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

  /* ---------- The tally under the list ---------- */
  (function () {
    var items = document.querySelectorAll('.names li');
    var years = 0;
    Array.prototype.forEach.call(items, function (li) { years += parseFloat(li.dataset.years) || 0; });
    var nEl = document.querySelector('[data-tally="names"]');
    var yEl = document.querySelector('[data-tally="years"]');
    if (nEl) nEl.textContent = items.length;
    if (yEl) yEl.textContent = Math.round(years);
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

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var problems = [];
    questions().forEach(function (el) {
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
      return;
    }

    summary.hidden = true;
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
    document.getElementById('f-name').focus();
  });
})();
