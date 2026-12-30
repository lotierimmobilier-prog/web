#!/usr/bin/env python3
"""Contrôle de cohérence des annonces (data/annonces.json), à lancer chaque semaine.

Il ne modifie rien : il lit les annonces issues de l'export Hektor et signale, par agent, ce qui
mérite une vérification dans Hektor. Sortie : un rapport lisible (par défaut) ou du JSON (--json).

Règles contrôlées
  1. Dépôt de garantie des locations : 1 mois de loyer hors charges pour un logement vide, 2 mois
     au plus pour un meublé, 3 mois au plus pour un local professionnel ou commercial ; dépôt absent
     ou loyer hors charges non calculable (charges non précisées).
  2. Surface : la surface de la fiche doit apparaître dans le texte de l'annonce.
  3. Titre : pas de « vendu » / « sous compromis » dans le titre d'une annonce en ligne, pas de « à louer »
     sur une vente (ni de « à vendre » sur une location).
  4. Mentions légales tronquées (ex. « Enregistré à de Carcassonne »).
  5. Prix hors norme (vente sous 5 000 €, location au-dessus de 5 000 €/mois).
  6. Photos : au moins 3 par annonce.
  7. Diagnostic de performance énergétique absent pour un logement.
  8. Honoraires locataire et état des lieux absents sur une location de logement.
  9. Prix écrit dans le texte (« proposé au prix de 263 000 EUR ») différent du prix de la fiche.
 10. Classe énergie incohérente : lettre qui ne correspond pas à la consommation, ou meilleure que la classe
     climat (depuis le 1er juillet 2021, la classe d'un logement est la moins bonne des deux).
 11. Date passée : disponibilité d'une location ou livraison d'un bien neuf déjà dépassée.

Cas acceptés : data/controle-exceptions.json liste les écarts jugés normaux (annonce + code de la règle :
depot, surface, titre, mention, prix, photos, dpe, honoraires, prix_texte, classe, date + motif). Ils ne sont plus signalés. Un agent
explique la raison dans sa tâche Collab ; l'administrateur l'ajoute au fichier, ou le retire pour rétablir le rappel.

Usage : python3 scripts/controle_annonces.py [--json] [--agent PRENOM]
"""
import argparse
import datetime
import html
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DONNEES = RACINE / "data" / "annonces.json"
EXCEPTIONS = RACINE / "data" / "controle-exceptions.json"
SITE = "https://lotier.immo/annonces/"
LOCAUX = {"Local", "Boutique", "Bureaux", "Parking/box", "Terrain", "Immeuble"}
SANS_DPE = {"Terrain", "Parking/box", "Local", "Boutique", "Bureaux", "Immeuble"}


def nombre(texte):
    m = re.search(r"\d[\d   ]*(?:[.,]\d+)?", texte or "")
    if not m:
        return None
    return float(re.sub(r"[   ]", "", m.group(0)).replace(",", "."))


def euros(v):
    return f"{v:,.0f} €".replace(",", " ")


