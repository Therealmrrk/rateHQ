# RateLine — NGN ↔ XOF ↔ USD WhatsApp rate bot (v1)

Scope: exactly what's in the PRD. NGN, XOF, USD only. No accounts, no
payments, no alerts, no other currencies. Anything else is a v2 decision
made after real usage — see Section 3 (Non-Goals) and Section 12
(Decision Point) of the PRD.

## Files
- `db.py` — SQLite storage (one `rates` table). Swappable for Supabase later.
- `rates.py` — computes NGN/XOF as a derived cross-rate via the fixed
  XOF/EUR peg + a live USD/EUR rate. Explains why in its docstring.
- `update_rates.py` — run manually, once a day, to refresh rates (Days 1–3).
- `bot.py` — Flask webhook that answers WhatsApp queries (Days 7–10).
- `requirements.txt` — three dependencies, nothing else.

## Local setup
```bash
python -m venv venv && source venv/bin/activate   # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# 1. Check today's NGN/USD parallel rate (e.g. abokifx.com), then:
python update_rates.py 1408

# 2. Run the bot locally:
python bot.py
```

## Connecting WhatsApp (Twilio Sandbox — free, instant)
1. Sign up at twilio.com, activate the WhatsApp Sandbox (Messaging → Try it out).
2. Deploy `bot.py` somewhere public (Render or Railway free tier — push this
   folder to GitHub, connect the repo, set start command
   `gunicorn bot:app`, add `gunicorn` to requirements.txt for production).
3. In the Twilio Sandbox settings, set "WHEN A MESSAGE COMES IN" to:
   `https://<your-deployed-url>/whatsapp`
4. Join the sandbox from your phone (Twilio gives you a join code), then
   message the sandbox number: `NGN XOF`

## Daily rate refresh (Week 1: manual, by design)
Run `python update_rates.py <ngn_per_usd>` once a day. Automating the
scrape is a deliberate week-2+ decision — see `rates.py` docstring.

## Logo / branding
Drop your logo and any front-end/landing assets in wherever you're
integrating this in your own editor — this repo is backend-only
(data + WhatsApp webhook), no UI to brand.

## Day-by-day (matches the PRD)
| Days | What |
|---|---|
| 1–3 | Confirm your rate source, run `update_rates.py` daily by hand |
| 4–6 | Confirm SQLite is storing/reading correctly (`db.py` `__main__` block) |
| 7–10 | Deploy `bot.py`, wire Twilio sandbox, test end-to-end yourself |
| 11–13 | Ship to 10–20 real contacts on the corridor |
| 14 | Publish the Substack/LinkedIn writeup |
