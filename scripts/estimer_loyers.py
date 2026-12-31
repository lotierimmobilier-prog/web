# -*- coding: utf-8 -*-
"""Estime le loyer des appartements à vendre sans loyer connu, par commune, d'après des loyers de référence.
Sources : (1) les appartements loués dans data/annonces.json ; (2) les lignes de data/loyers-references.csv
(commune;type;surface_m2;loyer_mensuel;charges;source). Une commune n'est estimée qu'avec au moins 5 références.
Écrit dans data/loyers-annonces.json les entrées de nature « estimé » (celles saisies à la main ne sont jamais écrasées).
Usage : python3 scripts/estimer_loyers.py [--ecrire]"""
import csv, json, os, re, sys, statistics as st
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_REF = 5

def charger():
    d = json.load(open(f"{R}/data/annonces.json", encoding="utf-8"))["annonces"]
    L = list(d.values()) if isinstance(d, dict) else d
    refs = {}
    for a in L:
        t = (a["titre"] + " " + re.sub(r"<[^>]+>", " ", a.get("description_html", ""))[:400]).lower()
        if a["type"] == "location" and "appartement" in t and not re.search(r"bureaux|local commercial", a["titre"].lower()) and a.get("surface") and a.get("prix"):
            refs.setdefault(a["ville"], []).append((a["surface"], a["prix"], "annonce"))
    p = f"{R}/data/loyers-references.csv"
    if os.path.exists(p):
        for r in csv.DictReader(open(p, encoding="utf-8"), delimiter=";"):
            if r["type"].strip().lower() == "appartement" and r["surface_m2"] and r["loyer_mensuel"]:
                refs.setdefault(r["commune"].strip(), []).append((float(r["surface_m2"].replace(",", ".")), float(r["loyer_mensuel"].replace(",", ".")), "csv"))
    return L, refs

def modele(points):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    b, a = st.linear_regression(xs, ys)
    sd = (sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys)) / max(1, len(xs) - 2)) ** 0.5
    return a, b, sd

def main():
    L, refs = charger()
    f = f"{R}/data/loyers-annonces.json"
    j = json.load(open(f, encoding="utf-8")); ann = j["annonces"]
    for k in [k for k, v in ann.items() if v.get("nature") == "estimé"]: del ann[k]
    for a in L:
        if a["type"] != "vente" or a["id"] in ann or "appartement" not in a["titre"].lower() or not a.get("surface") or not a.get("prix"): continue
        pts = refs.get(a["ville"], [])
        if len(pts) < MIN_REF: continue
        c, b, sd = modele([(p[0], p[1]) for p in pts])
        loyer = int(round((c + b * a["surface"]) / 10.0) * 10)
        sm = min(p[0] for p in pts), max(p[0] for p in pts)
        if not (sm[0] * 0.8 <= a["surface"] <= sm[1] * 1.2): continue   # pas d'extrapolation hors des surfaces connues
        pm = int(round(sd / 5.0) * 5)
        ann[a["id"]] = {"loyer_mensuel": loyer, "nature": "estimé", "taxe_fonciere": 0, "charges": 0,
            "note": f"Loyer estimé par LOTIER à environ {loyer} € par mois (à plus ou moins {pm} € près), d'après {len(pts)} appartements loués à {a['ville']} (surfaces de {sm[0]:g} à {sm[1]:g} m²".replace(".", ",") + f", loyers de {int(min(p[1] for p in pts))} à {int(max(p[1] for p in pts))} €, le plus souvent charges comprises). C'est une estimation, pas un loyer perçu. La taxe foncière et les éventuelles charges de copropriété ne sont pas comptées : renseignez-les pour affiner."}
        print(f"{a['ville']:12} {a['surface']:6.1f} m² -> {loyer} €  ({loyer*12/a['prix']*100:.1f} % brut)  {a['id'][:50]}")
    if "--ecrire" in sys.argv:
        json.dump(j, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("data/loyers-annonces.json mis à jour.")

main()
