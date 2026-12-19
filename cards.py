from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

def make_card(stats):
    image = Image.new("RGB", (1080, 1350), "#17152f")
    draw = ImageDraw.Draw(image)
    try:
        title_font = ImageFont.truetype("DejaVuSans-Bold.ttf", 72)
        body_font = ImageFont.truetype("DejaVuSans.ttf", 42)
    except OSError:
        title_font = body_font = ImageFont.load_default()
    draw.text((70, 90), "ТВОЙ 2026", font=title_font, fill="#ffffff")
    draw.text((70, 300), f'{stats["total_messages"]:,} сообщений', font=body_font, fill="#ffcf70")
    draw.text((70, 410), f'Активных дней: {stats["active_days"]}', font=body_font, fill="#ffffff")
    draw.text((70, 520), f'Главный месяц: {stats["busiest_month"]}', font=body_font, fill="#ffffff")
    draw.text((70, 630), f'День недели: {stats["busiest_weekday"]}', font=body_font, fill="#ffffff")
    draw.text((70, 1190), "ИТОГИ ГОДА", font=body_font, fill="#b9a7ff")
    out = BytesIO()
    image.save(out, format="PNG")
    out.seek(0)
    return out
