/* Cathedral Image Media — enquiry intake.
   Zero dependencies. Forwards to a webhook if configured, otherwise tells the
   front end to fall back to email. Never claims success it cannot verify. */

const clean = (v) => (typeof v === 'string' ? v.trim().slice(0, 4000) : '');
const list = (v) => (Array.isArray(v) ? v.filter((x) => typeof x === 'string').slice(0, 12) : []);

module.exports = async function handler(req, res) {
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return res.status(405).json({ ok: false, error: 'Method not allowed' });
  }

  let body = req.body;
  if (typeof body === 'string') {
    try { body = JSON.parse(body); } catch { body = {}; }
  }
  if (!body || typeof body !== 'object') body = {};

  // honeypot: bots fill hidden fields. Accept silently, store nothing.
  if (clean(body.hp)) return res.status(200).json({ ok: true });

  const name = clean(body.name);
  const email = clean(body.email);
  const needs = list(body.needs);

  const validEmail = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email);
  if (!name || !validEmail || needs.length === 0) {
    return res.status(422).json({ ok: false, error: 'Name, a valid email, and at least one need are required.' });
  }

  const lead = {
    received_at: new Date().toISOString(),
    name,
    email,
    business: clean(body.business),
    website: clean(body.website),
    phone: clean(body.phone),
    timing: clean(body.budget_timing),
    needs,
    notes: clean(body.notes),
    source: clean(body.source) || 'website',
    page: clean(body.page),
    user_agent: clean(req.headers['user-agent']),
  };

  const hookUrl = process.env.INTAKE_WEBHOOK_URL;
  const resendKey = process.env.RESEND_API_KEY;
  const toEmail = process.env.INTAKE_EMAIL;

  try {
    if (resendKey && toEmail) {
      const text = [
        `New enquiry — ${lead.business || lead.name}`,
        '',
        `Name: ${lead.name}`,
        `Email: ${lead.email}`,
        lead.business && `Business: ${lead.business}`,
        lead.website && `Website: ${lead.website}`,
        lead.phone && `Phone: ${lead.phone}`,
        `Needs: ${lead.needs.join(', ')}`,
        lead.timing && `Timing: ${lead.timing}`,
        '',
        lead.notes || '(no notes)',
        '',
        `Source: ${lead.source} · ${lead.page} · ${lead.received_at}`,
      ].filter(Boolean).join('\n');

      const r = await fetch('https://api.resend.com/emails', {
        method: 'POST',
        headers: { Authorization: `Bearer ${resendKey}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          from: process.env.INTAKE_FROM || 'Enquiries <onboarding@resend.dev>',
          to: [toEmail],
          reply_to: lead.email,
          subject: `Enquiry — ${lead.business || lead.name}`,
          text,
        }),
      });
      if (!r.ok) throw new Error(`resend ${r.status}: ${await r.text().catch(() => '')}`);
      return res.status(200).json({ ok: true });
    }

    if (hookUrl) {
      const r = await fetch(hookUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(lead),
      });
      if (!r.ok) throw new Error(`webhook ${r.status}`);
      return res.status(200).json({ ok: true });
    }

    return res.status(503).json({ ok: false, error: 'Intake is not configured yet.' });
  } catch (err) {
    console.error('intake forward failed:', err && err.message);
    return res.status(502).json({ ok: false, error: 'Upstream delivery failed.' });
  }
};
