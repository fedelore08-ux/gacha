import json, time, urllib.request
from datetime import datetime
FONTI = {
 "Honkai: Star Rail": "https://raw.githubusercontent.com/maxvfk/game-calendar/main/data/reviewed/hsr.json",
 "Endfield": "https://raw.githubusercontent.com/maxvfk/game-calendar/main/data/reviewed/endfield.json",
 "FGO NA": "https://api.atlasacademy.io/export/NA/basic_event.json",
 "Arknights": "https://raw.githubusercontent.com/ArknightsAssets/ArknightsGamedata/master/en/gamedata/excel/activity_table.json",
}
try: vecchi = json.load(open("eventi.json", encoding="utf-8"))
except Exception: vecchi = []
ora, eventi = time.time(), []
for gioco, url in FONTI.items():
    try:
        d = json.load(urllib.request.urlopen(url, timeout=60))
        if gioco in ("Honkai: Star Rail", "Endfield"):
            def t(x): return datetime.fromisoformat(x.replace("Z", "+00:00")).timestamp()
            righe = [(e["title"], t((e.get("regionEnds") or {}).get("europe") or e["endsAt"]),
                      t(e.get("startsAt") or e["endsAt"])) for e in d["events"] if e.get("endsAt")]
            print(gioco, "dati controllati il", d.get("reviewedAt"))
        elif gioco == "FGO NA":
            righe = [(e["name"], e["endedAt"], e["startedAt"]) for e in d]
        else:
            righe = [(e["name"], e["endTime"], e["startTime"]) for e in d["basicInfo"].values()]
        # solo eventi iniziati o imminenti, senza quelli permanenti
        nuovi = [{"gioco": gioco, "nome": n, "fine": f} for n, f, i in righe
                 if ora < f < ora + 90*86400 and i < ora + 14*86400]
        print(gioco, len(nuovi), "eventi")
    except Exception as err:
        print("ERRORE", gioco, err)
        nuovi = [e for e in vecchi if e["gioco"] == gioco]
    eventi += nuovi
json.dump(eventi, open("eventi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
