# -*- coding: utf-8 -*-
"""Pages d'annonces par ville et par type de bien, sous /nos-annonces/ :
  vente-<ville>/ et location-<ville>/           tous les biens d'une ville (au moins 3 annonces) ;
  maison-a-vendre-<ville>/, appartement-a-vendre-<ville>/…   un type de bien dans une ville, puis dans les communes voisines (pages_type_annonces, common.py) ;
  locaux-commerciaux/                           locaux, bureaux et fonds de commerce, toutes villes.
Tout le texte est déduit des annonces (nombre, types, prix, surfaces, distances) : rien n'est inventé. Les pages suivent la mise à jour quotidienne des annonces."""
import os, re, json, shutil, collections, datetime, statistics
from common import *
from common import annonce_card, _milliers
from content_cities import CITIES

p2 = "../../"
PAGES, TYPES = pages_ville_annonces(), pages_type_annonces()
VILLE_AGENCE = {c["name"]: c for c in CITIES}
NOMS = {"maison": ("maison", "maisons"), "appartement": ("appartement", "appartements"), "immeuble": ("immeuble", "immeubles"), "terrain": ("terrain", "terrains"),
        "commerce": ("local commercial", "locaux commerciaux"), "fonds": ("fonds de commerce", "fonds de commerce"), "bureaux": ("local de bureaux", "locaux de bureaux"),
        "garage": ("garage", "garages"), "parking": ("parking", "parkings"), "box": ("box de rangement", "box de rangement"), "jardin": ("jardin", "jardins"), "autre": ("autre bien", "autres biens")}
ORDRE = list(NOMS)      # à nombre égal, les logements d'abord
FEM = {"maison"}
try: PRIX = {c["nom"]: c for c in json.load(open(f"{ROOT}/data/prix-communes.json", encoding="utf-8"))["communes"]}; PRIX_PER = json.load(open(f"{ROOT}/data/prix-communes.json", encoding="utf-8"))["periode"]
except (OSError, ValueError, KeyError): PRIX, PRIX_PER = {}, ""
DATES = dates_annonces()
RAYON_LISTE = 15      # km : biens voisins signalés en bas de la page d'une ville

def cat(x):
    f = faits_annonce(x)
    return {"Fonds de commerce": "fonds", "Bureaux": "bureaux", "Garage": "garage", "Box de rangement": "box", "Jardin": "jardin"}.get(f["type_bien"]) or categorie_bien(x)
def median(xs): return statistics.median([prix_de(x) for x in xs])
def eur(n): return f"{int(round(n)):,}".replace(",", " ") + " €"
def insec(t):
    """Espaces insécables dans les montants, les surfaces et les distances, et devant la ponctuation double : pour l'affichage seulement."""
    t = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u202f", t)
    t = re.sub(r"(?<=\d) (?=(?:€|m²|km|pièces?|chambres?)(?!\w))", "\u00a0", t)
    return re.sub(r" (?=[:;?!])", "\u00a0", t)
def liste(xs): return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " et " + xs[-1]
def maj(s): return s[:1].upper() + s[1:]
def nb(k, c): return f"{k} {NOMS[c][1 if k > 1 else 0]}"
def prix_de(x): return x["prix"] if x.get("prix") and (x["type"] != "vente" or x["prix"] >= 1000) else None
def par_prix(xs): return sorted(xs, key=lambda x: (prix_de(x) is None, prix_de(x) or 0, x["id"]))
def nom_agent(x): return " ".join("-".join(w.capitalize() for w in part.split("-")) for part in ((x.get("agent") or {}).get("nom") or "").strip().split())
def date_maj(xs):
    """Date du dernier changement réel des annonces présentées (prix, texte, photos)."""
    d = max((DATES.get(x["id"], {}).get("maj") or "" for x in xs), default="")
    return datetime.date.fromisoformat(d) if d else None

def lieu(ville, ann=()):
    """(« Capendu (11700) », « Capendu (11700, Aude) ») : le code postal s'il est unique dans la commune, sinon le département seul."""
    dep = departement({"ville": ville}); nom_dep = DEPARTEMENTS.get(dep, "")
    g = geo(ville, dep); cps = set(g[1]) if g else {x.get("cp") for x in ann if x.get("cp")}
    cp = next(iter(cps)) if len(cps) == 1 else ""
    return ville + (f" ({cp})" if cp else ""), ville + (f" ({cp}, {nom_dep})" if cp and nom_dep else f" ({nom_dep})" if nom_dep else "")
def ou_long(ville, texte): return a_ville(ville).replace(ville[3:] if ville.startswith("Le ") else ville[4:] if ville.startswith("Les ") else ville, texte[3:] if ville.startswith("Le ") else texte[4:] if ville.startswith("Les ") else texte, 1)

def fourchette(xs, loc=False):
    p = sorted(v for v in map(prix_de, xs) if v)
    u = " par mois" if loc else ""
    if len(p) > 1 and p[0] != p[-1]: return f"de {eur(p[0])} à {eur(p[-1])}{u}"
    return f"à {eur(p[0])}{u}" if p else ""

