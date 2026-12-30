import json
from datetime import datetime
from srilanka_lottery import scrape_nlb_latest_results, scrape_dlb_latest_results

# පවතින දත්ත කියවන්න
with open("results.json", "r", encoding="utf-8") as f:
    data = json.load(f)

existing_keys = {(r["lottery"], r["draw"]) for r in data["results"]}

new_results = []

# NLB නවතම ප්‍රතිඵල ලබා ගන්න (ලොතරැයි නම ඔබේ අවශ්‍යතාවය අනුව වෙනස් කරන්න)
try:
    nlb = scrape_nlb_latest_results("mega-power", limit=5)
    for r in nlb.get("NLB_Results", []):
        key = ("NLB", r.get("draw"))
        if key not in existing_keys:
            new_results.append({
                "lottery": "NLB",
                "draw": r.get("draw"),
                "date": r.get("date"),
                "numbers": r.get("numbers"),
                "letter": r.get("letter", "")
            })
except Exception as e:
    print("NLB scrape failed:", e)

# DLB නවතම ප්‍රතිඵල ලබා ගන්න
try:
    dlb = scrape_dlb_latest_results("Ada Kotipathi", limit=5)
    for r in dlb.get("DLB_Results", []):
        key = ("DLB", r.get("draw"))
        if key not in existing_keys:
            new_results.append({
                "lottery": "DLB",
                "draw": r.get("draw"),
                "date": r.get("date"),
                "numbers": r.get("numbers"),
                "letter": r.get("letter", "")
            })
except Exception as e:
    print("DLB scrape failed:", e)

# නව දත්ත ආරම්භයට එකතු කරන්න (නවතම ප්‍රතිඵල ඉදිරියෙන්ම)
if new_results:
    data["results"] = new_results + data["results"]
    data["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Added {len(new_results)} new results")
else:
    print("No new results")
