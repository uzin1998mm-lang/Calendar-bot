import os, re, json, io, threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from PIL import Image, ImageDraw, ImageFont
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "8843545504:AAH3WR6Z_kATj-5liLQ7if-yx9QLZyYhk58"
DATA_FILE = "cal_data.json"

INIT_MAIN = [
    ["14.10.2026","11","71","96","60","97","91"],["15.10.2026","98","49","64","73","08","20"],["16.10.2026","36","83","88","69","58","70"],
    ["17.10.2026","48","65","47","18","64","06"],["18.10.2026","45","03","44","73","89","14"],["19.10.2026","11","14","77","91","17","60"],
    ["21.10.2026","80","53","22","97","49","14"],["22.10.2026","21","16","96","64","38","39"],["23.10.2026","87","20","45","51","12","60"],
    ["24.10.2026","67","82","47","18","54","98"],["25.10.2026","62","21","46","00","17","38"],["26.10.2026","*","*","*","*","*","*"],
    ["28.10.2026","37","60","87","69","98","47"],["29.10.2026","85","90","82","39","06","84"],["30.10.2026","24","61","47","02","80","27"],
    ["31.10.2026","06","17","55","35","87","13"],["1.11.2026","21","35","51","70","64","41"],["2.11.2026","28","67","74","22","27","81"],
    ["4.11.2026","86","70","34","02","88","63"],["5.11.2026","04","63","50","85","48","03"],["6.11.2026","44","73","00","96","49","79"],
    ["7.11.2026","40","71","25","38","42","23"],["8.11.2026","69","76","97","29","50","03"],["9.11.2026","66","12","87","26","48","99"],
    ["11.11.2026","27","11","82","59","90","14"],["12.11.2026","12","49","84","22","32","34"],["13.11.2026","42","08","58","93","76","38"],
    ["14.11.2026","62","33","74","37","06","83"],["15.11.2026","90","85","69","00","76","17"],["16.11.2026","95","42","34","33","87","28"],
    ["18.11.2026","84","35","98","38","65","44"],["19.11.2026","71","18","97","31","24","39"],["20.11.2026","77","45","96","87","40","73"],
    ["21.11.2026","35","46","84","23","86","14"],["22.11.2026","37","55","86","63","48","83"],["23.11.2026","43","72","11","74","69","77"],
    ["25.11.2026","76","28","07","60","23","85"],["26.11.2026","75","96","97","11","34","80"],["27.11.2026","13","28","32","02","94","68"],
    ["28.11.2026","44","23","64","38","72","14"],["29.11.2026","04","38","87","53","76","94"],["30.11.2026","43","67","96","99","89","14"],
    ["2.12.2026","75","35","09","28","78","16"],["3.12.2026","22","79","50","07","81","90"],["4.12.2026","03","25","40","77","92","39"],
    ["5.12.2026","27","02","30","45","11","82"],["6.12.2026","69","73","44","39","63","09"],["7.12.2026","16","48","62","00","08","96"],
    ["9.12.2026","88","17","64","05","00","20"],["10.12.2026","30","93","38","75","17","43"],["11.12.2026","68","01","94","85","79","62"],
    ["12.12.2026","00","73","16","34","83","10"],["13.12.2026","63","87","75","54","66","82"]
]
INIT_SMALL = [r[1:] for r in INIT_MAIN[-16:]]