def decrire(x):
    """« une maison de 4 pièces et 125 m² » : pour citer un bien dans une phrase."""
    f = faits_annonce(x); c = cat(x)
    typ = {"Bureaux": "local de bureaux", "Murs commerciaux et studio": "ensemble de murs commerciaux et d'un studio", "Local commercial et appartement": "lot de deux biens (local commercial et appartement)"}.get(f["type_bien"], (f["type_bien"] or "bien").lower())
    n = ("une " if c in FEM else "un ") + typ + (f" {f['nature']}" if f["nature"] else "") + (" à rénover" if f["a_renover"] else "")
    d = ([f"{f['pieces']} pièces"] if f["pieces"] and f["pieces"] > 1 and c in ("maison", "appartement") else []) + ([_milliers(f"{round(f['surface'])} m²")] if f["surface"] else [])
    return n + (" de " + " et ".join(d) if d else "")

def faq_contact(ou, ann):
    ags = collections.OrderedDict()
    for x in ann:
        t = tel_agent((x.get("agent") or {}).get("telephone"))
        if nom_agent(x): ags.setdefault(nom_agent(x), t[0] if t else "")
    if not ags: return []
    return [(f"Qui contacter pour visiter un bien {ou} ?", f"{maj(ou)}, nos annonces sont présentées par {liste([n + (f' ({t})' if t else '') for n, t in list(ags.items())[:4]])}. "
             "Chaque annonce indique l'agent qui présente le bien et son téléphone direct. Vous pouvez aussi demander à être rappelé depuis l'annonce.")]
FAQ_HONO = ("Les honoraires sont-ils inclus dans les prix affichés ?", "Oui. Les prix de vente affichés comprennent les honoraires de l'agence. Ils sont à la charge du vendeur, sauf indication contraire sur la fiche du bien. Le barème est publié sur la page Nos honoraires.")
def faq_marche(ville, cats):
    """Prix médian des ventes réelles (DVF), pour les communes qui ont une page de prix."""
    c = PRIX.get(ville); out = []
    if not c: return []
    n = lambda v: f"{v:,}".replace(",", " ")
    if "maison" in cats and c.get("maison"): out.append(f"{n(c['maison']['m2'])} € le m² pour une maison ({n(c['maison']['ventes'])} ventes)")
    if "appartement" in cats and c.get("appartement"): out.append(f"{n(c['appartement']['m2'])} € le m² pour un appartement ({n(c['appartement']['ventes'])} ventes)")
    if not out: return []
    return [(f"Quel est le prix au m² {a_ville(ville)} ?", f"D'après les ventes enregistrées de {PRIX_PER} (base publique DVF de la DGFiP), le prix médian {a_ville(ville)} est de {' et de '.join(out)}. "
             "C'est un repère : l'état, l'emplacement, le terrain et la performance énergétique font varier le prix de chaque bien.")]
