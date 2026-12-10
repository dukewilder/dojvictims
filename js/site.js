// DOJ Victims. The rolling list of names, and a preview form that checks its answers and sends nothing.
(function () {
  'use strict';

  /* ---------- The list ---------- */
  var roll = document.querySelector('[data-roll]');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (roll && !reduce) startRoll(roll);

  function startRoll(box) {
    var list = box.querySelector('.names');
    var originals = Array.prototype.slice.call(list.children);
    var count = originals.length;
    if (count < 2) return;

    var rows = count >= 5 ? 5 : 3;          // odd, so one name sits in the middle
    var mid = (rows - 1) / 2;

    // Pad the front and back with copies so the window is always full and the loop is seamless.
    // Copies are hidden from screen readers, which read the real names once.
    function copy(i) {
      var li = originals[((i % count) + count) % count].cloneNode(true);
      li.setAttribute('aria-hidden', 'true');
      return li;
    }
    for (var b = 1; b <= mid; b++) list.insertBefore(copy(count - b), list.firstChild);
    for (var a = 0; a < count + mid; a++) list.appendChild(copy(a));

    box.classList.add('live');
    box.style.setProperty('--rows', rows);

    var items = list.children;
    var step = 0;                           // which original name is in the middle
    var timer = null;
    var paused = false;
    var toggle = document.querySelector('.roll-toggle');

    function rowHeight() { return items[0].getBoundingClientRect().height; }

    function place(animate) {
      list.classList.toggle('jump', !animate);
      list.style.transform = 'translateY(' + (-step * rowHeight()) + 'px)';
      for (var i = 0; i < items.length; i++) items[i].classList.toggle('on', i === step + mid);
      if (!animate) { void list.offsetHeight; list.classList.remove('jump'); }
    }

    function advance() {
      step += 1;
      place(true);
      if (step === count) {
        // We are now showing copies identical to the start. Snap back without motion.
        setTimeout(function () { step = 0; place(false); }, 950);
      }
    }

    function run() { if (!timer && !paused && !document.hidden) timer = setInterval(advance, 3000); }
    function halt() { clearInterval(timer); timer = null; }

    place(false);
    run();

    box.addEventListener('mouseenter', halt);
    box.addEventListener('mouseleave', run);
    document.addEventListener('visibilitychange', function () { document.hidden ? halt() : run(); });
    window.addEventListener('resize', function () { place(false); });

    if (toggle) {
      toggle.hidden = false;
      toggle.addEventListener('click', function () {
        paused = !paused;
        toggle.textContent = paused ? 'Play' : 'Pause';
        toggle.setAttribute('aria-pressed', paused ? 'true' : 'false');
        paused ? halt() : run();
      });
    }
  }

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
  form.addEventListener('change', function (e) {
    if (e.target.name === 'submitter') syncReveal();
  });
  syncReveal();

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
