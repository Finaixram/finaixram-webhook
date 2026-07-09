import os, json, hmac, hashlib
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram_signals import add_premium_member, remove_premium_member

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")

def verify_sig(payload, sig):
    if not WEBHOOK_SECRET: return True
    return hmac.compare_digest(hmac.new(WEBHOOK_SECRET.encode(), payload, hashlib.sha256).hexdigest(), sig)

class WebhookHandler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
    def do_POST(self):
        payload = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if not verify_sig(payload, self.headers.get("X-Razorpay-Signature", "")):
            self.send_response(400); self.end_headers(); return
        ev = json.loads(payload).get("event", "")
        tg_id = json.loads(payload).get("payload", {}).get("subscription", {}).get("entity", {}).get("notes", {}).get("telegram_id", "")
        if tg_id:
            if ev == "subscription.activated": add_premium_member(tg_id)
            elif ev in ("subscription.completed","subscription.cancelled","subscription.halted"): remove_premium_member(tg_id)
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")

if __name__ == "__main__":
    port = int(os.getenv("PORT", 9000))
    print(f"Listening on {port}")
    HTTPServer(("0.0.0.0", port), WebhookHandler).serve_forever()
