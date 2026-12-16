import os, random, threading, time, urllib.request

TARGETS = [t for t in os.environ["TARGETS"].split() if t]
RPS = float(os.environ.get("RPS", "5"))
CURRENCIES = os.environ.get("CURRENCIES", "USD EUR GBP INR").split()
WORKERS = int(os.environ.get("WORKERS", "8"))


def expand(t):
    return (t.replace("{cur}", random.choice(CURRENCIES))
             .replace("{n}", str(random.randint(1, 400)))
             .replace("{sku}", str(random.randint(1, 300)))
             .replace("{amount}", str(random.randint(5, 500))))


def worker():
    while True:
        t = expand(random.choice(TARGETS))
        method, _, url = t.partition("+") if t.startswith(("GET+", "POST+")) else ("GET", "+", t)
        req = urllib.request.Request(url, data=b"" if method == "POST" else None, method=method)
        try:
            urllib.request.urlopen(req, timeout=30).read()
        except Exception:
            pass
        time.sleep(WORKERS / RPS)


for _ in range(WORKERS):
    threading.Thread(target=worker, daemon=True).start()
while True:
    time.sleep(60)
