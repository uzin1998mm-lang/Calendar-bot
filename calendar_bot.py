import os, re, json, io, threading, asyncio, base64, urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler
from PIL import Image, ImageDraw, ImageFont
from telegram import Update, InputMediaPhoto
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

EGYPT_BOT_TOKEN = "8843545504:AAH3WR6Z_kATj-5liLQ7if-yx9QLZyYhk58"
LONDON_BOT_TOKEN = "9023220551:AAG-P4RDiIPzwNXqSHWwUVATKPfMwpBDwHc"
LONDON_CHANNEL = "@LONDON2D2025"

INIT_EGYPT = [
    ["04.12.2026", "03", "25", "40", "77", "92", "39"],
    ["05.12.2026", "27", "02", "30", "45", "11", "82"],
    ["06.12.2026", "69", "73", "44", "39", "63", "09"],
    ["07.12.2026", "16", "48", "62", "00", "08", "96"],
    ["09.12.2026", "88", "17", "64", "05", "00", "20"],
    ["10.12.2026", "30", "93", "38", "75", "17", "43"],
    ["11.12.2026", "68", "01", "94", "85", "79", "62"],
    ["12.12.2026", "00", "73", "16", "34", "83", "10"],
    ["13.12.2026", "63", "87", "75", "54", "66", "82"],
    ["14.12.2026", "06", "15", "66", "61", "45", "80"],
    ["16.12.2026", "47", "51", "42", "16", "71", "84"],
    ["17.12.2026", "22", "57", "32", "69", "43", "41"],
    ["18.12.2026", "72", "96", "13", "60", "05", "32"],
    ["19.12.2026", "73", "36", "48", "53", "62", "96"],
    ["20.12.2026", "56", "74", "81", "37", "11", "72"],
    ["21.12.2026", "04", "87", "98", "18", "43", "20"],
    ["23.12.2026", "76", "69", "12", "11", "35", "96"],
    ["24.12.2026", "51", "76", "12", "55", "93", "16"],
    ["25.12.2026", "98", "88", "76", "55", "29", "96"],
    ["26.12.2026", "77", "57", "72", "93", "65", "45"],
    ["27.12.2026", "16", "08", "26", "22", "41", "93"],
    ["28.12.2026", "31", "02", "18", "80", "36", "12"],
]




INIT_LONDON = [
    ["31.10.2026","61","88","87","65","74","96"],["1.11.2026","27","88","86","52","61","29"],["2.11.2026","05","78","36","23","64","83"],
    ["3.11.2026","71","04","20","49","07","91"],["5.11.2026","54","79","96","02","49","34"],["6.11.2026","13","78","80","61","28","84"],
    ["7.11.2026","59","27","49","53","77","73"],["8.11.2026","88","98","69","95","00","39"],["9.11.2026","53","60","69","56","94","21"],
    ["10.11.2026","75","30","69","11","46","81"],["12.11.2026","10","89","69","73","30","83"],["13.11.2026","93","46","51","84","44","60"],
    ["14.11.2026","86","05","63","35","77","13"],["15.11.2026","55","02","76","65","29","36"],["16.11.2026","12","91","00","45","36","52"],
    ["17.11.2026","07","30","38","14","78","45"],["19.11.2026","99","01","58","63","79","82"],["20.11.2026","99","17","51","06","18","26"],
    ["21.11.2026","69","88","16","87","75","90"],["22.11.2026","28","02","44","56","85","38"],["23.11.2026","86","75","48","13","50","00"],
    ["24.11.2026","42","77","34","27","94","70"],["26.11.2026","96","17","55","03","74","85"],["27.11.2026","18","37","72","44","59","50"],
    ["28.11.2026","89","06","66","18","21","93"],["29.11.2026","05","59","96","27","21","81"],["30.11.2026","73","22","47","16","85","59"],
    ["1.12.2026","96","30","64","81","59","28"],["3.12.2026","08","45","24","62","50","89"],["4.12.2026","47","56","84","68","49","72"],
    ["5.12.2026","95","28","42","73","04","60"],["6.12.2026","74","27","12","30","69","29"],["7.12.2026","34","81","08","33","82","49"],
    ["8.12.2026","54","78","19","30","89","44"],["10.12.2026","05","97","29","80","16","64"],["11.12.2026","18","83","56","00","91","22"],["12.12.2026","84","77","56","63","75","16"],
    ["13.12.2026","11","35","80","41","52","79"],["14.12.2026","28","95","50","73","07","65"],["15.12.2026","69","15","06","20","23","85"],
    ["25.12.2026","54","82","70","41","33","73"],
    ["26.12.2026","36","11","70","41","22","59"],
    ["27.12.2026","46","82","34","57","20","13"],
]

