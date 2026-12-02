# UNFAZED bot: jutarnji plan dana i večernja opomena na Telegram.
# Pokreće ga GitHub Actions (.github/workflows/bot.yml). Token i chat su u secrets.
import os, re, sys, json, datetime, urllib.request, urllib.parse
from zoneinfo import ZoneInfo

TOKEN = os.environ["TG_TOKEN"]; CHAT = os.environ["TG_CHAT"]
TOPIC = "unfz-7c41e9b2a85d3f60"
START = datetime.date(2026, 12, 1)
mode = sys.argv[1] if len(sys.argv) > 1 else "auto"
now = datetime.datetime.now(ZoneInfo("Europe/Belgrade"))
if mode == "auto":
    mode = "jutro" if now.hour == 7 else "vece" if now.hour == 21 else None
    if not mode:
        print("nije vreme", now); sys.exit(0)

src = open(os.path.join(os.path.dirname(__file__), "..", "index.html"), encoding="utf8").read()
HABITS = re.findall(r'\{id:"(\w+)",n:"([^"]+)"', src)
WO = dict(re.findall(r'^ (\d):\{k:"([^"]+)"', src, re.M))
MENU = {d: (a, b, c) for d, a, b, c in re.findall(r'"(\d{4}-\d\d-\d\d)":\[\["(.*?)"\],\["(.*?)"\],\["(.*?)"\]\]', src)}
DN = ["Ponedeljak", "Utorak", "Sreda", "Četvrtak", "Petak", "Subota", "Nedelja"]
MN = ["januar", "februar", "mart", "april", "maj", "jun", "jul", "avgust", "septembar", "oktobar", "novembar", "decembar"]

today = now.date(); ds = today.isoformat()
n = (today - START).days
km = "2,5–3" if n < 7 else "3 bez stajanja" if n < 14 else "3,5–4" if n < 21 else "4–4,5" if n < 28 else "5"
run_day = today.weekday() in (0, 3, 5)  # Pon, Čet, Sub
wo = WO.get(str((today.weekday() + 1) % 7), "")

def poll():
    try:
        r = urllib.request.urlopen(f"https://ntfy.sh/{TOPIC}/json?poll=1&since=24h", timeout=20).read().decode()
        out = []
        for line in r.splitlines():
            m = json.loads(line)
            if m.get("event") == "message":
                try: out.append(json.loads(m["message"]))
                except Exception: pass
        return out
    except Exception as e:
        print("ntfy greska", e); return []

def state():
    try:
        r = urllib.request.urlopen(f"https://ntfy.sh/{TOPIC}/json?poll=1&since=24h", timeout=20).read().decode()
        last = None
        for line in r.splitlines():
            m = json.loads(line)
            if m.get("event") == "message":
                try:
                    st = json.loads(m["message"])
                    if st.get("d") == ds: last = st
                except Exception: pass
        return last
    except Exception as e:
        print("ntfy greska", e); return None

def send(text):
    data = urllib.parse.urlencode({"chat_id": CHAT, "text": text, "parse_mode": "HTML"}).encode()
    print(json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data)).get("ok"))

kms = km
if mode == "jutro":
    msgs = poll()
    mo = msgs[-1].get("mo", {}) if msgs else {}
    m = tuple(x[0] for x in mo[ds]) if ds in mo else MENU.get(ds)
    t = [f"<b>UNFAZED.</b> {DN[today.weekday()]}, {today.day}. {MN[today.month-1]}",
         "", "Mirno. Uporno. Svaki dan.", "",
         "☀️ Ustao u 7? Prvo čaša mlake vode sa limunom, pa skincare.",
         f"🏋️ Trening: <b>{wo}</b>",
         (f"🏃 Trčanje: <b>{kms} km</b> lagano, 9–9,5 km/h (cilj 5 km do Nove godine)" if run_day else "🏃 Danas bez trčanja (Pon, Čet, Sub)"),
         "💊 Kreatin 5 g · 💧 3 L vode · 🚶 8.000 koraka"]
    if m:
        t += ["", "🍽 Danas jedeš:", f"13h · {m[0]}", f"17h · {m[1]}", f"21h · {m[2]}"]
    t += ["", "Otvori app i čekiraj kako ide dan 👉 https://tacicbusiness.github.io/navike/"]
    send("\n".join(t))
else:
    st = state()
    if not st:
        send("🌙 <b>UNFAZED.</b> Danas u aplikaciji nema nijedne kvačice.\n\nAko si radio, čekiraj sada. Ako nisi, imaš još vremena za minimum: 20 min treninga, skincare i san na vreme.\n\nNikad 2 dana zaredom. 👉 https://tacicbusiness.github.io/navike/")
        sys.exit(0)
    h = st.get("h", {})
    left = [name for hid, name in HABITS if not h.get(hid) and not (hid == "trcanje" and not run_day)]
    done = len(HABITS) - len(left)
    pct = round(done / len(HABITS) * 100)
    tasks = [x["n"] for x in st.get("t", []) if not x.get("ok")]
    if not left and not tasks:
        send(f"🔥 <b>UNFAZED.</b> {done}/{len(HABITS)}, dan zatvoren 100%.\n\nTako se gradi. Sad skincare, telefon dole i u krevet do ponoći.")
    else:
        t = [f"🌙 <b>UNFAZED.</b> Danas: <b>{done}/{len(HABITS)}</b> ({pct}%)"]
        if left: t += ["", "Nije čekirano:"] + [f"▫️ {x}" for x in left]
        if tasks: t += ["", "Obaveze koje ostaju:"] + [f"▫️ {x}" for x in tasks]
        t += ["", "Šta možeš, završi sad. Šta ne možeš, sutra ide prvo." if pct >= 70 else "⚠️ Ispod 70%. Sutra nema preskakanja. Nikad 2 dana zaredom.",
              "👉 https://tacicbusiness.github.io/navike/"]
        send("\n".join(t))