def texte_brut(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()


def fiche(a):
    f = {}
    for b in a.get("blocs") or []:
        for ligne in b.get("lignes") or []:
            f[ligne[0]] = ligne[1]
    return f


MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
SEUILS_ENERGIE = [("A", 70), ("B", 110), ("C", 180), ("D", 250), ("E", 330), ("F", 420)]      # kWh/m²/an d'énergie primaire (bornes hautes, exclues)


def lettre_energie(valeur):
    return next((l for l, haut in SEUILS_ENERGIE if valeur < haut), "G")


def date_passee(texte):
    """(expression, date) si le texte donne une disponibilité ou une livraison déjà dépassée, sinon None."""
    auj = datetime.date.today()
    m = re.search(r"disponib(?:le|ilité)[\s:a-zàè]{0,20}?(\d{1,2})(?:er)?\s+(" + "|".join(MOIS) + r")\s+(\d{4})", texte, re.I)
    if m:
        d = datetime.date(int(m.group(3)), MOIS.index(m.group(2).lower()) + 1, int(m.group(1)))
        return (m.group(0), d) if d < auj else None
    m = re.search(r"livraison[^.!?]{0,30}?\b(" + "|".join(MOIS) + r")\s+(\d{4})", texte, re.I)
    if m and (int(m.group(2)), MOIS.index(m.group(1).lower()) + 1) < (auj.year, auj.month):
        return m.group(0), datetime.date(int(m.group(2)), MOIS.index(m.group(1).lower()) + 1, 1)
    return None


ANNEXES = "jardins?|terrasses?|terrain|parcelle|garages?|cour|patio|balcon|cave|box|dépendances?|pièce de vie|séjour|salon|cuisine|chambres?"


def controler(a):
    """Renvoie la liste des remarques (code de la règle, titre court, détail) d'une annonce."""
    r = []
    f = fiche(a)
    texte = texte_brut(a.get("description_html"))
    titre = a.get("titre") or ""
    mp = " ".join(a.get("mentions_prix") or [])
    type_bien = f.get("Type de bien", "")
    local = type_bien in LOCAUX

    if a["type"] == "location":
        charges = None
        m = re.search(r"dont (\d+(?:[.,]\d+)?) €", mp)
        if m:
            charges = float(m.group(1).replace(",", "."))
        hors_charges = None
        if "Hors charges" in mp and "Charges comprises" not in mp:
            hors_charges = a["prix"]
        elif charges is not None:
            hors_charges = a["prix"] - charges
        depot = nombre(f["Dépôt de garantie"]) if f.get("Dépôt de garantie") else None
        meuble = "Location meublée" in mp or f.get("Caractère meublé") == "Location meublée"
        if depot is None:
            r.append(("depot", "Dépôt de garantie absent", "Aucun dépôt de garantie renseigné dans la fiche."))
        elif hors_charges is None:
            r.append(("depot", "Dépôt non vérifiable", f"Dépôt de {euros(depot)}, mais les charges ne sont pas précisées : "
                      "impossible de calculer le loyer hors charges."))
        else:
            if local:
                ok, attendu = depot <= 3 * hors_charges + 1, f"3 mois au plus, soit {euros(3 * hors_charges)}"
            elif meuble:
                ok, attendu = depot <= 2 * hors_charges + 1, f"2 mois au plus, soit {euros(2 * hors_charges)}"
            else:
                ok, attendu = abs(depot - hors_charges) <= 1, euros(hors_charges)
            if not ok:
                r.append(("depot", "Dépôt de garantie hors règle",
                          f"Dépôt de {euros(depot)} pour un loyer hors charges de {euros(hors_charges)} ({attendu} attendu)."))
        if not local and not a.get("honoraires"):
            r.append(("honoraires", "Honoraires absents", "Honoraires locataire et état des lieux non renseignés."))

    surf = a.get("surface")
    annexe_seule = bool(re.match(r"(?:box|garage|parking|jardin|terrain)\b", titre, re.I))      # bien sans logement, même si son type n'est pas renseigné
    if surf and type_bien not in ("Terrain", "Parking/box") and not annexe_seule:
        # On ne compare qu'aux surfaces « totales » annoncées : celles du titre et la première du texte
        # (les surfaces de pièces, plus loin dans le texte, ne sont pas la surface du bien).
        # Une surface de jardin, de terrasse ou de séjour n'est pas celle du bien ; « de 66 à 148 m² » est une fourchette.
        cites, tol = [], max(1.0, surf * 0.03)
        premier = texte_brut((re.split(r"</p>", a.get("description_html") or "")[0]))
        for source in (titre, premier):
            for m in re.finditer(r"(?:(\d+(?:[.,]\d+)?)\s*(?:à|-|/)\s*)?(\d+(?:[.,]\d+)?)\s*m(?:2|²)(\s+(?:de |d['’])?(?:" + ANNEXES + r"))?", source, re.I):
                if m.group(3) or re.search(r"\b(?:" + ANNEXES + r")\b[^.,;:!?\d]{0,24}$", source[:m.start()], re.I):
                    continue
                bas, haut = (float(x.replace(",", ".")) if x else None for x in m.group(1, 2))
                if source is premier and not 0.6 * surf <= haut <= 1.7 * surf and not (bas and bas > surf):      # dans le texte : une pièce, une dépendance
                    continue
                cites.append(surf if bas and bas - tol <= surf <= haut + tol else round(haut, 2))
                break
        if cites and not any(abs(n - surf) <= tol for n in cites):
            vus = " ; ".join(f"{n:g}".replace(".", ",") for n in dict.fromkeys(cites))
            r.append(("surface", "Surface différente du texte",
                      f"La fiche indique {surf:g} m² ; le titre ou l'introduction annonce {vus} m²."))

    if re.search(r"\b(vendu|vendue(?! lou)|sous compromis|sous offre)\b", titre, re.I):
        r.append(("titre", "Titre « vendu »", f"Titre : « {titre} »."))
    if a["type"] == "vente" and re.search(r"\bà louer\b|\ba louer\b", titre, re.I):
        r.append(("titre", "Titre contradictoire", f"Annonce en vente avec « à louer » dans le titre : « {titre} »."))
    if a["type"] == "location" and re.search(r"\bà vendre\b|\ba vendre\b", titre, re.I):
        r.append(("titre", "Titre contradictoire", f"Annonce en location avec « à vendre » dans le titre : « {titre} »."))

    if re.search(r"Enregistr[ée]+ à de |inscrit\w* à de |RCS de\s*$", texte, re.I):
        r.append(("mention", "Mention légale tronquée", "Une mention légale semble coupée (« … à de Carcassonne »)."))

    prix = a.get("prix") or 0
    if a["type"] == "vente" and 0 < prix < 5000 and type_bien != "Parking/box":
        r.append(("prix", "Prix très bas", f"Prix de vente de {euros(prix)}."))
    if a["type"] == "location" and prix > 5000:
        r.append(("prix", "Loyer très élevé", f"Loyer de {euros(prix)} par mois."))

    if len(a.get("photos") or []) < 3:
        r.append(("photos", "Peu de photos", f"{len(a.get('photos') or [])} photo(s) seulement (3 au moins conseillées)."))

    brut = html.unescape(texte)
    if a["type"] == "vente" and prix >= 1000:
        m = re.search(r"(?:au prix de|prix(?: de vente)?\s*:)\s*(\d[\d\s\u00a0\u202f.]*\d)\s*(?:EUR|€|euros)", brut, re.I)
        ecrit = nombre(re.sub(r"[.\s\u00a0\u202f]", "", m.group(1))) if m else None
        if ecrit and ecrit >= 1000 and abs(ecrit - prix) > 1:
            r.append(("prix_texte", "Prix différent dans le texte", f"La fiche affiche {euros(prix)} ; le texte annonce {euros(ecrit)}."))
    en = a.get("energie") or {}
    dpe, ges = en.get("dpe") or {}, en.get("ges") or {}
    if type_bien in ("Appartement", "Maison/villa", "Immeuble") and dpe.get("classe") and dpe.get("valeur"):
        # jusqu'à 40 m², les seuils officiels sont adaptés à la surface : on ne contrôle que la classe climat
        attendue = max(dpe["classe"] if (surf or 99) <= 40 else lettre_energie(float(dpe["valeur"])), ges.get("classe") or "A")
        if attendue != dpe["classe"]:
            r.append(("classe", "Classe énergie à vérifier", f"Classe {dpe['classe']} pour {dpe['valeur']} kWh/m²/an et une classe climat {ges.get('classe') or 'absente'} : "
                      f"la classe attendue est {attendue}. Comparez avec le diagnostic (daté d'après juillet 2021)."))
    passee = date_passee(brut)
    if passee:
        r.append(("date", "Date dépassée", f"Le texte annonce « {passee[0]} », date déjà passée."))

    if not a.get("energie") and type_bien not in SANS_DPE and not annexe_seule and a["type"] in ("vente", "location"):
        r.append(("dpe", "DPE absent", "Aucun diagnostic de performance énergétique renseigné."))
    return r


def exceptions():
    """Cas acceptés : {(id de l'annonce, code de la règle): motif}. Ils ne sont plus signalés aux agents.

    Le fichier data/controle-exceptions.json est tenu par l'administrateur : un agent explique pourquoi
    l'écart est normal (dans la tâche Collab), l'administrateur l'ajoute ici, ou le retire pour rétablir le rappel."""
    if not EXCEPTIONS.exists():
        return {}
    brut = json.loads(EXCEPTIONS.read_text(encoding="utf-8")).get("exceptions", [])
    return {(e["annonce"], e["regle"]): e.get("motif", "") for e in brut}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true", help="sortie JSON, groupée par agent")
    ap.add_argument("--agent", help="ne garder que cet agent (prénom ou nom)")
    args = ap.parse_args()

    donnees = json.loads(DONNEES.read_text(encoding="utf-8"))
    annonces = donnees["annonces"]
    par_agent = {}
    total = 0
    ignorees = []
    admises = exceptions()
    for a in annonces:
        remarques = []
        for code, titre_r, detail in controler(a):
            if (a["id"], code) in admises:
                ignorees.append({"annonce": a["id"], "regle": code, "motif": admises[(a["id"], code)]})
            else:
                remarques.append((code, titre_r, detail))
        if not remarques:
            continue
        ag = a.get("agent") or {}
        nom = ag.get("nom") or "Sans agent"
        if args.agent and args.agent.lower() not in nom.lower():
            continue
        total += len(remarques)
        par_agent.setdefault(nom, {"email": ag.get("email"), "annonces": []})["annonces"].append({
            "id": a["id"], "titre": a["titre"], "reference": a.get("reference"), "type": a["type"],
            "url": SITE + a["id"] + "/", "remarques": [{"regle": c, "titre": t, "detail": d} for c, t, d in remarques]})

    if args.json:
        json.dump({"maj": donnees.get("maj"), "annonces_controlees": len(annonces), "remarques": total,
                   "exceptions_appliquees": ignorees, "agents": par_agent}, sys.stdout, ensure_ascii=False, indent=2)
        print()
        return 0

    print(f"Contrôle des annonces — export du {donnees.get('maj')} — {len(annonces)} annonces, {total} remarque(s), {len(ignorees)} cas accepté(s) ignoré(s).\n")
    if not par_agent:
        print("Rien à signaler.")
    for nom, bloc in sorted(par_agent.items()):
        print(f"## {nom} ({bloc['email']})")
        for an in bloc["annonces"]:
            print(f"- {an['titre']} (réf. {an['reference']}) — {an['url']}")
            for rem in an["remarques"]:
                print(f"    · {rem['titre']} : {rem['detail']}")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