class KeepAlive(BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
    def do_HEAD(self): self.send_response(200); self.end_headers()

GH_TOKEN = os.environ.get("GH_TOKEN", "")
GH_REPO = "uzin1998mm-lang/Calendar-bot"

def gh_req(fn, method="GET", body=None):
    if not GH_TOKEN: return None
    req = urllib.request.Request(f"https://github.com{GH_REPO}/contents/{fn}", data=json.dumps(body).encode() if body else None, method=method, headers={"Authorization": f"token {GH_TOKEN}", "Accept": "application/vnd.github.v3+json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r: return json.loads(r.read().decode())
    except Exception: return None

def load_data(m):
    fn = f"{m}_data.json"
    if not os.path.exists(fn):
        if res := gh_req(fn):
            d = json.loads(base64.b64decode(res["content"]).decode())
            with open(fn, "w") as f: json.dump(d, f)
            return d
        src = INIT_LONDON if m == "london" else INIT_EGYPT
        d = {"rows": [{"date": r[0], "vals": r[1:]} for r in src]}
        save_data(d, m); return d
    with open(fn, "r") as f: return json.load(f)

def save_data(d, m):
    fn = f"{m}_data.json"
    with open(fn, "w") as f: json.dump(d, f)
    if GH_TOKEN:
        res = gh_req(fn)
        body = {"message": f"update {fn}", "content": base64.b64encode(json.dumps(d).encode()).decode()}
        if res and "sha" in res: body["sha"] = res["sha"]
        gh_req(fn, "PUT", body)


def font(sz, mm=False):
    paths = ["/usr/share/fonts/truetype/noto/NotoSansMyanmar-Bold.ttf", "/usr/share/fonts/truetype/padauk/Padauk-Bold.ttf"] if mm else []
    paths += ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
    for p in paths:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def to_buf(img):
    b = io.BytesIO(); img.save(b, format="PNG"); b.seek(0); return b

def draw_eg_main(data):
    W, H = 900, 1300
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    ft, fh, fn, fs = font(34), font(16), font(22), font(18)
    d.rectangle([0, 0, W, 55], fill="#EB7B30"); d.text((W//2, 28), "EGYPT 2D CALENDAR", fill="black", font=ft, anchor="mm")
    d.rectangle([0, H-45, W, H], fill="#EB7B30"); d.text((30, H-22), "Close every Tuesday", fill="black", font=fh, anchor="lm")
    d.text((W-30, H-22), "https://t.me", fill="black", font=fh, anchor="rm")
    rows = [r for r in data["rows"] if (lambda p: int(p[2])*10000 + int(p[1])*100 + int(p[0]))(r["date"].split(".")) >= 20261220]
    rows = rows[((len(rows) - 1) // 60) * 60 :][:60]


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
    for idx, ch in enumerate("Egypt 2D Calendar"): d.text((450, 320 + idx*32), ch, fill="black", font=fs, anchor="mm")
    return to_buf(img)
def draw_eg_small(cols, idxs, rows):
    nc, cw, rh = len(cols)*2, 92, 92
    tw = nc * cw
    n_rows = max(17, len(rows))
    W, H = tw + 300, n_rows * rh + 180

    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img); ft, fn = font(42), font(46)
    x0, y0 = 20, 30
    d.rectangle([x0, y0, x0+tw, y0+50], fill="#EB7B30", outline="black", width=3); d.text((x0+tw//2, y0+25), "Egypt 2D", fill="black", font=ft, anchor="mm")
    for i, h in enumerate(cols): d.rectangle([x0+i*2*cw, y0+50, x0+(i+1)*2*cw, y0+100], fill="#EB7B30", outline="black", width=3); d.text((x0+(2*i+1)*cw, y0+75), h, fill="black", font=fn, anchor="mm")
    y0 += 100

    rec = rows[-n_rows:]
    for r in range(n_rows):

        vals = rec[r]["vals"] if r < len(rec) else []
        digs = [ch for idx in idxs for ch in ((list(vals[idx]) + ["", ""])[:2] if idx < len(vals) else ["", ""])]
        for c in range(nc): d.rectangle([x0+c*cw, y0, x0+(c+1)*cw, y0+rh], fill="white", outline="black", width=3); d.text((x0+c*cw+cw//2, y0+rh//2), digs[c], fill="black", font=fn, anchor="mm")
        y0 += rh
    return to_buf(img)

def draw_lon_cal(data):
    W, H = 900, 1300
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    ft, fh, fn = font(28), font(15), font(22)
    rows = [r for r in data["rows"] if (lambda p: int(p[2])*10000 + int(p[1])*100 + int(p[0]))(r["date"].split(".")) >= 20261225]

    disp = rows[((len(rows) - 1) // 44) * 44 :][:44]
    for x0, rlist in [(15, disp[:22]), (475, disp[22:])]:
        d.rectangle([x0, 15, x0+410, 62], fill="#4E2712"); d.text((x0+205, 38), "LONDON 2D 90 Z", fill="#F7DC6F", font=ft, anchor="mm")
        cw, y, cx = (110, 50, 50, 50, 50, 50, 50), 62, x0
        for i, h in enumerate(["DATE / TIME","9:30","11:30","1:30","3:30","5:30","7:30"]):
            d.rectangle([cx, y, cx+cw[i], y+36], fill="#381808", outline="#D4AF37", width=1); d.text((cx+cw[i]//2, y+18), h, fill="white", font=fh, anchor="mm"); cx += cw[i]
        y += 36
        for ri in range(22):
            row = rlist[ri] if ri < len(rlist) else {"date": "", "vals": [""]*6}
            cx = x0; d.rectangle([cx, y, cx+cw[0], y+48], fill="#F6F7D7", outline="#666", width=1); d.text((cx+cw[0]//2, y+24), row["date"], fill="#145A32", font=fh, anchor="mm"); cx += cw[0]
            for ci in range(6):
                v = row["vals"][ci] if ci < len(row["vals"]) else ""
                d.rectangle([cx, y, cx+cw[ci+1], y+48], fill="white", outline="#666", width=1); d.text((cx+cw[ci+1]//2, y+24), v, fill="black", font=fn, anchor="mm"); cx += cw[ci+1]
            y += 48
        d.rectangle([x0, y, x0+410, y+42], fill="#4E2712"); d.text((x0+205, y+21), "@LONDON2D2025", fill="#F7DC6F", font=fh, anchor="mm")
    txt_img = Image.new("RGBA", (400, 45), (0,0,0,0))
    ImageDraw.Draw(txt_img).text((200, 22), "Close every wednesday", fill="#145A32", font=font(20, mm=True), anchor="mm")
    rot = txt_img.rotate(270, expand=True)
    img.paste(rot, (450 - rot.width//2, 650 - rot.height//2), rot)
    return to_buf(img)

def draw_lon_big(data):
    cw, rh = 55, 44
    W, H = 12*cw + 60, 21*rh + 150
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img); ft, fn = font(28), font(24)
    x0, y0 = 30, 20
    d.rectangle([x0, y0, x0+12*cw, y0+48], fill="white", outline="black", width=2); d.text((W//2, y0+24), "LONDON 2D 90 Z", fill="#145A32", font=ft, anchor="mm"); y0 += 48
    for i, h in enumerate(["9:30","11:30","1:30","3:30","5:30","7:30"]):
        d.rectangle([x0+i*2*cw, y0, x0+(i+1)*2*cw, y0+40], fill="#4E2712", outline="black", width=2); d.text((x0+i*2*cw+cw, y0+20), h, fill="#F7DC6F", font=font(20), anchor="mm")
    y0 += 40
    rec = data["rows"][-21:]
    for r in range(21):
        vals = rec[r]["vals"] if r < len(rec) else []
        digs = [ch for idx in range(6) for ch in (((list(vals[idx]) + ["",""])[:2]) if idx < len(vals) else ["",""])]
        for c in range(12): d.rectangle([x0+c*cw, y0, x0+(c+1)*cw, y0+rh], fill="white", outline="black", width=2); d.text((x0+c*cw+cw//2, y0+rh//2), digs[c], fill="black", font=fn, anchor="mm")
        y0 += rh
    d.rectangle([x0, y0+8, x0+12*cw, y0+48], fill="white", outline="black", width=2); d.text((W//2, y0+28), "https://t.me", fill="black", font=font(20), anchor="mm")
    return to_buf(img)

def draw_lon_6time(data):
    cw, rh = 72, 72
    tw = 4 * cw
    W, H = tw + 340, 16*rh + 180
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img); ft, fn = font(30), font(34)
    x0, y0 = 20, 20
    d.rectangle([x0, y0, x0+tw, y0+52], fill="white", outline="black", width=2); d.text((x0+tw//2, y0+26), "LONDON 90 Z", fill="#145A32", font=ft, anchor="mm"); y0 += 52
    d.rectangle([x0, y0, x0+tw, y0+48], fill="#4E2712", outline="black", width=2); d.text((x0+tw//2, y0+24), "6 TIME", fill="#F7DC6F", font=ft, anchor="mm"); y0 += 48
    rec = data["rows"][-5:]
    for r in range(5):
        vals = rec[r]["vals"] if r < len(rec) else [""]*6
        for br in range(3):
            digs = ((list(vals[br*2])+["",""])[:2]) + ((list(vals[br*2+1])+["",""])[:2])
            for c in range(4): d.rectangle([x0+c*cw, y0, x0+(c+1)*cw, y0+rh], fill="white", outline="black", width=2); d.text((x0+c*cw+cw//2, y0+rh//2), digs[c], fill="black", font=fn, anchor="mm")
            y0 += rh
        y0 += 10
    for c in range(4): d.rectangle([x0+c*cw, y0, x0+(c+1)*cw, y0+rh], fill="white", outline="black", width=2)
    return to_buf(img)

def draw_lon_pair(cols, idxs, data):
    cw, rh = 72, 72
    tw = 4 * cw
    W, H = tw + 340, 18*rh + 140
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img); ft, fn = font(30), font(34)
    x0, y0 = 20, 20
    d.rectangle([x0, y0, x0+tw, y0+52], fill="white", outline="black", width=2); d.text((x0+tw//2, y0+26), "LONDON 2D", fill="#145A32", font=ft, anchor="mm"); y0 += 52
    for i, h in enumerate(cols): d.rectangle([x0+i*2*cw, y0, x0+(i+1)*2*cw, y0+48], fill="#4E2712", outline="black", width=2); d.text((x0+i*2*cw+cw, y0+24), h, fill="#F7DC6F", font=ft, anchor="mm")
    y0 += 48
    rec = data["rows"][-17:]
    for r in range(18):
        vals = rec[r]["vals"] if r < len(rec) else []
        digs = [ch for idx in idxs for ch in ((list(vals[idx])+["",""])[:2] if idx < len(vals) else ["",""])]
        for c in range(4): d.rectangle([x0+c*cw, y0, x0+(c+1)*cw, y0+rh], fill="white", outline="black", width=2); d.text((x0+c*cw+cw//2, y0+rh//2), digs[c], fill="black", font=fn, anchor="mm")
        y0 += rh
    return to_buf(img)

def build_app(tok, m):
    app = Application.builder().token(tok).build()
    async def send_all(u: Update, post_ch=True):

        data = load_data(m)
        if m == "london":
            imgs = [draw_lon_cal(data), draw_lon_big(data), draw_lon_6time(data)] + [draw_lon_pair(c, i, data) for c, i in [((["9:30","11:30"],[0,1])),((["1:30","3:30"],[2,3])),((["5:30","7:30"],[4,5]))]]
            media = []
            for im in imgs:
                im.seek(0)
                media.append(InputMediaPhoto(im))
            await u.message.reply_media_group(media)
            if LONDON_CHANNEL and post_ch:

                for im in imgs: im.seek(0)
                await app.bot.send_media_group(LONDON_CHANNEL, [InputMediaPhoto(im, caption="*** 🅛🅞🅝🅓🅞🅝 ➋🅓 ***\n 90🆉 🆄🅿🅳🅰🆃🅴" if i == 0 else None) for i, im in enumerate(imgs)])
        else:
            media = [InputMediaPhoto(draw_eg_main(data))]
            for cols, idxs in [(["5Pm","6Pm","7Pm"],[0,1,2]),(["8Pm","9Pm","10Pm"],[3,4,5]),(["5Pm","6pm"],[0,1]),(["7pm","8Pm"],[2,3]),(["9pm","10Pm"],[4,5])]:
                media.append(InputMediaPhoto(draw_eg_small(cols, idxs, data["rows"])))
            await u.message.reply_media_group(media)


    async def cmd_date(u: Update, c: ContextTypes.DEFAULT_TYPE):
        txt, data = (u.message.text or "").strip(), load_data(m)
        if mat := re.search(r'(\d{1,2}\.\d{1,2}\.20\d{2})', txt):
            dt = mat.group(1)
            if f := next((r for r in data["rows"] if r["date"] == dt), None): f["vals"] = [""]*6
            else: data["rows"].append({"date": dt, "vals": [""]*6})
            save_data(data, m); await u.message.reply_text(f"📅 ရက်စွဲ {dt} သတ်မှတ်ပြီးပါပြီ။ ထွက်ဂဏန်း ရိုက်ထည့်နိုင်ပါပြီ။")

    async def on_msg(u: Update, c: ContextTypes.DEFAULT_TYPE):
        try:
            txt, data = (u.message.text or "").strip(), load_data(m)
            if mat := re.match(r'^(\d{1,2}\.\d{1,2}\.20\d{2})\s*(.*)$', txt):
                dt, nums = mat.group(1), (re.findall(r'\d{2}|\*', mat.group(2)) + [""]*6)[:6]
                if f := next((r for r in data["rows"] if r["date"] == dt), None): f["vals"] = nums
                else: data["rows"].append({"date": dt, "vals": nums})
                save_data(data, m); await send_all(u); return
            if (nums := re.findall(r'\d{2}|\*', txt)) and data["rows"]:
                vals = data["rows"][-1]["vals"]
                for n in nums:
                    if "" in vals: vals[vals.index("")] = n
                save_data(data, m); await send_all(u)
        except Exception as e:
            await u.message.reply_text(f"⚠️ Error: {e}")

    async def cmd_clear(u: Update, c: ContextTypes.DEFAULT_TYPE):
        if os.path.exists(f"{m}_data.json"): os.remove(f"{m}_data.json")
        await u.message.reply_text("🔄 မူလဂဏန်းများ ပြန်ထည့်ပြီးပါပြီ။ /show နှိပ်ကြည့်ပါ။")

    async def cmd_show(u: Update, c: ContextTypes.DEFAULT_TYPE):
        await send_all(u, False)

    app.add_handler(CommandHandler("show", cmd_show))
    app.add_handler(CommandHandler("date", cmd_date))
    app.add_handler(CommandHandler("clear", cmd_clear))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_msg))
    return app

async def main():
    apps = []
    for tok, m in [(EGYPT_BOT_TOKEN, "egypt"), (LONDON_BOT_TOKEN, "london")]:
        if tok and "ထည့်ပါ" not in tok:
            a = build_app(tok, m); await a.initialize(); await a.start(); await a.updater.start_polling(); apps.append(a)
    await asyncio.Event().wait()

if __name__ == "__main__":
    threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), KeepAlive).serve_forever(), daemon=True).start()
    asyncio.run(main())
