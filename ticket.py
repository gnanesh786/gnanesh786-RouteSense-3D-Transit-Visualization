"""A clearly marked demo ticket (PNG) with a QR code of the trip."""
import io

import qrcode
from PIL import Image, ImageDraw, ImageFont


def build(start, goal, info):
    img = Image.new("RGB", (700, 420), "white")
    d = ImageDraw.Draw(img)

    def text(y, value, size=22, color="#222"):
        d.text((30, y), value, font=ImageFont.load_default(size), fill=color)

    d.rectangle((0, 0, 700, 70), fill="#c62828")
    text(18, "RouteSense  |  DEMO TICKET", 30, "white")
    text(95, f"From: {start}", 26)
    text(135, f"To: {goal}", 26)
    text(190, f"Buses: {info['Buses']}")
    text(225, f"Distance: {info['Distance (km)']} km")
    text(260, f"Est. time: {info['Time (min)']} min")
    text(295, f"Demo fare: Rs {info['Fare (Rs)']:.0f}")
    text(375, "Student project. NOT VALID FOR TRAVEL.", 22, "#c62828")
    qr = qrcode.make(f"DEMO - not valid for travel | {start} to {goal} | buses {info['Buses']}")
    img.paste(qr.get_image().convert("RGB").resize((220, 220)), (450, 100))
    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()
