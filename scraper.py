import json
from datetime import datetime
from srilanka_lottery import scrape_nlb_latest_results, scrape_dlb_latest_results

with open("results.json", "r", encoding="utf-8") as f:
    data = json.load(f)

existing_keys = {(r.get("lottery"), r.get("draw")) for r in data.get("results", [])}
new_results = []

# --- NLB ලොතරැයි ---
nlb_games = ["mega-power", "mahajana-sampatha", "govisetha", "dhana-nidhanaya", "super-ball"]
for game in nlb_games:
    try:
        nlb = scrape_nlb_latest_results(game, limit=3)
        for r in nlb.get("NLB_Results", []):
            draw = r.get("draw")
            key = ("NLB - " + game.title(), draw)
            if key not in existing_keys:
                new_results.append({
                    "lottery": "NLB - " + game.title(),
                    "draw": draw,
                    "date": r.get("date"),
                    "numbers": r.get("numbers"),
                    "letter": r.get("letter", "")
                })
                existing_keys.add(key)
    except Exception as e:
        print(f"NLB {game} scrape failed:", e)

# --- DLB ලොතරැයි ---
dlb_games = ["Ada Kotipathi", "Shanida", "Lagna Wasana", "Jaya"]
for game in dlb_games:
    try:
        dlb = scrape_dlb_latest_results(game, limit=3)
        for r in dlb.get("DLB_Results", []):
            draw = r.get("draw")
            key = ("DLB - " + game, draw)
            if key not in existing_keys:
                new_results.append({
                    "lottery": "DLB - " + game,
                    "draw": draw,
                    "date": r.get("date"),
                    "numbers": r.get("numbers"),
                    "letter": r.get("letter", "")
                })
                existing_keys.add(key)
    except Exception as e:
        print(f"DLB {game} scrape failed:", e)

if new_results:
    data["results"] = new_results + data.get("results", [])
    data["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Added {len(new_results)} new results")
else:
    print("No new results")
