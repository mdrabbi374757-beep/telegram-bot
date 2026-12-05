import asyncio
from http.server import BaseHTTPRequestHandler, HTTPServer
import io
import os
import threading
from PIL import Image, ImageDraw, ImageFont
from telethon import TelegramClient, events
from telethon.sessions import StringSession


# Render Web Port Health Check
class HealthCheck(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"OK")

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        return


def run_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthCheck)
    server.serve_forever()


threading.Thread(target=run_server, daemon=True).start()

API_ID = int(os.environ.get("API_ID", 0))
API_HASH = os.environ.get("API_HASH", "")
SOURCE_CHAT = int(os.environ.get("SOURCE_CHAT", 0))
TARGET_CHAT = int(os.environ.get("TARGET_CHAT", 0))
SESSION_STRING = os.environ.get("SESSION_STRING", "").strip().strip('"').strip("'")

BRAND_LOGO_TEXT = "𝐇𝐍𝐑 𝐑𝐀𝐁𝐁𝐈"

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)


def clean_and_brand_text(raw_text: str) -> str:
    if not raw_text:
        return ""

    text = raw_text

    replacements = [
        ("TBM ADVANCE PRO", "HNR RABBI AI BOT PRO"),
        ("TBM ADVANCE BOT", "HNR RABBI AI BOT"),
        ("TBM ADVANCE", "HNR RABBI AI BOT"),
        ("QUOTEX BOT SIGNAL", "HNR RABBI AI BOT"),
        ("VIP AI ADVANCE PRO", "HNR RABBI AI BOT PRO"),
        ("VIP AI", "HNR RABBI AI BOT"),
        ("TBM", "HNR RABBI AI BOT"),
    ]

    for old, new in replacements:
        text = text.replace(old, new)

    while "HNR RABBI AI BOT AI BOT" in text:
        text = text.replace("HNR RABBI AI BOT AI BOT", "HNR RABBI AI BOT")

    lines = [
        line for line in text.splitlines()
        if "t.me/" not in line.lower() and "@tbm" not in line.lower()
    ]
    cleaned = "\n".join(lines).strip()

    footer = "\n\n🤖 Powered by HNR RABBI AI BOT"
    if "HNR RABBI AI BOT" not in cleaned:
        return f"🤖 HNR RABBI AI BOT\n\n{cleaned}{footer}"

    return f"{cleaned}{footer}"


def add_logo_to_image(image_bytes: bytes) -> io.BytesIO:
  """চার্টের ওপর-বাম কোণার লোগো ঢেকে দিয়ে 𝐇𝐍𝐑 𝐑𝐀𝐁𝐁𝐈 বসায়"""
  with Image.open(io.BytesIO(image_bytes)) as img:
    img = img.convert("RGB")
    width, height = img.size

    # ওপরের বাম কোণায় 'TBM ADVANCE PRO' লোগো ঢেকে দেওয়ার এরিয়া
    x1 = int(width * 0.02)
    y1 = int(height * 0.01)
    x2 = int(width * 0.25)
    y2 = int(height * 0.07)

    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=(15, 23, 42))

    font = ImageFont.load_default()
    text_bbox = draw.textbbox((0, 0), BRAND_LOGO_TEXT, font=font)
    text_w = text_bbox[2] - text_bbox[0]
    text_h = text_bbox[3] - text_bbox[1]

    tx = x1 + max(4, ((x2 - x1) - text_w) // 2)
    ty = y1 + max(2, ((y2 - y1) - text_h) // 2)

    draw.text((tx, ty), BRAND_LOGO_TEXT, fill=(255, 215, 0), font=font)

    output = io.BytesIO()
    output.name = "chart_signal.jpg"
    img.save(output, format="JPEG", quality=90)
    output.seek(0)
    return output

        x1 = 0
        y1 = int(height * 0.08)
        x2 = int(width * 0.44)
        y2 = int(height * 0.27)

        draw = ImageDraw.Draw(img)
        draw.rectangle([x1, y1, x2, y2], fill=(15, 23, 42))

        font = ImageFont.load_default()
        text_bbox = draw.textbbox((0, 0), BRAND_LOGO_TEXT, font=font)
        text_w = text_bbox[2] - text_bbox[0]
        text_h = text_bbox[3] - text_bbox[1]

        tx = x1 + max(8, ((x2 - x1) - text_w) // 2)
        ty = y1 + max(6, ((y2 - y1) - text_h) // 2)

        draw.text((tx, ty), BRAND_LOGO_TEXT, fill=(255, 215, 0), font=font)

        output = io.BytesIO()
        output.name = "chart_signal.jpg"
        img.save(output, format="JPEG", quality=90)
        output.seek(0)
        return output


@client.on(events.NewMessage(chats=SOURCE_CHAT))
async def handler(event):
    updated_text = clean_and_brand_text(event.raw_text or "")

    if event.photo:
        raw_photo = await event.download_media(file=bytes)
        try:
            branded_photo = add_logo_to_image(raw_photo)
            await client.send_file(
                TARGET_CHAT,
                file=branded_photo,
                caption=updated_text if updated_text else None,
            )
        except Exception as e:
            print(f"Image branding failed, sending original media: {e}")
            await client.send_message(
                TARGET_CHAT,
                message=updated_text if updated_text else None,
                file=event.media,
            )
    else:
        await client.send_message(
            TARGET_CHAT,
            message=updated_text if updated_text else None,
            file=event.media if event.media else None,
        )

    print("Forwarded message with updated text and 𝐇𝐍𝐑 𝐑𝐀𝐁𝐁𝐈 logo!")


async def main():
    await client.start()
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
