// DOJ Victims. Preview build: the form checks its fields and sends nothing.
(function () {
  var form = document.getElementById('case-form');
  if (!form) return;
  var notice = document.getElementById('form-notice');

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var first = null;
    Array.prototype.forEach.call(form.elements, function (el) {
      if (!el.willValidate) return;
      var ok = el.checkValidity();
      el.classList.toggle('bad', !ok);
      el.setAttribute('aria-invalid', ok ? 'false' : 'true');
      if (!ok && !first) first = el;
    });
    if (first) {
      notice.className = 'notice err';
      notice.textContent = 'Fill in the marked fields, then send it again.';
      first.focus();
      return;
    }
    notice.className = 'notice';
    notice.textContent = 'This preview is not taking cases yet. Nothing was sent.';
  });

  form.addEventListener('input', function (e) {
    if (e.target.classList.contains('bad') && e.target.checkValidity()) {
      e.target.classList.remove('bad');
      e.target.setAttribute('aria-invalid', 'false');
    }
  });
})();
