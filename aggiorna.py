import json, re, time, urllib.request
from datetime import datetime
FONTI = {
 "Honkai: Star Rail": "https://raw.githubusercontent.com/maxvfk/game-calendar/main/data/reviewed/hsr.json",
 "Endfield": "https://endfieldtools.dev/events/",
 "FGO NA": "https://api.atlasacademy.io/export/NA/basic_event.json",
 "Arknights": "https://raw.githubusercontent.com/ArknightsAssets/ArknightsGamedata/master/en/gamedata/excel/activity_table.json",
}
def data(x):
    return datetime.fromisoformat(x.replace("Z", "+00:00")).timestamp()

def endfield(pagina):
    # dati interni della pagina: orari UTC in ordine [Asia, Europa/America]
    testo = "".join(json.loads('"' + x + '"') for x in
                    re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', pagina, re.S))
    nomi = {k: json.loads(v) for k, v in re.findall(r'"(-?\d{10,})":("(?:[^"\\]|\\.)*")', testo)}
    righe, dec = {}, json.JSONDecoder()
    for m in re.finditer(r'\{"', testo):
        try:
            o = dec.raw_decode(testo, m.start())[0]
            nome, t = nomi[o["nameI18nId"]], o["time"]
            if o.get("personal"): continue
            fine = data(t["end"][1])
            inizio = data(t["start"][1]) if t.get("start") else 0
        except (ValueError, KeyError, TypeError, IndexError):
            continue
        righe[(nome, fine)] = (nome, fine, inizio)
    if not righe: raise ValueError("pagina cambiata: nessun evento letto")
    return list(righe.values())

try: vecchi = json.load(open("eventi.json", encoding="utf-8"))
except Exception: vecchi = []
ora, eventi = time.time(), []
for gioco, url in FONTI.items():
    try:
        richiesta = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (tracker personale)"})
        risposta = urllib.request.urlopen(richiesta, timeout=60).read().decode("utf-8")
        d = None if gioco == "Endfield" else json.loads(risposta)
        if gioco == "Endfield":
            righe = endfield(risposta)
        elif gioco == "Honkai: Star Rail":
            t = data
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
