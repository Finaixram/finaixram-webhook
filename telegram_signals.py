import os, sys, json, datetime, urllib.request, urllib.parse

BOT_TOKEN        = os.getenv("TELEGRAM_BOT_TOKEN", "")   # set on the host, never in code (key cleanup Dec 19)
RAM_CHAT_ID      = "1332778697"
FREE_CHANNEL_ID  = os.getenv("FREE_CHANNEL_ID",  "-1004428117809")
PREMIUM_GROUP_ID = os.getenv("PREMIUM_GROUP_ID", "-1003515649075")
RAZORPAY_LINK    = "rzp.io/rzp/tMYbqe4"
API_BASE         = f"https://api.telegram.org/bot{BOT_TOKEN}"

def send(text, chat_id=RAM_CHAT_ID, parse_mode="HTML"):
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text, "parse_mode": parse_mode}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{API_BASE}/sendMessage", data=data), timeout=15) as r:
            resp = json.loads(r.read())
            return resp.get("ok", False)
    except Exception as e:
        print(f"[ERROR] {chat_id}: {e}"); return False

def add_premium_member(user_id):
    if not PREMIUM_GROUP_ID: return False
    data = urllib.parse.urlencode({"chat_id": PREMIUM_GROUP_ID, "user_id": user_id}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{API_BASE}/unbanChatMember", data=data), timeout=10) as r:
            resp = json.loads(r.read())
            if resp.get("ok"): send(f"Welcome to Finaixram Premium!", user_id); return True
    except Exception as e: print(f"[ERROR] add_premium: {e}")
    return False

def remove_premium_member(user_id):
    if not PREMIUM_GROUP_ID: return False
    data = urllib.parse.urlencode({"chat_id": PREMIUM_GROUP_ID, "user_id": user_id, "until_date": 0}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{API_BASE}/banChatMember", data=data), timeout=10) as r:
            return json.loads(r.read()).get("ok", False)
    except Exception as e: print(f"[ERROR] remove_premium: {e}"); return False
