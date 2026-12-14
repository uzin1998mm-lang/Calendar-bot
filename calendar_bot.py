import os, re, json, io, threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from PIL import Image, ImageDraw, ImageFont
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "8843545504:AAH3WR6Z_kATj-5liLQ7if-yx9QLZyYhk58"
DATA_FILE = "cal_data.json"

class KeepAlive(BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
    def do_HEAD(self): self.send_response(200); self.end_headers()

def load_data():
    if not os.path.exists(DATA_FILE):
        d = {"title": "EGYPT 2D", "link": "https://t.me", "rows": []}
        save_data(d); return d
    with open(DATA_FILE, "r") as f: return json.load(f)

def save_data(d):
    with open(DATA_FILE, "w") as f: json.dump(d, f)

def get_font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def draw_main_calendar(data):
    W, H = 900, 1300
    img = Image.new("RGB", (W, H), "#FAF3EB")
    draw = ImageDraw.Draw(img)
    f_title, f_hdr, f_num, f_side = get_font(34), get_font(16), get_font(22), get_font(18)

    draw.rectangle([0, 0, W, 55], fill="#EB7B30")
    draw.text((W//2, 28), f"{data['title']} CALENDAR", fill="black", font=f_title, anchor="mm")
    draw.rectangle([0, H-45, W, H], fill="#EB7B30")
    draw.text((30, H-22), "Close every Tuesday", fill="black", font=f_hdr, anchor="lm")
    draw.text((W-30, H-22), data["link"], fill="black", font=f_hdr, anchor="rm")

    rows = data["rows"][-60:]
    left_rows, right_rows = rows[:30], rows[30:60]
    times = ["5PM", "6PM", "7PM", "8PM", "9PM", "10PM"]

    def draw_half(x0, r_list):
        cw = [115, 48, 48, 48, 48, 48, 48]
        y = 65
        cx = x0
        for i, h in enumerate(["Date"] + times):
            draw.rectangle([cx, y, cx+cw[i], y+36], fill="#EB7B30", outline="black", width=2)
            draw.text((cx+cw[i]//2, y+18), h, fill="black", font=f_hdr, anchor="mm")
            cx += cw[i]
        y += 36
        for r_idx in range(30):
            row = r_list[r_idx] if r_idx < len(r_list) else {"date": "", "vals": ["", "", "", "", "", ""]}
            cx = x0
            draw.rectangle([cx, y, cx+cw[0], y+38], fill="#F7C59F", outline="black", width=1)
            draw.text((cx+cw[0]//2, y+19), row["date"], fill="black", font=f_hdr, anchor="mm")
            cx += cw[0]
            for c_idx in range(6):
                v = row["vals"][c_idx] if c_idx < len(row["vals"]) else ""
                draw.rectangle([cx, y, cx+cw[c_idx+1], y+38], fill="white", outline="black", width=1)
                draw.text((cx+cw[c_idx+1]//2, y+19), v, fill="black", font=f_num, anchor="mm")
                cx += cw[c_idx+1]
            y += 38

    draw_half(15, left_rows)
    for idx, ch in enumerate(f"{data['title'].title()} 2D Calendar"):
        draw.text((450, 320 + idx*32), ch, fill="black", font=f_side, anchor="mm")
    draw_half(475, right_rows)

    buf = io.BytesIO(); img.save(buf, format="PNG"); buf.seek(0)
    return buf

def draw_small_table(title, cols, idxs, rows):
    n_cols = len(cols) * 2
    cw, rh = 55, 42
    W, H = n_cols * cw + 60, 17 * rh + 120
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    f_t, f_n = get_font(22), get_font(24)

    x0, y0 = 30, 30
    draw.rectangle([x0, y0, x0 + n_cols*cw, y0+42], fill="#EB7B30", outline="black", width=2)
    draw.text((W//2, y0+21), title, fill="black", font=f_t, anchor="mm")
    y0 += 42
    for i, c in enumerate(cols):
        draw.rectangle([x0 + i*2*cw, y0, x0 + (i+1)*2*cw, y0+38], fill="#EB7B30", outline="black", width=2)
        draw.text((x0 + i*2*cw + cw, y0+19), c, fill="black", font=f_t, anchor="mm")
    y0 += 38
    draw.rectangle([x0, y0, x0 + n_cols*cw, y0+16], fill="white", outline="black", width=2)
    y0 += 16

    recent = rows[-16:]
    for r in range(17):
        row = recent[r] if r < len(recent) else {"vals": []}
        digits = []
        for idx in idxs:
            v = row["vals"][idx] if idx < len(row["vals"]) else ""
            digits.extend([v[0], v[1]] if len(v) == 2 else ["", ""])
        for c in range(n_cols):
            draw.rectangle([x0 + c*cw, y0, x0 + (c+1)*cw, y0+rh], fill="white", outline="black", width=2)
            draw.text((x0 + c*cw + cw//2, y0+rh//2), digits[c], fill="black", font=f_n, anchor="mm")
        y0 += rh

    buf = io.BytesIO(); img.save(buf, format="PNG"); buf.seek(0)
    return buf

async def send_all_charts(update: Update, data):
    await update.message.reply_photo(draw_main_calendar(data), caption=f"📅 {data['title']} CALENDAR")
    configs = [
        (["5Pm", "6Pm", "7Pm"], [0, 1, 2]),
        (["8Pm", "9Pm", "10Pm"], [3, 4, 5]),
        (["5Pm", "6pm"], [0, 1]),
        (["7pm", "8Pm"], [2, 3]),
        (["9pm", "10Pm"], [4, 5]),
    ]
    for cols, idxs in configs:
        await update.message.reply_photo(draw_small_table(data["title"].title(), cols, idxs, data["rows"]))

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = (update.message.text or "").strip()
    data = load_data()
    m_date = re.match(r'^(\d{1,2}\.\d{1,2}\.\d{4})\s+(.*)$', txt)
    if m_date:
        dt, rest = m_date.group(1), m_date.group(2)
        nums = re.findall(r'\d{2}|\*', rest)[:6]
        while len(nums) < 6: nums.append("")
        found = next((r for r in data["rows"] if r["date"] == dt), None)
        if found: found["vals"] = nums
        else: data["rows"].append({"date": dt, "vals": nums})
        save_data(data); await send_all_charts(update, data); return

    m_slot = re.match(r'^(5|6|7|8|9|10)\s*pm\s+(\d{2}|\*)$', txt, re.I)
    if m_slot and data["rows"]:
        idx = int(m_slot.group(1)) - 5
        data["rows"][-1]["vals"][idx] = m_slot.group(2)
        save_data(data); await send_all_charts(update, data)

async def cmd_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    if "london" in update.message.text.lower():
        data["title"], data["link"] = "LONDON 2D", "https://t.me"
    else:
        data["title"], data["link"] = "EGYPT 2D", "https://t.me"
    save_data(data); await update.message.reply_text(f"✅ {data['title']} ပြောင်းပြီးပါပြီ။")

async def cmd_clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d = load_data(); d["rows"] = []; save_data(d)
    await update.message.reply_text("🧹 ဇယားကွက် အားလုံး ရှင်းလင်းပြီးပါပြီ။")

if __name__ == "__main__":
    threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), KeepAlive).serve_forever(), daemon=True).start()
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler(["egypt", "london"], cmd_mode))
    app.add_handler(CommandHandler("clear", cmd_clear))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_msg))
    app.run_polling()
