import json
import os
import tempfile
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from app.analyzer import analyze_export
from app.cards import make_card

app = FastAPI(title="Итоги 2026 года")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <html><head><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Итоги 2026</title></head>
    <body style="font-family:Arial;background:#17152f;color:white;padding:28px">
    <h1>Итоги 2026 года</h1>
    <p>Загрузи JSON-экспорт Telegram Desktop, чтобы получить свою статистику.</p>
    <form action="/analyze" method="post" enctype="multipart/form-data">
    <input type="file" name="file" accept=".json,application/json" required>
    <button type="submit">Посчитать итоги</button></form>
    <p style="opacity:.7">Файл обрабатывается для создания статистики. Не загружай чужие переписки без согласия.</p>
    </body></html>
    """

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".json"):
        raise HTTPException(400, "Нужен JSON-файл экспорта Telegram")
    raw = await file.read()
    if len(raw) > 20 * 1024 * 1024:
        raise HTTPException(413, "Файл больше 20 МБ")
    try:
        data = json.loads(raw.decode("utf-8"))
        stats = analyze_export(data)
    except Exception as exc:
        raise HTTPException(400, f"Не удалось прочитать экспорт: {exc}")
    return JSONResponse(stats)

@app.post("/card")
async def card(file: UploadFile = File(...)):
    raw = await file.read()
    try:
        stats = analyze_export(json.loads(raw.decode("utf-8")))
    except Exception:
        raise HTTPException(400, "Не удалось прочитать JSON")
    return StreamingResponse(make_card(stats), media_type="image/png")
