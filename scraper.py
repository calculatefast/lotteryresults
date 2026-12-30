import json
import re
from datetime import datetime
import requests
from bs4 import BeautifulSoup
from srilanka_lottery import scrape_dlb_latest_results

with open("results.json", "r", encoding="utf-8") as f:
    data = json.load(f)

existing_keys = {(r.get("lottery"), str(r.get("draw"))) for r in data.get("results", [])}
new_results = []

# --- DLB ලොතරැයි ---
dlb_games = ["Ada Kotipathi", "Shanida", "Lagna Wasana"]
for game in dlb_games:
    try:
        dlb = scrape_dlb_latest_results(game, limit=10)
        if dlb and isinstance(dlb, dict):
            for r in dlb.get("DLB_Results", []):
                draw = str(r.get("draw"))
                key = (f"DLB - {game}", draw)
                if key not in existing_keys:
                    new_results.append({
                        "lottery": f"DLB - {game}",
                        "draw": draw,
                        "date": r.get("date"),
                        "numbers": r.get("numbers"),
                        "letter": r.get("letter", ""),
                        "super_ball": "",
                        "super_letter": ""
                    })
                    existing_keys.add(key)
    except Exception as e:
        print(f"DLB {game} failed:", e)

# --- NLB ලොතරැයි (nlb.lk වෙතින්) ---
headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 10)"}
try:
    res = requests.get("https://www.nlb.lk/", headers=headers, timeout=20)
    res.encoding = "utf-8"
    soup = BeautifulSoup(res.text, "html.parser")

    rows = soup.select(".result-row, .lottery-row, .latest-result, tr")

    for row in rows:
        text = row.get_text(" ", strip=True)
        if not text:
            continue

        name_match = re.search(
            r"(Govisetha|Mega Power|Dhana Nidhanaya|Handahana|Ada Sampatha|Suba-dawasak|Mahajana Sampatha|Super Ball)",
            text, re.IGNORECASE
        )
        if not name_match:
            continue
        lottery = name_match.group(1).title()

        draw_match = re.search(r"\b(\d{4})\b", text)
        draw = draw_match.group(1) if draw_match else ""

        nums = re.findall(r"\b(\d{1,2})\b", text)
        nums = [n for n in nums if n != draw]
        nums = list(dict.fromkeys(nums))[:5]

        letter_match = re.search(r"\b([A-Z])\b", text)
        letter = letter_match.group(1) if letter_match else ""

        super_ball = ""
        if lottery == "Mega Power":
            red_match = re.search(r"[A-Z]\s*(\d{1,2})", text)
            if red_match:
                super_ball = red_match.group(1)

        key = (f"NLB - {lottery}", draw)
        if key not in existing_keys and nums:
            new_results.append({
                "lottery": f"NLB - {lottery}",
                "draw": draw,
                "date": datetime.now().strftime("%Y-%m-%d"),
                "numbers": nums,
                "letter": letter,
                "super_ball": super_ball,
                "super_letter": ""
            })
            existing_keys.add(key)

except Exception as e:
    print("NLB scrape failed:", e)

if new_results:
    data["results"] = new_results + data.get("results", [])
    data["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Added {len(new_results)} new results")
else:
    print("No new results")
