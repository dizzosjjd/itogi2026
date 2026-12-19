import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

STOP = set("и в во не на я мы вы он она оно они это как что а но да к с по за от до из у о".split())

def analyze_export(data):
    chats = data.get("chats", {}).get("list", [])
    total = 0
    by_month = Counter()
    by_weekday = Counter()
    by_chat = Counter()
    words = Counter()
    active_days = set()

    for chat in chats:
        title = chat.get("name", "Без названия")
        for msg in chat.get("messages", []):
            if msg.get("type") != "message":
                continue
            date = msg.get("date")
            if not date:
                continue
            try:
                dt = datetime.fromisoformat(date.replace("Z", "+00:00"))
            except (ValueError, TypeError):
                continue
            if dt.year != 2026:
                continue
            text = msg.get("text", "")
            if isinstance(text, list):
                text = "".join(str(x.get("text", "")) if isinstance(x, dict) else str(x) for x in text)
            if not isinstance(text, str) or not text.strip():
                continue
            total += 1
            by_month[dt.strftime("%B")] += 1
            by_weekday[dt.strftime("%A")] += 1
            by_chat[title] += 1
            active_days.add(dt.date().isoformat())
            for word in re.findall(r"[а-яёa-z]{3,}", text.lower()):
                if word not in STOP:
                    words[word] += 1

    return {
        "year": 2026,
        "total_messages": total,
        "active_days": len(active_days),
        "top_chats": by_chat.most_common(5),
        "top_words": words.most_common(10),
        "busiest_month": by_month.most_common(1)[0][0] if by_month else "—",
        "busiest_weekday": by_weekday.most_common(1)[0][0] if by_weekday else "—",
        "month_counts": dict(by_month),
    }

def analyze_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return analyze_export(json.load(f))
