/* Governed AI Academy: progressive enhancement. Every page works without this file. */
(() => {
  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  /* theme toggle */
  $$('[data-theme-toggle]').forEach(b => b.addEventListener('click', () => {
    const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
    root.dataset.theme = dark ? 'light' : 'dark';
    try { localStorage.setItem('gaa-theme', root.dataset.theme); } catch (e) {}
  }));

  /* toast */
  const toast = $('.toast');
  let tId;
  const say = msg => {
    if (!toast) return;
    toast.textContent = msg; toast.classList.add('show');
    clearTimeout(tId); tId = setTimeout(() => toast.classList.remove('show'), 2200);
  };

  /* copy buttons */
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-copy]');
    if (!b) return;
    e.preventDefault();
    const text = b.dataset.copy;
    const done = () => say(b.dataset.copied || 'Link copied');
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, () => prompt('Copy this link', text));
    else prompt('Copy this link', text);
  });
  $$('[data-print]').forEach(b => b.addEventListener('click', () => print()));

  /* table filter */
  $$('[data-filter]').forEach(inp => {
    const rows = $$(inp.dataset.filter);
    const empty = $(inp.dataset.empty || '#no-match');
    inp.addEventListener('input', () => {
      const q = inp.value.trim().toLowerCase();
      let shown = 0;
      rows.forEach(r => { const hit = !q || r.textContent.toLowerCase().includes(q); r.hidden = !hit; shown += hit; });
      if (empty) empty.hidden = shown > 0;
    });
  });

  /* tabs */
  $$('[role="tablist"]').forEach(tl => {
    const tabs = $$('[role="tab"]', tl);
    tabs.forEach(t => t.addEventListener('click', () => tabs.forEach(x => {
      const on = x === t;
      x.setAttribute('aria-selected', on);
      const panel = document.getElementById(x.getAttribute('aria-controls'));
      if (panel) panel.hidden = !on;
    })));
  });

  /* lesson: highlight the current section in "On this page" */
  const tocLinks = $$('[data-toc] a');
  if (tocLinks.length && 'IntersectionObserver' in window) {
    const byId = Object.fromEntries(tocLinks.map(a => [a.hash.slice(1), a]));
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (en.isIntersecting) {
        tocLinks.forEach(a => a.classList.remove('active'));
        byId[en.target.id]?.classList.add('active');
      }
    }), { rootMargin: '0px 0px -70% 0px' });
    $$('.prose h2[id]').forEach(h => io.observe(h));
  }

  /* final assessment: intro gate */
  $$('[data-begin]').forEach(b => b.addEventListener('click', () => {
    $('[data-intro]')?.classList.add('done');
    const f = $('form[data-gated]');
    if (f) { f.classList.add('started'); f.querySelector('.qcard.active input')?.focus({ preventScroll: true }); scrollTo({ top: 0 }); }
  }));

  /* quiz: one question at a time */
  $$('form[data-quiz]').forEach(form => {
    const cards = $$('.qcard', form);
    if (!cards.length) return;
    const bar = $('.quiz-progress', form);
    bar.innerHTML = cards.map((_, k) => `<i title="Question ${k + 1}"></i>`).join('');
    const segs = [...bar.children];
    const prev = $('[data-prev]', form), next = $('[data-next]', form), submit = $('[data-submit]', form), count = $('[data-count]', form);
    const answered = c => !!c.querySelector('input:checked');
    let i = 0, dirty = false;
    const show = n => {
      i = Math.max(0, Math.min(cards.length - 1, n));
      cards.forEach((c, k) => c.classList.toggle('active', k === i));
      segs.forEach((s, k) => { s.className = k === i ? 'current' : answered(cards[k]) ? 'answered' : ''; });
      prev.disabled = i === 0;
      const last = i === cards.length - 1;
      next.hidden = last; submit.hidden = !last;
      const a = cards.filter(answered).length;
      count.textContent = `${a} of ${cards.length} answered`;
      // keyboard and screen-reader users: if focus was left inside a question that is now hidden
      // (or on the Next button that just disappeared), move it into the question now shown
      const f = document.activeElement;
      if (f && f !== document.body && form.contains(f) && f.offsetParent === null) {
        (cards[i].querySelector('input:checked') || cards[i].querySelector('input'))?.focus({ preventScroll: true });
      }
    };
    form.addEventListener('change', () => { dirty = true; show(i); });
    prev.addEventListener('click', () => show(i - 1));
    next.addEventListener('click', () => show(i + 1));
    segs.forEach((s, k) => s.addEventListener('click', () => show(k)));
    document.addEventListener('keydown', e => {
      if (form.offsetParent === null || e.metaKey || e.ctrlKey || e.altKey) return;
      const k = e.key.toLowerCase();
      if (e.key === 'Enter' && e.target.tagName !== 'BUTTON') {
        e.preventDefault();
        if (i < cards.length - 1) show(i + 1);
        return;
      }
      if (e.target.matches('input[type=radio]') && e.key.startsWith('Arrow')) return;
      if (/^[a-f]$|^[1-6]$/.test(k)) {
        const idx = /\d/.test(k) ? +k - 1 : k.charCodeAt(0) - 97;
        const inp = $$('input', cards[i])[idx];
        if (inp) { inp.checked = inp.type === 'checkbox' ? !inp.checked : true; inp.dispatchEvent(new Event('change', { bubbles: true })); }
      } else if (e.key === 'ArrowRight') show(i + 1);
      else if (e.key === 'ArrowLeft') show(i - 1);
    });
    form.addEventListener('submit', e => {
      const un = cards.length - cards.filter(answered).length;
      if (un && !confirm(`${un} question${un > 1 ? 's are' : ' is'} unanswered and will be marked wrong. Submit anyway?`)) {
        e.preventDefault(); show(cards.findIndex(c => !answered(c))); return;
      }
      dirty = false;
      submit.disabled = true; submit.textContent = 'Grading…';
    });
    addEventListener('beforeunload', e => { if (dirty) { e.preventDefault(); e.returnValue = ''; } });
    /* timed simulation: count down to the server's deadline, warn at 5 and 1 minutes, then submit */
    const timer = $('[data-timer]', form);
    if (form.dataset.deadline && timer) {
      const end = Date.parse(form.dataset.deadline);
      const tick = () => {
        const left = Math.max(0, Math.round((end - Date.now()) / 1000));
        timer.textContent = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')} left`;
        if (left === 300 || left === 60) { timer.setAttribute('aria-live', 'assertive'); setTimeout(() => timer.setAttribute('aria-live', 'off'), 2000); }
        if (left > 0) return;
        clearInterval(iv); dirty = false; submit.disabled = true; submit.textContent = 'Time is up. Grading…';
        HTMLFormElement.prototype.submit.call(form);
      };
      const iv = setInterval(tick, 1000); tick();
    }
    show(0);
  });

  /* animate progress bars and rings in */
  requestAnimationFrame(() => {
    $$('[data-v]').forEach(el => el.style.setProperty('--v', el.dataset.v));
    $$('.ring .val[data-off]').forEach(c => c.style.strokeDashoffset = c.dataset.off);
  });
})();