def faq_bloc(faq): return '<div class="faq">' + "".join(f'<details><summary><span class="cat">Question</span><h3>{e(insec(q))}</h3></summary><div class="answer"><p>{e(insec(r))}</p></div></details>' for q, r in faq) + "</div>"
def faq_ld(url, faq): return {"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "inLanguage": "fr-FR", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]}

_SCH = {"maison": "House", "appartement": "Apartment", "immeuble": "Residence"}
def element(i, x):
    """Un bien dans l'ItemList de la page : adresse de la fiche, titre factuel, prix, surface, commune."""
    f = faits_annonce(x); u = f"{SITE}/annonces/{x['id']}/"
    ad = {k: v for k, v in {"@type": "PostalAddress", "addressLocality": f["ville"], "postalCode": f["cp"], "addressRegion": f["departement_nom"], "addressCountry": "FR"}.items() if v}
    bien = {"@type": _SCH.get(categorie_bien(x), "Place"), "name": titre_clair(x), "address": ad}
    if f["surface"] and bien["@type"] != "Place": bien["floorSize"] = {"@type": "QuantitativeValue", "value": f["surface"], "unitCode": "MTK"}
    if f["pieces"] and bien["@type"] in ("House", "Apartment"): bien["numberOfRooms"] = f["pieces"]
    item = {"@type": "RealEstateListing", "@id": u + "#annonce", "url": u, "name": titre_clair(x), "about": bien}
    if x.get("photo"): item["image"] = f"{SITE}/{x['photo']}"
    if f["prix"]: item["offers"] = {"@type": "Offer", "price": f["prix"], "priceCurrency": "EUR", "availability": "https://schema.org/InStock"}
    return {"@type": "ListItem", "position": i, "item": item}
def collection_ld(url, nom, desc, xs, ville="", d=None):
    n = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": url + "#page", "url": url, "name": nom, "description": desc, "inLanguage": "fr-FR", "isPartOf": {"@id": SITE + "/#website"}}
    if ville: n["about"] = {"@type": "City", "name": ville}
    if d: n["dateModified"] = d.isoformat()
    n["mainEntity"] = {"@type": "ItemList", "numberOfItems": len(xs), "itemListElement": [element(i + 1, x) for i, x in enumerate(xs)]}
    return n

def tableau(xs, legende, commune=False):
    """Tableau comparatif : une ligne par bien, chaque titre mène à la fiche. Le prix au m² est calculé sur la surface de la fiche."""
    fs = [(x, faits_annonce(x)) for x in xs]
    avec = lambda k: any(f[k] for _, f in fs)
    cols = [("Bien", lambda x, f: "")]
    if commune: cols.append(("Commune", lambda x, f: f["ville"]))
    cols.append(("Prix", lambda x, f: eur(f["prix"]) if f["prix"] else "Sur demande"))
    cols.append(("Surface", lambda x, f: _milliers(f"{round(f['surface'])} m²") if f["surface"] else "—"))
    if any(f["prix"] and f["surface"] for _, f in fs): cols.append(("Prix au m²", lambda x, f: eur(f["prix"] / f["surface"]) if f["prix"] and f["surface"] else "—"))
    if avec("chambres"): cols.append(("Chambres", lambda x, f: str(f["chambres"] or "—")))
    if avec("terrain"): cols.append(("Terrain", lambda x, f: f["terrain"] or "—"))
    if avec("dpe"): cols.append(("DPE", lambda x, f: f["dpe"] or "—"))
    tete = "".join(f'<th scope="col">{e(c)}</th>' for c, _ in cols)
    corps = "".join(f'<tr><th scope="row"><a class="text-link" href="{p2}annonces/{x["id"]}/">{e(titre_clair(x))}</a></th>' + "".join(f"<td>{e(insec(fn(x, f)))}</td>" for _, fn in cols[1:]) + "</tr>" for x, f in fs)
    return f'<div class="art-table ann-table" tabindex="0" role="region" aria-label="{e(legende)}"><table><caption>{e(legende)}</caption><thead><tr>{tete}</tr></thead><tbody>{corps}</tbody></table></div>'

def voisins(ville, exclus, rayon=RAYON_LISTE, n=8):
    """Biens à vendre dans les communes proches : [(km, annonce)], du plus proche au plus lointain."""
    g0 = geo(ville, departement({"ville": ville})); out = []
    if not g0: return []
    for x in load_annonces():
        if x["type"] != "vente" or x.get("description_html") is None or x["ville"] == ville or x["id"] in exclus: continue
        g1 = geo(x["ville"], departement(x))
        if g1 and distance_km(g0, g1) <= rayon: out.append((max(1, round(distance_km(g0, g1))), x))
    return sorted(out, key=lambda t: (t[0], prix_de(t[1]) or 0))[:n]
def voisins_bloc(ville, vs):
    if not vs: return ""
    lis = "".join(f'<li><a class="text-link" href="{p2}annonces/{x["id"]}/">{e(titre_clair(x))}</a> <span class="muted small">{e(insec(eur(prix_de(x)) if prix_de(x) else "prix sur demande"))} · à {k}\u00a0km</span></li>' for k, x in vs)
    return f'''
    <section class="section container" aria-labelledby="t-pres">
      <div class="section-head"><div class="stack-3"><span class="label">Communes voisines</span><h2 class="title" id="t-pres">À vendre près {e(de_ville(ville))}</h2></div></div>
      <ul class="ann-voisins">{lis}</ul>
      <p class="muted small">Distances à vol d'oiseau entre les communes.</p>
    </section>'''

def chips(ville, slug, loc=False):
    """Liens utiles d'une page d'annonces : autres pages de la ville, prix, services, puis pages voisines."""
    ou = a_ville(ville); out = []
    for g in TYPES:
        if g["ville"] == ville and g["slug"] != slug: out.append((f"../{g['slug']}/", f"{nom_page_type(g)} ({nombre_page_type(g)})"))
    for g in PAGES:
        if g["ville"] == ville and g["slug"] != slug: out.append((f"../{g['slug']}/", f"{nom_page_ville(g)} ({len(g['annonces'])})"))
    ag = VILLE_AGENCE.get(ville)
    if ville in PRIX: out.append((f"{p2}prix-immobilier/{PRIX[ville]['slug']}/", f"Prix de l'immobilier {ou}"))
    if ag: out.append((f"{p2}{ag['slug']}.html", f"Notre agence {ou}"))
    if ag and ag["key"] in PRO_VILLES: out.append((f"{p2}gestion-locative/{ag['key']}/", f"Gestion locative {ou}") if loc else (f"{p2}estimation-immobiliere/{ag['key']}/", f"Faire estimer mon bien {ou}"))
    if not ag:      # pas d'agence dans la commune : l'agence la plus proche qui a une page de service
        g0 = geo(ville, departement({"ville": ville})); proches = sorted((distance_km(g0, geo(c["name"], departement({"ville": c["name"]}))), c["name"], c["key"]) for c in CITIES if g0 and c["key"] in PRO_VILLES and geo(c["name"], departement({"ville": c["name"]})))
        if proches: out.append((f"{p2}gestion-locative/{proches[0][2]}/", f"Gestion locative près {de_ville(ville)}") if loc else (f"{p2}estimation-immobiliere/{proches[0][2]}/", f"Faire estimer mon bien près {de_ville(ville)}"))
    deja = {h for h, _ in out}
    for g in TYPES:
        if g["ville"] != ville and not loc and len([1 for h, _ in out if h.startswith("../")]) < 8: out.append((f"../{g['slug']}/", f"{nom_page_type(g)} ({nombre_page_type(g)})"))
    for g in PAGES:
        if g["ville"] != ville and (g["type"] != "vente") == loc and len(out) < 14: out.append((f"../{g['slug']}/", f"{nom_page_ville(g)} ({len(g['annonces'])})"))
    if annonces_pro(): out.append((f"../{PAGE_PRO}/", "Locaux commerciaux et bureaux"))
    out += [(f"{p2}nos-honoraires/", "Nos honoraires"), (f"{p2}nos-agents/", "Nos agents")]
    return "".join(f'<a class="chip-link" href="{h}">{e(t)}</a>' for h, t in out)

def a_lire(ville, loc=False, n=4):
    """Articles du blog dont le titre cite la ville, les plus utiles à l'acquéreur (ou au locataire et au bailleur) d'abord."""
    ordre = ("Bailleur", "Locataire", "Acheter", "Villes") if loc else ("Acheter", "Villes", "Bailleur", "Vendre")
    arts = sorted((a for a in ARTICLES_BY_DATE if ville in a["title"] and a["cat"] in ordre), key=lambda a: ordre.index(a["cat"]))[:n]
    if not arts: return ""
    lis = "".join(f'<li><a class="text-link" href="{p2}blog/{a["slug"]}.html">{e(a["title"])}</a></li>' for a in arts)
    return f'''
    <section class="section container" aria-labelledby="t-lire">
      <div class="section-head"><div class="stack-3"><span class="label">À lire</span><h2 class="title" id="t-lire">Nos articles sur {e(ville)}</h2></div></div>
      <ul class="ann-voisins">{lis}</ul>
    </section>'''

def hero(fil, h1, intro, d):
    fils = "".join((f'<a href="{h}">{e(t)}</a>' if h else f'<span aria-current="page">{e(t)}</span>') + ('<span aria-hidden="true">/</span>' if h else "") for h, t in fil)
    date = f'\n        <p class="muted small">Liste vérifiée chaque matin. Dernier changement\u00a0: <time datetime="{d.isoformat()}">{fr_date(d)}</time>.</p>' if d else ""
    return f'''    <section class="page-hero ann-list-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane">{fils}</nav>
        <h1 class="display page-title">{h1}</h1>
        <p class="lead">{e(insec(intro))}</p>{date}
      </div>
    </section>'''
def ecrire(slug, titre, desc, body, ld, ann):
    os.makedirs(f"{ROOT}/nos-annonces/{slug}", exist_ok=True)
    photo = next((x["photo"] for x in ann if x.get("photo")), "assets/og-lotier.jpg")
    open(f"{ROOT}/nos-annonces/{slug}/index.html", "w", encoding="utf-8").write(shell(p2, titre, desc, f"nos-annonces/{slug}/", body, ld, photo, kind="agence"))
def titre_seo(*essais):
    """Le premier titre qui tient en 65 caractères (la fin serait coupée dans les résultats de recherche)."""
    return next((t for t in essais if len(t) <= 65), essais[-1])

def page(g):
    """Tous les biens à vendre, ou à louer, d'une ville."""
    ville, loc, ann = g["ville"], g["type"] != "vente", par_prix(g["annonces"])
    n = len(ann); action = "à louer" if loc else "à vendre"; ou = a_ville(ville); court, long = lieu(ville, ann); d = date_maj(ann)
    cats = collections.Counter(cat(x) for x in ann); ordre = sorted(cats, key=lambda c: (c == "autre", -cats[c], ORDRE.index(c)))
    seul = ordre[0] if len(ordre) == 1 and ordre[0] != "autre" else ""
    types = [nb(cats[c], c) for c in ordre]
    surf = sorted(x["surface"] for x in ann if x.get("surface"))
    fch = fourchette(ann, loc)
    quoi = nb(n, seul) if seul else f"{n} bien" + ("s" if n > 1 else "")
    intro = f"LOTIER Immobilier propose {quoi} {action} {ou_long(ville, long)}" + (f" : {liste(types)}" if not seul else "") + "."
    if fch: intro += (" Loyers " if loc else " Prix ") + fch + "."
    if len(surf) > 1 and seul: intro += f" Surfaces de {round(surf[0])} à {round(surf[-1])} m²."
    faq = [(f"Combien de biens sont {action} {ou} chez LOTIER Immobilier ?", f"{maj(quoi)} {'sont' if n > 1 else 'est'} {action} {ou}" + (f" : {liste(types)}." if not seul else ".") + " Cette liste est reprise chaque jour du logiciel de l'agence.")]
    p = [x for x in ann if prix_de(x)]
    if len(p) > 1:
        med = median(p)
        faq.append((f"Quel budget prévoir pour {'louer' if loc else 'acheter'} {ou} ?", f"Nos annonces vont {fch}, avec un {'loyer' if loc else 'prix'} médian de {eur(med)}{' par mois' if loc else ''}. Le bien le moins cher est {decrire(p[0])}, à {eur(prix_de(p[0]))}{' par mois' if loc else ''}. Ces montants reflètent nos annonces du moment, pas l'ensemble du marché."))
    if not loc: faq += faq_marche(ville, set(cats))
    faq += faq_contact(ou, ann)
    if loc: faq.append(("Quels sont les honoraires de location ?", "Les honoraires de mise en location sont plafonnés par la loi et calculés au mètre carré : 8,07 €, 10,09 € ou 12,10 € TTC par m² selon la zone, plus 3,03 € TTC par m² pour l'état des lieux. Le locataire et le propriétaire paient chacun ce montant. Le détail figure sur la page Nos honoraires."))
    else: faq.append(FAQ_HONO)
    tp = {t["cat"]: t for t in TYPES if t["ville"] == ville} if not loc else {}
    if seul or n < 4:
        blocs = f'''      <h2 class="sr-only">Liste des annonces</h2>
      <div class="cards ag-cards">{"".join(annonce_card(x, p2) for x in ann)}
      </div>'''
    else:      # une rubrique par type de bien
        blocs = "".join(f'''      <div class="ann-type"><div class="ann-type-tete"><h2 class="heading ann-type-h">{e(maj(NOMS[c][1 if cats[c] > 1 else 0]))} {action} {e(ou)} ({cats[c]})</h2>{f'<a class="text-link" href="../{tp[c]["slug"]}/">Comparer les {NOMS[c][1]}</a>' if c in tp else ""}</div>
      <div class="cards ag-cards">{"".join(annonce_card(x, p2) for x in ann if cat(x) == c)}
      </div></div>
''' for c in ordre)
    nom = f"{maj(NOMS[seul][1])} {action}" if seul else ("Locations" if loc else "Immobilier à vendre")
    vs = [] if loc else voisins(ville, {x["id"] for x in ann})
    body = hero([(f"{p2}index.html", "Accueil"), ("../", "Nos annonces"), ("", f"{'Location' if loc else 'Vente'} {ou}")], f'{e(nom)} <em class="gold-text">{e(ou_long(ville, court))}</em>', intro, d) + f'''
    <section class="section container" aria-label="Annonces">
{blocs}
      <p style="margin-top:28px"><a class="text-link" href="../?offre={g["type"]}&amp;ville={e(ville)}">Filtrer et trier ces annonces</a> · <a class="text-link" href="../">Toutes nos annonces</a></p>
    </section>{voisins_bloc(ville, vs)}
    <section class="section container" aria-labelledby="t-faq">
      <div class="section-head"><div class="stack-3"><span class="label">Questions fréquentes</span><h2 class="title" id="t-faq">{"Louer" if loc else "Acheter"} {e(ou)}</h2></div></div>
      {faq_bloc(faq)}
    </section>{a_lire(ville, loc)}
    <section class="section container" aria-label="À voir aussi"><div class="chip-links">{chips(ville, g["slug"], loc)}</div></section>'''
    url = f"{SITE}/nos-annonces/{g['slug']}/"; pl = "s" if n > 1 else ""
    if seul: titre = titre_seo(f"{maj(NOMS[seul][0])} {action} {ou_long(ville, court)} : {n} annonce{pl} | LOTIER", f"{maj(NOMS[seul][0])} {action} {ou} : {n} annonce{pl} | LOTIER", f"{maj(NOMS[seul][0])} {action} {ou} | LOTIER")
    elif loc: titre = titre_seo(f"Location {ou_long(ville, court)} : {n} bien{pl} à louer | LOTIER", f"Location {ou} : {n} bien{pl} à louer | LOTIER", f"Location {ou} | LOTIER")
    else: titre = titre_seo(f"Immobilier à vendre {ou_long(ville, court)} : {n} bien{pl} | LOTIER", f"Immobilier à vendre {ou} : {n} bien{pl} | LOTIER", f"Vente {ou} : {n} bien{pl} | LOTIER")
    desc = clip_desc(f"{maj(quoi)} {action} {ou_long(ville, court)}" + (f" : {liste(types)}" if not seul else "") + (f", {fch}" if fch else "") + ". Photos, prix, classe énergie et téléphone de l'agent, avec LOTIER Immobilier.")
    ld = [collection_ld(url, f"{nom} {ou}", desc, ann, ville, d), faq_ld(url, faq),
          breadcrumb_ld([("Accueil", SITE + "/"), ("Nos annonces", SITE + "/nos-annonces/"), (f"{'Location' if loc else 'Vente'} {ou}", url)])]
    ecrire(g["slug"], titre, desc, body, ld, ann)

def page_type(g):
    """Un type de bien à vendre dans une ville, puis dans les communes voisines : « Maisons à vendre à Capendu »."""
    ville, c = g["ville"], g["cat"]; sing, plur, genre = TYPES_PAGES[c]; un = "une" if genre == "f" else "un"; aucun = "Aucune" if genre == "f" else "Aucun"
    ici = par_prix(g["annonces"]); pres = g["voisines"]; autour = nombre_page_type(g) > len(ici)      # « et alentours » / « près de » : les communes voisines font partie de la réponse
    ou = a_ville(ville); court, long = lieu(ville, ici); nom = nom_page_type(g); n = nombre_page_type(g)
    tous = ici + [x for _, x in pres]; princ = par_prix(tous) if autour else ici; d = date_maj(tous)
    coms = list(collections.OrderedDict(((x["ville"], k) for k, x in pres)).items())
    txt_coms = liste([f"{v} ({k} km)" for v, k in coms[:6]] + ([f"{len(coms) - 6} autres communes"] if len(coms) > 6 else [])) if coms else ""
    p = [x for x in princ if prix_de(x)]; fch = fourchette(princ)
    if not autour:
        intro = f"LOTIER Immobilier propose {n} {plur if n > 1 else sing} à vendre {ou_long(ville, long)}, {fch}."
        if len(p) > 1: intro += f" {'La' if genre == 'f' else 'Le'} moins {'chère' if genre == 'f' else 'cher'} : {decrire(p[0])}, à {eur(prix_de(p[0]))}."
        if pres: intro += f" {maj(nb(len(pres), c))} de plus {'sont' if len(pres) > 1 else 'est'} à vendre dans les communes voisines, à moins de {RAYON_VOISINS} km."
    elif ici:
        intro = f"LOTIER Immobilier propose {n} {plur} à vendre {ou_long(ville, long)} et alentours, {fch} : {nb(len(ici), c)} {ou} et {len(pres)} dans les communes voisines, {txt_coms}."
    else:
        intro = f"LOTIER Immobilier propose {n} {plur} à vendre près {de_ville(long)}, {fch}, dans {len(coms)} communes : {txt_coms}. {aucun} {sing} n'est à vendre à {ville} même chez nous en ce moment."
    faq = [(f"Combien de {plur} sont à vendre {ou} chez LOTIER Immobilier ?", (f"{maj(nb(len(ici), c))} {'sont' if len(ici) > 1 else 'est'} à vendre {ou}" if ici else f"{aucun} {sing} n'est à vendre à {ville} même en ce moment")
            + (f", et {nb(len(pres), c)} {'sont' if len(pres) > 1 else 'est'} à vendre dans les communes voisines : {txt_coms}." if pres else ".") + " Cette liste est reprise chaque jour du logiciel de l'agence.")]
    if len(p) > 1:
        dessous = [x for x in p if prix_de(x) <= prix_de(p[0]) * 1.5][:3]
        faq.append((f"Quel budget prévoir pour acheter {un} {sing} {'près ' + de_ville(ville) if not ici else ou}{' et alentours' if ici and autour else ''} ?",
                    f"Nos annonces vont {fch}, avec un prix médian de {eur(median(p))}. {'Les moins chères' if genre == 'f' else 'Les moins chers'} : " + liste([f"{decrire(x)}" + (f" à {x['ville']}" if autour else "") + f", {eur(prix_de(x))}" for x in dessous]) + ". Ces montants reflètent nos annonces du moment, pas l'ensemble du marché." if len(dessous) > 1 else
                    f"Nos annonces vont {fch}, avec un prix médian de {eur(median(p))}. {'La' if genre == 'f' else 'Le'} moins {'chère' if genre == 'f' else 'cher'} est {decrire(p[0])}" + (f" à {p[0]['ville']}" if autour else "") + f", à {eur(prix_de(p[0]))}. Ces montants reflètent nos annonces du moment, pas l'ensemble du marché."))
    if c == "terrain":
        nat = collections.OrderedDict()
        for x in par_prix(tous): nat.setdefault(faits_annonce(x)["nature"] or "", []).append(x)
        dit = lambda x: f"celui de {x['ville']} ({_milliers(str(round(x['surface'])) + ' m²')}, {eur(prix_de(x)) if prix_de(x) else 'prix sur demande'})"
        oui = nat.get("constructible", []) + nat.get("viabilisé", [])
        faq.append(("Ces terrains sont-ils constructibles ?", (f"{'Un seul est présenté' if len(oui) == 1 else 'Sont présentés'} comme constructible{'s' if len(oui) > 1 else ''} : {liste([dit(x) for x in oui])}. " if oui else "Aucun n'est présenté comme constructible. ")
                    + "".join(f"{'Terrain' if len(xs) == 1 else 'Terrains'} {k}{'s' if len(xs) > 1 and k == 'agricole' else ''} : {liste([dit(x) for x in xs])}. " for k, xs in nat.items() if k in ("de loisir", "agricole"))
                    + "La constructibilité se vérifie en mairie : demandez un certificat d'urbanisme avant de vous engager."))
    faq += faq_marche(ville, {c})
    loues = [x for x in tous if faits_annonce(x)["locataire"]]
    if loues: faq.append((f"Certain{'e' if genre == 'f' else ''}s {plur} sont-{'elles' if genre == 'f' else 'ils'} {'louées' if genre == 'f' else 'loués'} ?",
                          f"Oui : {liste([titre_clair(x).replace(' à vendre', '')[:1].lower() + titre_clair(x).replace(' à vendre', '')[1:] for x in loues])} {'sont à vendre avec leur' if len(loues) > 1 else 'est à vendre avec son'} locataire en place. L'acquéreur reprend le bail en cours : c'est un achat pour investir, pas pour habiter tout de suite."))
    faq += faq_contact(ou if ici else "près " + de_ville(ville), tous) + [FAQ_HONO]
    cartes = lambda xs: f'<div class="cards ag-cards">{"".join(annonce_card(x, p2) for x in xs)}\n      </div>'
    blocs = ""
    if ici: blocs += f'''
      <h2 class="heading ann-type-h">{e(maj(plur if len(ici) > 1 else sing))} à vendre {e(ou)} ({len(ici)})</h2>
      {cartes(ici)}'''
    if pres: blocs += f'''
      <h2 class="heading ann-type-h">{e(maj(plur if len(pres) > 1 else sing))} à vendre {"dans les communes voisines" if ici else e("près " + de_ville(ville))} ({len(pres)})</h2>
      <p class="muted small ann-type-note">{e(txt_coms)}, à vol d'oiseau depuis {e(ville)}.</p>
      {cartes([x for _, x in pres])}'''
    leg = f"{nom}, du prix le plus bas au plus élevé." + (" Prix au m² calculé avec la surface de la fiche." if c != "terrain" else "")
    fil = [(f"{p2}index.html", "Accueil"), ("../", "Nos annonces")] + ([(f"../vente-{cle_ville(ville)}/", f"Vente {ou}")] if any(x["slug"] == f"vente-{cle_ville(ville)}" for x in PAGES) else []) + [("", nom)]
    if not autour: h1 = f'{e(maj(plur))} à vendre <em class="gold-text">{e(ou_long(ville, court))}</em>'
    else: h1 = f'{e(maj(plur))} à vendre <em class="gold-text">{e(ou + " et alentours" if ici else "près " + de_ville(ville))}</em>'
    body = hero(fil, h1, intro, d) + f'''
    <section class="section container" aria-label="Annonces">{blocs}
    </section>
    <section class="section container" aria-labelledby="t-comp">
      <div class="section-head"><div class="stack-3"><span class="label">En un coup d'œil</span><h2 class="title" id="t-comp">Comparer {"ces" if autour else "les"} {len(tous)} {plur}</h2></div></div>
      {tableau(par_prix(tous), leg, commune=bool(pres))}
    </section>
    <section class="section container" aria-labelledby="t-faq">
      <div class="section-head"><div class="stack-3"><span class="label">Questions fréquentes</span><h2 class="title" id="t-faq">Acheter {un} {sing} {e(ou if ici else "près " + de_ville(ville))}</h2></div></div>
      {faq_bloc(faq)}
    </section>{a_lire(ville)}
    <section class="section container" aria-label="À voir aussi"><div class="chip-links">{chips(ville, g["slug"])}</div></section>'''
    url = f"{SITE}/nos-annonces/{g['slug']}/"; S = maj(sing); an = f"{n} annonce" + ("s" if n > 1 else "")
    if not autour: titre = titre_seo(f"{S} à vendre {ou_long(ville, court)} : {an} | LOTIER", f"{S} à vendre {ou} : {an} | LOTIER", f"{S} à vendre {ou} | LOTIER")
    elif ici: titre = titre_seo(f"{S} à vendre {ou} et alentours : {an} | LOTIER", f"{S} à vendre {ou} : {an} | LOTIER", f"{S} à vendre {ou} | LOTIER")
    else: titre = titre_seo(f"{S} à vendre près {de_ville(ville)} : {an} | LOTIER", f"{S} à vendre près {de_ville(ville)} | LOTIER")
    lieu_d = ou_long(ville, court) if not autour else (ou + " et alentours" if ici else "près " + de_ville(ville))
    desc = clip_desc(f"{n} {plur if n > 1 else sing} à vendre {lieu_d}, {fch}. " + (f"Et {len(pres)} dans les communes voisines. " if pres and not autour else f"{', '.join(v for v, _ in coms[:4])}… " if autour and coms else "") + "Photos, surfaces, classe énergie et téléphone de l'agent.")
    ld = [collection_ld(url, nom, desc, princ if autour else ici + [x for _, x in pres], ville, d), faq_ld(url, faq),
          breadcrumb_ld([("Accueil", SITE + "/"), ("Nos annonces", SITE + "/nos-annonces/")] + ([(f"Vente {ou}", f"{SITE}/nos-annonces/vente-{cle_ville(ville)}/")] if len(fil) == 4 else []) + [(nom, url)])]
    ecrire(g["slug"], titre, desc, body, ld, tous)

def clip_desc(s, n=160):
    if len(s) <= n: return s
    return s[:n].rsplit(" ", 1)[0].rstrip(" ,;:.") + "…"

def page_pro(ann):
    """Locaux commerciaux, bureaux et fonds de commerce, toutes villes : groupés par ville, Béziers (siège) en premier. Texte déduit des annonces."""
    n, nl = len(ann), sum(x["type"] == "location" for x in ann)
    fonds = sum(cat(x) == "fonds" for x in ann)
    par = collections.OrderedDict()
    for x in sorted(ann, key=lambda x: (x["ville"] != "Béziers", x["ville"], x["type"] != "vente", prix_de(x) or 0)): par.setdefault(x["ville"], []).append(x)
    intro = f"{n} biens professionnels en ce moment : {n - nl} à vendre" + (f" (dont {fonds} fonds de commerce)" if fonds > 1 else "") + f" et {nl} à louer, à {liste(list(par))}."
    blocs = "".join(f'<h2 class="title" style="margin:34px 0 18px">Locaux et commerces {e(a_ville(v))}</h2><div class="cards ag-cards">{"".join(annonce_card(x, p2) for x in xs)}</div>' for v, xs in par.items())
    faq = [("Quelle différence entre un local commercial et un fonds de commerce ?", "Le local commercial, ce sont les murs : on l'achète ou on le loue. Le fonds de commerce, c'est l'activité exploitée dans ces murs : clientèle, matériel, droit au bail. Acheter un fonds ne rend pas propriétaire du local."),
           ("Comment visiter un local ou des bureaux ?", "Chaque annonce indique le conseiller qui présente le bien et son téléphone direct. Vous pouvez aussi demander à être rappelé depuis l'annonce."),
           ("Puis-je exercer n'importe quelle activité dans un local ?", "Non. La destination prévue au bail, le règlement de copropriété et les règles d'urbanisme peuvent limiter les activités. Présentez votre projet au conseiller avant de vous engager.")]
    url = f"{SITE}/nos-annonces/{PAGE_PRO}/"; d = date_maj(ann)
    titre = "Locaux commerciaux et bureaux : vente, location | LOTIER"
    desc = clip_desc(f"Locaux commerciaux, bureaux et fonds de commerce à vendre ou à louer à {liste(list(par))} : {n} annonces de LOTIER Immobilier, prix et photos.")
    body = hero([(f"{p2}index.html", "Accueil"), ("../", "Nos annonces"), ("", "Locaux commerciaux")], 'Locaux commerciaux, bureaux <em class="gold-text">et fonds de commerce</em>', intro, d) + f'''
    <section class="section container" aria-label="Annonces">{blocs}
    </section>
    <section class="section container" aria-labelledby="t-faq">
      <div class="section-head"><div class="stack-3"><span class="label">Questions fréquentes</span><h2 class="title" id="t-faq">Acheter ou louer un local professionnel</h2></div></div>
      {faq_bloc(faq)}
      <p class="muted small">Informations générales : elles ne remplacent pas un conseil adapté à votre projet.</p>
    </section>
    <section class="section container" aria-label="À voir aussi"><div class="chip-links">{"".join(liens_annonces(p2, limite=10))}<a class="chip-link" href="{p2}contact/">Nous contacter</a></div></section>'''
    ld = [collection_ld(url, "Locaux commerciaux, bureaux et fonds de commerce", desc, [y for xs in par.values() for y in xs], "", d), faq_ld(url, faq),
          breadcrumb_ld([("Accueil", SITE + "/"), ("Nos annonces", SITE + "/nos-annonces/"), ("Locaux commerciaux", url)])]
    ecrire(PAGE_PRO, titre, desc, body, ld, ann)

garder = {g["slug"] for g in PAGES} | {g["slug"] for g in TYPES} | ({PAGE_PRO} if annonces_pro() else set())
base = f"{ROOT}/nos-annonces"
for d in os.listdir(base):                      # pages qui n'ont plus aucun bien : retirées (.htaccess renvoie alors vers la liste générale)
    if os.path.isdir(f"{base}/{d}") and d not in garder: shutil.rmtree(f"{base}/{d}")
for g in PAGES: page(g)
for g in TYPES: page_type(g)
if annonces_pro(): page_pro(annonces_pro())
print(f"{len(PAGES)} pages d'annonces par ville :", ", ".join(f'{g["slug"]} ({len(g["annonces"])})' for g in PAGES))
print(f"{len(TYPES)} pages d'annonces par type de bien :", ", ".join(f'{g["slug"]} ({len(g["annonces"])}+{len(g["voisines"])})' for g in TYPES))
