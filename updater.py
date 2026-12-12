#!/usr/bin/env python3
"""Descarga las ofertas de juegos PS5 de PlayStation Store Nicaragua y genera data.json.
Uso: python3 updater.py [data_anterior.json] [salida.json]
Si hay ofertas nuevas y existe la variable NTFY_TOPIC, manda una notificación con ntfy.sh.
Marca como nuevas las ofertas que no estaban ayer (o cuyo precio bajó)."""
import json, os, sys, time, urllib.parse, urllib.request, datetime

LOCALE = "es-ni"
ALL_DEALS = "3f772501-f6f8-49b7-abac-874a88ca4897"  # cat.gma.AllDeals
HASH = "4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"
KINDS = ["FULL_GAME", "GAME_BUNDLE", "PREMIUM_EDITION"]
API = "https://web.np.playstation.com/api/graphql/v1/op"
SIZE = 100

def page(offset):
    v = {"id": ALL_DEALS, "pageArgs": {"size": SIZE, "offset": offset}, "sortBy": None,
         "filterBy": ["targetPlatforms:PS5"],
         "facetOptions": []}
    q = urllib.parse.urlencode({"operationName": "categoryGridRetrieve", "variables": json.dumps(v),
         "extensions": json.dumps({"persistedQuery": {"version": 1, "sha256Hash": HASH}})})
    req = urllib.request.Request(API + "?" + q, headers={"x-psn-store-locale-override": "es-NI",
         "content-type": "application/json", "User-Agent": "Mozilla/5.0"})
    for i in range(4):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)["data"]["categoryGridRetrieve"]
        except Exception as e:
            if i == 3: raise
            time.sleep(3 * (i + 1))

def num(s):
    try: return float("".join(c for c in (s or "") if c.isdigit() or c == "."))
    except ValueError: return None

def main():
    prev_path = sys.argv[1] if len(sys.argv) > 1 else None
    out = sys.argv[2] if len(sys.argv) > 2 else "data.json"
    prev, meta = {}, {}
    if prev_path:
        try:
            meta = json.load(open(prev_path)); prev = {d["id"]: d for d in meta["deals"]}
        except Exception as e: print("sin datos anteriores:", e, file=sys.stderr)
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-6))).date().isoformat()
    deals, offset, total = {}, 0, None
    while True:
        g = page(offset)
        total = g["pageInfo"]["totalCount"]
        for p in g["products"] or []:
            pr = p.get("price") or {}
            if not pr.get("discountText") or pr.get("isFree") or p["id"] in deals: continue
            if p.get("storeDisplayClassification") not in KINDS: continue  # solo juegos, no complementos
            if pr.get("isTiedToSubscription"): continue  # descuentos solo con PS Plus aparte
            sale = num(pr.get("discountedPrice")); base = num(pr.get("basePrice"))
            d = {"id": p["id"], "name": p["name"], "kind": p.get("localizedStoreDisplayClassification") or "",
                 "platforms": p.get("platforms") or [], "base": pr.get("basePrice"), "sale": pr.get("discountedPrice"),
                 "baseN": base, "saleN": sale, "off": abs(int(num(pr.get("discountText")) or 0)),
                 "img": next((m["url"] for m in p.get("media") or [] if m.get("role") == "MASTER" and m.get("type") == "IMAGE"), "")}
            old = prev.get(p["id"])
            d["since"] = old["since"] if old and old.get("saleN") is not None and sale is not None and sale >= old["saleN"] else today
            deals[p["id"]] = d
        offset += SIZE
        if g["pageInfo"]["isLast"] or offset >= total: break
        time.sleep(0.5)
    if not deals: sys.exit("No se obtuvo ninguna oferta; no se publica nada.")
    lst = sorted(deals.values(), key=lambda d: (d["since"] != today, -d["off"], d["name"]))
    new = [d for d in lst if d["since"] == today]
    first_run = not prev or (meta.get("firstRun") and meta.get("updated") == today)
    json.dump({"updated": today, "locale": LOCALE, "currency": "C$", "firstRun": first_run,
               "newCount": 0 if first_run else len(new), "deals": lst}, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
    topic = os.environ.get("NTFY_TOPIC")
    if topic and new and not first_run:
        lines = [f'{d["name"]} – {d["sale"]} (-{d["off"]}%)' for d in new[:8]]
        if len(new) > 8: lines.append(f"…y {len(new) - 8} más")
        body = json.dumps({"topic": topic, "title": f"{len(new)} ofertas nuevas de PS5", "tags": ["video_game"],
                           "message": "\n".join(lines), "click": os.environ.get("APP_URL", "")}).encode()
        try:
            urllib.request.urlopen(urllib.request.Request("https://ntfy.sh", data=body,
                headers={"Content-Type": "application/json"}), timeout=30)
        except Exception as e: print("no se pudo notificar:", e, file=sys.stderr)
    print(json.dumps({"total": len(lst), "new": 0 if first_run else len(new),
        "top_new": [f'{d["name"]} {d["sale"]} (-{d["off"]}%)' for d in (new if not first_run else [])[:10]]}, ensure_ascii=False, indent=1))

main()
