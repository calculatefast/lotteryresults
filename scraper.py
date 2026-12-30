import json
from datetime import datetime
import requests
from srilanka_lottery import scrape_nlb_latest_results, scrape_dlb_latest_results

with open("results.json", "r", encoding="utf-8") as f:
    data = json.load(f)

existing_keys = {(r.get("lottery"), str(r.get("draw"))) for r in data.get("results", [])}
new_results = []

session = requests.Session()

# --- DLB ලොතරැයි සියල්ල ---
dlb_games = [
    "Ada Kotipathi", "Shanida", "Lagna Wasana", "Jaya", 
    "Dhana Nidhanaya", "Govisetha", "Mahajana Sampatha"
]
for game in dlb_games:
    try:
        dlb = scrape_dlb_latest_results(game, limit=10)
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
                    "super_ball": r.get("super_ball", ""),
                    "super_letter": r.get("super_letter", "")
                })
                existing_keys.add(key)
    except Exception as e:
        print(f"DLB {game} failed:", e)

# --- NLB ලොතරැයි සියල්ල ---
nlb_games = [
    "mega-power", "mahajana-sampatha", "govisetha", 
    "dhana-nidhanaya", "super-ball", "handahana",
    "suba-sampatha", "jayoda", "sasiri", "lucky-7",
    "mega-power-super", "mahajana-sampatha-super"
]
for game in nlb_games:
    try:
        # මෙතන session එක පළමු argument එක විදියට දෙනවා
        nlb = scrape_nlb_latest_results(session, game, limit=10)
        for r in nlb.get("NLB_Results", []):
            draw = str(r.get("draw"))
            key = (f"NLB - {game.title()}", draw)
            if key not in existing_keys:
                new_results.append({
                    "lottery": f"NLB - {game.title()}",
                    "draw": draw,
                    "date": r.get("date"),
                    "numbers": r.get("numbers"),
                    "letter": r.get("letter", ""),
                    "super_ball": r.get("super_ball", ""),
                    "super_letter": r.get("super_letter", "")
                })
                existing_keys.add(key)
    except Exception as e:
        print(f"NLB {game} failed:", e)

if new_results:
    data["results"] = new_results + data.get("results", [])
    data["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Added {len(new_results)} new results")
else:
    print("No new results")