class KeepAlive(BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
    def do_HEAD(self): self.send_response(200); self.end_headers()

def load_data():
    if not os.path.exists(DATA_FILE):
        d = {"title": "EGYPT 2D", "link": "https://t.me/Egypt2d", "rows": [{"date": r[0], "vals": r[1:]} for r in INIT_MAIN], "small": INIT_SMALL}
        save_data(d); return d
    with open(DATA_FILE, "r") as f: return json.load(f)

def save_data(d):
    with open(DATA_FILE, "w") as f: json.dump(d, f)

def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def draw_main(data):
    W, H = 900, 1300
    img = Image.new("RGB", (W, H), "#FAF3EB"); d = ImageDraw.Draw(img)
    ft, fh, fn, fs = font(34), font(16), font(22), font(18)
    d.rectangle([0, 0, W, 55], fill="#EB7B30"); d.text((W//2, 28), f"{data['title']} CALENDAR", fill="black", font=ft, anchor="mm")
    d.rectangle([0, H-45, W, H], fill="#EB7B30"); d.text((30, H-22), "Close every Tuesday", fill="black", font=fh, anchor="lm")
    d.text((W-30, H-22), data["link"], fill="black", font=fh, anchor="rm")
    rows = data["rows"][-60:]
    for x0, rlist in [(15, rows[:30]), (475, rows[30:60])]:
        cw, y, cx = (115, 48, 48, 48, 48, 48, 48), 65, x0

        for i, h in enumerate(["Date", "5PM", "6PM", "7PM", "8PM", "9PM", "10PM"]):
            d.rectangle([cx, y, cx+cw[i], y+36], fill="#EB7B30", outline="black", width=2); d.text((cx+cw[i]//2, y+18), h, fill="black", font=fh, anchor="mm"); cx += cw[i]
        y += 36
        for ri in range(30):
            row = rlist[ri] if ri < len(rlist) else {"date": "", "vals": [""]*6}
            cx = x0; d.rectangle([cx, y, cx+cw[0], y+38], fill="#F7C59F", outline="black", width=1); d.text((cx+cw[0]//2, y+19), row["date"], fill="black", font=fh, anchor="mm"); cx += cw[0]
            for ci in range(6):
                v = row["vals"][ci] if ci < len(row["vals"]) else ""
                d.rectangle([cx, y, cx+cw[ci+1], y+38], fill="white", outline="black", width=1); d.text((cx+cw[ci+1]//2, y+19), v, fill="black", font=fn, anchor="mm"); cx += cw[ci+1]
            y += 38
    for idx, ch in enumerate(f"{data['title'].title()} Calendar"): d.text((450, 320 + idx*32), ch, fill="black", font=fs, anchor="mm")
    buf = io.BytesIO(); img.save(buf, format="PNG"); buf.seek(0); return buf

def draw_small(title, cols, idxs, srows):
    nc, cw, rh = len(cols)*2, 55, 42
    W, H = nc*cw + 60, 17*rh + 120
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img); ft, fn = font(22), font(24)
    x0, y0 = 30, 30
    d.rectangle([x0, y0, x0+nc*cw, y0+42], fill="#EB7B30", outline="black", width=2); d.text((W//2, y0+21), title, fill="black", font=ft, anchor="mm"); y0 += 42
    for i, c in enumerate(cols): d.rectangle([x0+i*2*cw, y0, x0+(i+1)*2*cw, y0+38], fill="#EB7B30", outline="black", width=2); d.text((x0+i*2*cw+cw, y0+19), c, fill="black", font=ft, anchor="mm")
    y0 += 38; d.rectangle([x0, y0, x0+nc*cw, y0+16], fill="white", outline="black", width=2); y0 += 16
    rec = srows[-16:]
    for r in range(17):
        vals = rec[r] if r < len(rec) else []
        digs = [ch for idx in idxs for ch in ((list(vals[idx]) + ["", ""])[:2] if idx < len(vals) else ["", ""])]
        for c in range(nc): d.rectangle([x0+c*cw, y0, x0+(c+1)*cw, y0+rh], fill="white", outline="black", width=2); d.text((x0+c*cw+cw//2, y0+rh//2), digs[c], fill="black", font=fn, anchor="mm")
        y0 += rh
    buf = io.BytesIO(); img.save(buf, format="PNG"); buf.seek(0); return buf
async def send_all(u: Update, data):
    await u.message.reply_photo(draw_main(data), caption=f"📅 {data['title']} CALENDAR")
    for cols, idxs in [(["5Pm","6Pm","7Pm"],[0,1,2]),(["8Pm","9Pm","10Pm"],[3,4,5]),(["5Pm","6pm"],[0,1]),(["7pm","8Pm"],[2,3]),(["9pm","10Pm"],[4,5])]:
        await u.message.reply_photo(draw_small(data["title"].title(), cols, idxs, data["small"]))

async def cmd_date(u: Update, c: ContextTypes.DEFAULT_TYPE):
    txt, data = (u.message.text or "").strip(), load_data()
    if m := re.search(r'(\d{1,2}\.\d{1,2}\.20\d{2})', txt):
        dt = m.group(1)
        if f := next((r for r in data["rows"] if r["date"] == dt), None):
            f["vals"] = [""]*6
            if data["small"]: data["small"][-1] = [""]*6
        else:
            data["rows"].append({"date": dt, "vals": [""]*6})
            data["small"] = (data["small"] + [[""]*6])[-16:]
        save_data(data); await u.message.reply_text(f"📅 ရက်စွဲ {dt} အသစ်သတ်မှတ်ပြီးပါပြီ။ ဂဏန်းရိုက်ထည့်နိုင်ပါပြီ။")

async def on_msg(u: Update, c: ContextTypes.DEFAULT_TYPE):
    try:
        txt, data = (u.message.text or "").strip(), load_data()
        if m := re.match(r'^(\d{1,2}\.\d{1,2}\.20\d{2})\s*(.*)$', txt):
            dt, nums = m.group(1), (re.findall(r'\d{2}|\*', m.group(2)) + [""]*6)[:6]
            if f := next((r for r in data["rows"] if r["date"] == dt), None): f["vals"] = nums; data["small"][-1] = nums
            else: data["rows"].append({"date": dt, "vals": nums}); data["small"] = (data["small"] + [nums])[-16:]
            save_data(data); await send_all(u, data); return
        if (m := re.match(r'^(5|6|7|8|9|10)\s*pm\s*(\d{2}|\*)$', txt, re.I)) and data["rows"]:
            idx = int(m.group(1)) - 5; data["rows"][-1]["vals"][idx] = data["small"][-1][idx] = m.group(2)
            save_data(data); await send_all(u, data); return
        if (nums := re.findall(r'\d{2}|\*', txt)) and data["rows"]:
            vals = data["rows"][-1]["vals"]
            for n in nums:
                if "" in vals:
                    idx = vals.index("")
                    vals[idx] = data["small"][-1][idx] = n
            save_data(data); await send_all(u, data)
    except Exception as e:
        await u.message.reply_text(f"⚠️ Error: {e}")

async def cmd_mode(u: Update, c: ContextTypes.DEFAULT_TYPE):
    data = load_data(); is_lon = "london" in u.message.text.lower()
    data["title"], data["link"] = ("LONDON 2D", "https://t.me") if is_lon else ("EGYPT 2D", "https://t.me/Egypt2d")
    save_data(data); await u.message.reply_text(f"✅ {data['title']} ပြောင်းပြီးပါပြီ။")

async def cmd_clear(u: Update, c: ContextTypes.DEFAULT_TYPE):
    if os.path.exists(DATA_FILE): os.remove(DATA_FILE)
    await u.message.reply_text("🔄 မူလဂဏန်းများ ပြန်ထည့်ပြီးပါပြီ။ /show နှိပ်ကြည့်ပါ။")

if __name__ == "__main__":
    threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), KeepAlive).serve_forever(), daemon=True).start()
    app = Application.builder().token(BOT_TOKEN).build()
async def cmd_show(u, c): await send_all(u, load_data())
app.add_handler(CommandHandler("show", cmd_show))
app.add_handler(CommandHandler("date", cmd_date))

app.add_handler(CommandHandler(["egypt", "london"], cmd_mode))
app.add_handler(CommandHandler("clear", cmd_clear))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_msg))
app.run_polling()
