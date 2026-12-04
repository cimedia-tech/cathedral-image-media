/* Cathedral Image Media — interaction layer. No dependencies. */
(() => {
  const $  = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* ---------- header condense ---------- */
  const head = $('.site-head');
  if (head) {
    const onScroll = () => head.classList.toggle('is-scrolled', window.scrollY > 8);
    onScroll();
    addEventListener('scroll', onScroll, { passive: true });
  }

  /* ---------- mobile nav ---------- */
  const btn = $('.menu-btn');
  const nav = $('#site-nav');
  if (btn && nav) {
    const close = () => {
      nav.classList.remove('is-open');
      btn.setAttribute('aria-expanded', 'false');
      document.body.style.removeProperty('overflow');
    };
    btn.addEventListener('click', () => {
      const open = !nav.classList.contains('is-open');
      nav.classList.toggle('is-open', open);
      btn.setAttribute('aria-expanded', String(open));
      if (open) document.body.style.setProperty('overflow', 'hidden');
      else document.body.style.removeProperty('overflow');
    });
    addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
    nav.addEventListener('click', (e) => { if (e.target.closest('a')) close(); });
    matchMedia('(min-width:861px)').addEventListener('change', (e) => { if (e.matches) close(); });
  }

  /* ---------- current page marker ---------- */
  const here = location.pathname.replace(/\/index\.html$/, '/').replace(/\/+$/, '') || '/';
  for (const a of $$('.nav a')) {
    const href = (a.getAttribute('href') || '').replace(/\/+$/, '') || '/';
    if (href === here) a.setAttribute('aria-current', 'page');
  }

  /* ---------- reveal on scroll ---------- */
  const targets = $$('[data-reveal]');
  if (targets.length) {
    const revealAll = () => targets.forEach((t) => t.classList.add('is-in'));

    if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) {
      revealAll();
    } else {
      const io = new IntersectionObserver((entries) => {
        for (const en of entries) {
          if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); }
        }
      }, { rootMargin: '0px 0px -12% 0px', threshold: 0.08 });
      targets.forEach((t) => io.observe(t));

      // failsafe: a throttled or backgrounded tab must never leave the page blank
      addEventListener('load', () => setTimeout(revealAll, 2500), { once: true });
      addEventListener('beforeprint', revealAll);
    }
  }

  /* ---------- intake form ---------- */
  const form = $('form.intake');
  if (!form) return;

  const status = $('.form-status');
  const submit = $('button[type="submit"]', form);
  const done   = $('#intake-done');
  const label  = submit ? submit.innerHTML : '';

  const setStatus = (msg, state) => {
    if (!status) return;
    status.textContent = msg || '';
    if (state) status.dataset.state = state; else delete status.dataset.state;
  };

  const collect = () => {
    const fd = new FormData(form);
    const needs = fd.getAll('need');
    const payload = {
      name: (fd.get('name') || '').toString().trim(),
      email: (fd.get('email') || '').toString().trim(),
      business: (fd.get('business') || '').toString().trim(),
      website: (fd.get('website') || '').toString().trim(),
      phone: (fd.get('phone') || '').toString().trim(),
      budget_timing: (fd.get('timing') || '').toString().trim(),
      needs,
      notes: (fd.get('notes') || '').toString().trim(),
      source: (fd.get('source') || 'website').toString(),
      page: location.pathname,
      hp: (fd.get('company_url') || '').toString(),
    };
    return payload;
  };

  const toMailto = (p) => {
    const lines = [
      `Name: ${p.name}`,
      `Email: ${p.email}`,
      p.business ? `Business: ${p.business}` : '',
      p.website ? `Website: ${p.website}` : '',
      p.phone ? `Phone: ${p.phone}` : '',
      p.needs.length ? `Needs: ${p.needs.join(', ')}` : '',
      p.budget_timing ? `Timing: ${p.budget_timing}` : '',
      '',
      p.notes,
    ].filter(Boolean).join('\n');
    return `mailto:cimediamarketing@gmail.com?subject=${encodeURIComponent('Project enquiry — ' + (p.business || p.name))}&body=${encodeURIComponent(lines)}`;
  };

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const p = collect();

    if (!p.name || !p.email || !p.email.includes('@') || p.needs.length === 0) {
      setStatus('Add your name, a working email, and at least one thing you need.', 'error');
      const firstBad = !p.name ? $('#f-name') : (!p.email.includes('@') ? $('#f-email') : null);
      if (firstBad) firstBad.focus();
      return;
    }

    if (submit) { submit.disabled = true; submit.textContent = 'Sending…'; }
    setStatus('');

    try {
      const res = await fetch('/api/intake', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(p),
      });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      form.hidden = true;
      if (done) { done.hidden = false; done.focus?.(); done.scrollIntoView({ block: 'center', behavior: 'smooth' }); }
    } catch (err) {
      // The endpoint can be deliberately unconfigured. Do not pretend the send
      // worked, and do not scare the visitor: hand them the message by email.
      const link = document.createElement('a');
      link.href = toMailto(p);
      link.textContent = 'Open the message in your email app';
      setStatus('One step left: send these details by email. ', 'error');
      status.append(link);
      const mail = document.createElement('p');
      mail.className = 'small';
      mail.style.margin = '.4rem 0 0';
      mail.textContent = 'Your answers are already in the message, so nothing needs retyping.';
      status.append(mail);
      if (submit) { submit.disabled = false; submit.innerHTML = label; }
    }
  });

  /* keep the mailto link fresh if the send failed and they edit */
  form.addEventListener('input', () => {
    if (status && status.dataset.state === 'error') setStatus('');
  });
})();
