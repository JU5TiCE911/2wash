"""Находит координаты моек по адресам (OpenStreetMap Nominatim) и пишет washes.geo.json.
Запускается в GitHub Actions: Actions → Geocode washes → Run workflow."""
import json, time, urllib.parse, urllib.request

UA = "2wash-geocoder/1.0 (github.com/JU5TiCE911/2wash)"
VIEWBOX = "71.20,51.30,71.75,50.98"  # Астана: запад, север, восток, юг

def search(q):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": q, "format": "json", "limit": 1, "countrycodes": "kz", "viewbox": VIEWBOX, "bounded": 1, "accept-language": "ru"})
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        res = json.load(r)
    time.sleep(1.2)  # правило Nominatim: не чаще 1 запроса в секунду
    return [float(res[0]["lat"]), float(res[0]["lon"])] if res else None

washes = json.load(open("washes.addr.json", encoding="utf-8"))
out, missed = {}, []
for w in washes:
    addr = w["addr"]
    street = addr.split(",")[0]
    queries = [f"{addr}, Астана", addr.replace("ул. ", "улица ").replace("пр. ", "проспект ") + ", Астана"] + w.get("alt", []) + [f"{street}, Астана"]
    for q in queries:
        p = search(q)
        if p:
            out[w["id"]] = p
            print("OK  ", w["id"], q, p)
            break
    else:
        missed.append(w["id"])
        print("MISS", w["id"], addr)
json.dump(out, open("washes.geo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("found", len(out), "missed", missed)
