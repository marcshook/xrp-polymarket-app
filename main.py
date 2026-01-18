import time
import requests
from fastapi import FastAPI

app = FastAPI()

ROUND_SECONDS = 900
CONF_THRESHOLD = 70
EV_THRESHOLD = 0.03

start_time = time.time()
start_price = None

def get_xrp_price():
    r = requests.get(
        "https://api.binance.com/api/v3/ticker/price?symbol=XRPUSDT",
        timeout=3
    )
    return float(r.json()["price"])

@app.get("/signal")
def signal():
    global start_price

    if start_price is None:
        start_price = get_xrp_price()

    current = get_xrp_price()
    change = (current - start_price) / start_price

    confidence = min(100, max(0, 50 + abs(change) * 400))
    direction = "UP" if change > 0 else "DOWN"

    market_price = min(0.85, max(0.15, 0.5 + change * 3))
    p_win = confidence / 100
    ev = p_win * (1 - market_price) - (1 - p_win) * market_price

    remaining = ROUND_SECONDS - (time.time() - start_time)

    final_signal = (
        direction
        if confidence >= CONF_THRESHOLD and ev >= EV_THRESHOLD and remaining <= 600
        else "NO BET"
    )

    return {
        "price": round(current, 5),
        "change": round(change * 100, 3),
        "confidence": round(confidence, 1),
        "signal": final_signal,
        "ev": round(ev, 3),
        "time_left": int(remaining)
    }
