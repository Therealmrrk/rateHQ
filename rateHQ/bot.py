"""
WhatsApp webhook (Twilio Sandbox). Deploy this, point Twilio's sandbox
"WHEN A MESSAGE COMES IN" webhook at:  https://<your-deployed-url>/whatsapp

Supported messages (case-insensitive), e.g.:
    NGN XOF
    USD NGN
    rate ngn usd
"""

import os
import re
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from db import get_latest_rate, init_db

app = Flask(__name__)
init_db()

SUPPORTED = {"NGN", "XOF", "USD"}
HELP_TEXT = (
    "*RateHQ*\n"
    "------------------\n"
    "I track NGN, XOF and USD parallel-market rates.\n"
    "Send two currency codes, e.g.:\n"
    "  NGN XOF\n"
    "  USD NGN"
)

def parse_pair(text: str):
    codes = re.findall(r"[A-Za-z]{3}", text.upper())
    if len(codes) < 2:
        return None
    base, quote = codes[0], codes[1]
    if base not in SUPPORTED or quote not in SUPPORTED or base == quote:
        return None
    return f"{base}_{quote}"


@app.route("/update", methods=["POST"])
def update_rate():
    if request.headers.get("X-Update-Key") != os.environ.get("UPDATE_KEY"):
        return "unauthorized", 401
    
    rate_val = request.values.get("rate")
    if not rate_val:
        return "missing 'rate' parameter", 400
        
    try:
        ngn_per_usd = float(rate_val)
    except ValueError:
        return "invalid 'rate' parameter", 400

    from rates import compute_pairs
    from db import save_rate
    for pair, (rate, source) in compute_pairs(ngn_per_usd).items():
        save_rate(pair, rate, source)
    return "updated", 200


@app.route("/whatsapp", methods=["POST"])
def whatsapp_reply():
    incoming = request.values.get("Body", "").strip()
    resp = MessagingResponse()
    msg = resp.message()

    pair = parse_pair(incoming)
    if pair is None:
        msg.body(HELP_TEXT)
        return str(resp)

    data = get_latest_rate(pair)
    if data is None:
        msg.body(f"No rate on file yet for {pair.replace('_', '/')}. Try again shortly.")
        return str(resp)
    base, quote = pair.split("_")
    msg.body(
        f"*RateHQ*\n"
        f"------------------\n"
        f"1 {base} = {data['rate']:.4f} {quote}\n"
        f"Updated: {data['timestamp']}\n"
        f"Source: {data['source']}\n"
        f"------------------\n"
        f"⚠️ Indicative parallel-market estimate — not an official/bank rate."
    )
    return str(resp)

if __name__ == "__main__":
    app.run(debug=True, port=5000)

@app.route("/auto-update", methods=["POST"])
def auto_update():
    if request.headers.get("X-Update-Key") != os.environ.get("UPDATE_KEY"):
        return "unauthorized", 401
    from rates import scrape_usd_ngn_rate, compute_pairs
    from db import save_rate
    try:
        ngn_per_usd = scrape_usd_ngn_rate()
    except Exception as e:
        return f"scrape failed: {e}", 500
    for pair, (rate, source) in compute_pairs(ngn_per_usd).items():
        save_rate(pair, rate, source)
    return f"updated at {ngn_per_usd}", 200