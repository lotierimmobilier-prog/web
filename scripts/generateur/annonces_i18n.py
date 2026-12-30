# -*- coding: utf-8 -*-
"""Fiches d'annonces traduites (anglais, espagnol) : /en/annonces/<id>/ et /es/annonces/<id>/.

Les libellés (caractéristiques, titres de blocs, valeurs usuelles) viennent d'un glossaire commun ; le titre est composé par règle à partir des
faits de la fiche (rien d'inventé) ; seul le texte libre (description et mentions) est traduit, annonce par annonce, dans data/annonces-i18n.json.
Une traduction n'est utilisée que si le texte français n'a pas changé depuis (empreinte « cle ») : sinon la fiche reste en français seule,
sans drapeau, jusqu'à la prochaine traduction. `python3 scripts/generateur/annonces_i18n.py --a-traduire` liste ces annonces."""
import os, re, json, hashlib, html as _h

LANGS = ("en", "es")
_P = {
    "en": dict(nom="English", loc="en_GB", home="Home", liste="Our listings", t_prix="PRICE", t_loyer="RENT", dem="Price on request", dem_loyer="Rent on request", par_mois=" per month",
               avis_h="Translated by AI", avis="This page was translated from our French listing by artificial intelligence, for convenience. It may contain errors: the French version prevails.", voir_fr="Read the French listing",
               desc_h="Description", sans_desc="Please contact us to receive the full description of this property.", carac_h="Property details", energie_h="Energy performance",
               dpe="Energy class", ges="Climate class (greenhouse gases)", depenses="Estimated annual energy costs", entre="between {a} and {b}", prix_ref="prices of {d}",
               legal_h="Legal information", ref="Ref.", appeler="Call {p}", contact_ag="Contact the agency", contact_h="Your LOTIER Immobilier contact",
               retour="← All listings in English", agence="Listing offered by LOTIER Immobilier.", autre="Also available in",
               ch=("bedroom", "bedrooms"), sdb=("bathroom", "bathrooms"), sale="for sale", rent="to rent", sud="South of France", frais=", agency fees included",
               bref_h="In brief", proches_h="Other properties nearby", desc_meta=("LOTIER Immobilier, estate agency in the South of France", "+33 4 67 11 28 31"),
               types={"Appartement": "Apartment", "Maison": "House", "Immeuble": "Building", "Terrain": "Plot of land", "Local commercial": "Commercial premises",
                      "Bureaux": "Offices", "Parking": "Parking space", "Fonds de commerce": "Business", "Studio": "Studio", "Garage": "Garage", "Grange": "Barn", "Jardin": "Garden",
                      "Box de rangement": "Storage unit", "Local commercial et appartement": "Commercial unit and flat", "Murs commerciaux": "Commercial property", "Murs commerciaux et studio": "Commercial unit and studio"},
               terrains={"constructible": "Building plot", "viabilisé": "Serviced plot", "agricole": "Farmland", "de loisir": "Leisure land"},
               activites={"restaurant": "Restaurant business", "bar": "Bar business", "boulangerie": "Bakery business", "pizzeria": "Pizzeria business", "épicerie": "Grocery business", "salon de coiffure": "Hair salon business", "tabac": "Tobacco shop business", "institut de beauté": "Beauty salon business"},
               plus={"piscine": "swimming pool", "jardin": "garden", "patio": "patio", "cour": "courtyard", "garage": "garage", "terrasse": "terrace", "balcon": "balcony"},
               bien="Property"),
    "es": dict(nom="Español", loc="es_ES", home="Inicio", liste="Nuestros anuncios", t_prix="PRECIO", t_loyer="ALQUILER", dem="Precio a consultar", dem_loyer="Alquiler a consultar", par_mois=" al mes",
               avis_h="Traducido por IA", avis="Esta página ha sido traducida por inteligencia artificial a partir de nuestro anuncio en francés, a título informativo. Puede contener errores: prevalece la versión francesa.", voir_fr="Ver el anuncio en francés",
               desc_h="Descripción", sans_desc="Contáctenos para recibir la descripción completa de este inmueble.", carac_h="Ficha del inmueble", energie_h="Eficiencia energética",
               dpe="Clase energética", ges="Clase climática (gases de efecto invernadero)", depenses="Coste energético anual estimado", entre="entre {a} y {b}", prix_ref="precios de {d}",
               legal_h="Información legal", ref="Ref.", appeler="Llamar a {p}", contact_ag="Contactar con la agencia", contact_h="Su contacto en LOTIER Immobilier",
               retour="← Todos los anuncios en español", agence="Anuncio ofrecido por LOTIER Immobilier.", autre="También disponible en",
               ch=("dormitorio", "dormitorios"), sdb=("baño", "baños"), sale="en venta", rent="en alquiler", sud="sur de Francia", frais=", honorarios incluidos",
               bref_h="En resumen", proches_h="Otros inmuebles cercanos", desc_meta=("LOTIER Immobilier, agencia inmobiliaria en el sur de Francia", "+33 4 67 11 28 31"),
               types={"Appartement": "Piso", "Maison": "Casa", "Immeuble": "Edificio", "Terrain": "Terreno", "Local commercial": "Local comercial",
                      "Bureaux": "Oficinas", "Parking": "Plaza de aparcamiento", "Fonds de commerce": "Traspaso de negocio", "Studio": "Estudio", "Garage": "Garaje", "Grange": "Granero", "Jardin": "Huerto",
                      "Box de rangement": "Trastero", "Local commercial et appartement": "Local comercial y piso", "Murs commerciaux": "Local comercial", "Murs commerciaux et studio": "Local comercial y estudio"},
               terrains={"constructible": "Terreno edificable", "viabilisé": "Terreno urbanizado", "agricole": "Terreno agrícola", "de loisir": "Terreno de ocio"},
               activites={"restaurant": "Traspaso de restaurante", "bar": "Traspaso de bar", "boulangerie": "Traspaso de panadería", "pizzeria": "Traspaso de pizzería", "épicerie": "Traspaso de tienda de alimentación", "salon de coiffure": "Traspaso de peluquería", "tabac": "Traspaso de estanco", "institut de beauté": "Traspaso de centro de estética"},
               plus={"piscine": "piscina", "jardin": "jardín", "patio": "patio", "cour": "patio", "garage": "garaje", "terrasse": "terraza", "balcon": "balcón"},
               bien="Inmueble"),
}
_NOMS = {"fr": "Français", "en": "English", "es": "Español"}
SVG = {
    "fr": '<svg viewBox="0 0 3 2" width="28" height="19" aria-hidden="true" focusable="false"><path fill="#ED2939" d="M0 0h3v2H0z"/><path fill="#fff" d="M0 0h2v2H0z"/><path fill="#002395" d="M0 0h1v2H0z"/></svg>',
    "en": '<svg viewBox="0 0 60 40" width="28" height="19" aria-hidden="true" focusable="false"><path fill="#012169" d="M0 0h60v40H0z"/><path stroke="#fff" stroke-width="8" d="M0 0l60 40M60 0L0 40"/><path stroke="#C8102E" stroke-width="4" d="M0 0l60 40M60 0L0 40"/><path stroke="#fff" stroke-width="13" d="M30 0v40M0 20h60"/><path stroke="#C8102E" stroke-width="8" d="M30 0v40M0 20h60"/></svg>',
    "es": '<svg viewBox="0 0 3 2" width="28" height="19" aria-hidden="true" focusable="false"><path fill="#AA151B" d="M0 0h3v2H0z"/><path fill="#F1BF00" d="M0 .5h3v1H0z"/></svg>',
}

def charger(root):
    p = f"{root}/data/annonces-i18n.json"
    try: return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError): return {"glossaire": {}, "annonces": {}}

def cle(desc, mentions):
    return hashlib.sha1(json.dumps([desc or "", list(mentions or [])], ensure_ascii=False).encode()).hexdigest()[:12]

def _mil(n, lang):
    """Nombre avec sa virgule ou son point : 122 -> « 122 » ; 1470 -> « 1,470 » (anglais), « 1.470 » (espagnol) ; 45.5 -> « 45.5 », « 45,5 »."""
    s = f"{n:,.0f}" if float(n).is_integer() else f"{n:,.2f}".rstrip("0")
    return s if lang == "en" else s.replace(",", " ").replace(".", ",").replace(" ", ".")

def _num(v, lang):
    v = re.sub(r"\s*/\s*mois\b", " / month" if lang == "en" else " / mes", v)
    v = re.sub(r"€\s*/\s*an\b", "€ / year" if lang == "en" else "€ / año", v)
    if lang == "es":            # « 0.5 » -> « 0,5 » ; « 85 000 € » -> « 85.000 € » ; « 8741 m² » -> « 8.741 m² »
        v = re.sub(r"(?<=\d)\.(?=\d)", ",", v)
        v = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}(?!\d))", ".", v)
        v = re.sub(r"\b(\d{4,})(?=\s*m²)", lambda m: _mil(int(m[1]), lang), v)
    if lang == "en":            # « 1 145 000 € » -> « €1,145,000 » ; « 177,10 € » -> « €177.10 » ; « 8741 m² » -> « 8,741 m² »
        v = re.sub(r"(\d{1,3}(?:\s\d{3})+|\d+)(?:[.,](\d{1,2}))?\s*€", lambda m: "€" + f"{int(re.sub(chr(92) + 's', '', m[1])):,}" + (f".{m[2]}" if m[2] else ""), v)
        v = re.sub(r"\b(\d{1,3}(?:\s\d{3})+|\d{4,})(?=\s*m²)", lambda m: f"{int(re.sub(chr(92) + 's', '', m[1])):,}", v)
    return v

def tv(glos, v, lang):
    """Valeur ou libellé : glossaire d'abord, puis nombres et unités ; un nom propre (commune, quartier) reste tel quel."""
    v = (v or "").strip()
    g = glos.get(v)
    if g and g.get(lang): return g[lang]
    return _num(v, lang)

_VUS = {}                                  # titres déjà pris : deux biens de même libellé sont distingués par le prix
_NOTE = re.compile(r"^Charges comprises, dont (\d[\d\s.,]*) € de (forfait de charges|provisions sur charges|charges récupérables)$")
_NOTE_T = {"en": {"forfait de charges": "flat-rate charges", "provisions sur charges": "service charge advance", "charges récupérables": "recoverable charges"},
           "es": {"forfait de charges": "gastos a tanto alzado", "provisions sur charges": "provisión de gastos", "charges récupérables": "gastos repercutibles"}}
def note(glos, n, lang):
    m = _NOTE.match(n.strip())
    if m:
        if lang == "en": return f"Charges included, of which €{m.group(1).strip()} for {_NOTE_T['en'][m.group(2)]}"
        return f"Gastos incluidos, de los cuales {m.group(1).strip()} € en concepto de {_NOTE_T['es'][m.group(2)]}"
    return tv(glos, n, lang)

VILLES = {"es": {"Carcassonne": "Carcasona", "Narbonne": "Narbona"}}
def ville_en(v, lang): return VILLES.get(lang, {}).get(v, v)

def _enum(xs, lang):
    et = " and " if lang == "en" else " y "
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + et + xs[-1]

def _plus(f, lang):
    """Atouts du titre français (« garage », « jardin de 153 m² ») dans la langue de la page."""
    P = _P[lang]; out = []
    for x in f.get("plus") or []:
        m = re.match(r"jardin de (\d+)", x)
        t = (f"{m[1]}\u00a0m² garden" if lang == "en" else f"jardín de {m[1]}\u00a0m²") if m else P["plus"].get(x)
        if t and t not in out: out.append(t)
    return out

def titre(f, lang, plus=False):
    """« 3-bedroom house for sale in Capendu (11700), Aude – 122 m² » / « Casa en venta en Capendu (11700): 3 dormitorios, 122 m² » : les mots cherchés se suivent,
    puis la surface ; avec `plus`, le locataire en place ou un ou deux atouts. Rien qui ne soit dans les faits de l'annonce."""
    P = _P[lang]; t = f.get("type_bien"); en = lang == "en"
    ville = f.get("ville") or ""; vente = f["transaction"] == "vente"; surf = f.get("surface")
    ch = f.get("chambres") if t in ("Appartement", "Maison") else None
    s = f.get("plage", "").replace(" à ", " to " if en else " a ") if f.get("plage") else _mil(round(surf), lang) if surf else ""
    s = f"{s}\u00a0m²" if s else ""
    nom = P["terrains"].get(f.get("nature")) or P["types"].get(t) or P["bien"]
    if t == "Fonds de commerce": nom = next((P["activites"][x] for x in P["activites"] if f" de {x} " in f" {f.get('titre') or ''} "), nom)
    comp = f.get("composition")
    if comp: nom += (f" of {comp[0]} " + ("units" if comp[1] == "lots" else "flats")) if en else (f" de {comp[0]} " + ("lotes" if comp[1] == "lots" else "pisos"))
    neuf = f.get("neuf") and t in ("Appartement", "Maison", "Studio"); reno = f.get("a_renover") and t in ("Appartement", "Maison", "Studio", "Immeuble")
    if en:
        if ch: nom = f"{ch}-bedroom {nom.lower()}"
        if neuf: nom = "New " + nom[0].lower() + nom[1:]
        if reno: nom += " to renovate"
        lieu = f" in {ville}" + (f" ({f['cp']})" if f.get("cp") else "") + (f", {f['departement_nom']}" if f.get("departement_nom") else "") if ville else ""
        out = nom[0].upper() + nom[1:] + f" {P['sale'] if vente else P['rent']}" + lieu + (f" – {s}" if s else "")
    else:
        if neuf: nom += " nueva" if t == "Maison" else " nuevo"
        if reno: nom += " para reformar"
        lieu = f" en {ville_en(ville, lang)}" + (f" ({f['cp']})" if f.get("cp") else "") if ville else ""
        det = ", ".join(x for x in (f"{ch} dormitorio{'s' if ch > 1 else ''}" if ch else "", s) if x)
        out = nom + ("" if t == "Fonds de commerce" else f" {P['sale'] if vente else P['rent']}") + lieu + (f": {det}" if det else "")
    if plus:
        x = _plus(f, lang)
        if f.get("locataire"): out += (", with tenant" + ("s" if f.get("plusieurs_locataires") else "") + " in place") if en else (", con inquilino" + ("s" if f.get("plusieurs_locataires") else ""))
        elif x: out += (", with " if en else ", con ") + _enum(x, lang)
    return out

_REPERES = (("Carcassonne", "11"), ("Narbonne", "11"), ("Béziers", "34"), ("Montpellier", "34"), ("Nîmes", "30"), ("Alès", "30"))
def en_bref(g, a, f, glos, lang, court):
    """Résumé en quelques phrases, tiré des mêmes faits que le « En bref » français : bien, lieu, prix, bail en cours, équipements, énergie, contact."""
    P = _P[lang]; en = lang == "en"; loc = f["transaction"] == "location"; geo, dist = g["geo"], g["distance_km"]
    ville = f["ville"]; out = [court.replace(" – ", ", ") + (f". {ville_en(ville, lang)}: {f['departement_nom']}, {P['sud']}" if f["departement_nom"] else "")]
    ici = geo(ville, f["departement"])
    if ici and ville not in dict(_REPERES):      # deux grandes villes les plus proches, à vol d'oiseau
        pr = sorted((dist(ici, geo(v, d)), v) for v, d in _REPERES if v != ville and geo(v, d))[:2]
        pr = [f"{round(k)} km " + ("from " if en else "de ") + ville_en(v, lang) for k, v in pr if k >= 1]; pr = pr if en else ["a " + x for x in pr]
        if pr: out[0] += ", " + _enum(pr, lang) + (" as the crow flies" if en else " en línea recta")
    det = []
    if f["pieces"] and f["pieces"] > 1 and f["type_bien"] in ("Appartement", "Maison"): det.append(f"{f['pieces']} main rooms" if en else f"{f['pieces']} estancias principales")
    if f["salles_eau"] and f["schema"] in ("Apartment", "House"): det.append(f"{f['salles_eau']} " + P["sdb"][1 if f["salles_eau"] > 1 else 0])
    if f["terrain"]: det.append(("land of " if en else "terreno de ") + _num(f["terrain"], lang))
    low = lambda x: x[0].lower() + x[1:]
    det += [low(tv(glos, x, lang)) for x in f["equipements"] if x != "Boxe"] + ([("garage or storage unit" if en else "garaje o trastero")] if "Boxe" in f["equipements"] else [])
    if det: x = _enum(det, lang); out.append(x[0].upper() + x[1:] if f["schema"] in ("Apartment", "House") else ("Includes " if en else "Incluye ") + x)
    if f["prix"]:
        n = prix(a, g["_price"](a), lang); vend = (f["honoraires_charge"] or "").lower()
        if loc:
            cc = any("harges comprises" in m for m in f["mentions_prix"])
            out.append((f"Rent: {n}" if en else f"Alquiler: {n}") + ((", charges included" if en else ", gastos incluidos") if cc else ""))
        else:
            out.append((f"Price: {n}" if en else f"Precio: {n}") + ((", agency fees included and paid by the seller" if en else ", honorarios incluidos, a cargo del vendedor") if vend == "vendeur" else P["frais"]))
    if f["locataire"]:
        m = re.search(r"([\d\s]+(?:,\d+)?) € par mois(, charges comprises|, hors charges)?", f["loyer_en_place"] or "")
        x = ("For sale with " + ("tenants" if f["plusieurs_locataires"] else "tenant") + " in place") if en else ("Se vende con " + ("inquilinos" if f["plusieurs_locataires"] else "inquilino"))
        if m:
            v = _mil(float(re.sub(r"\s", "", m[1]).replace(",", ".")), lang); q = m[2] or ""
            x += (f", current rent €{v} per month" + (" in total" if f["plusieurs_locataires"] else "") + (", charges included" if "comprises" in q else ", excluding charges" if "hors" in q else "")) if en else \
                 (f", renta actual de {v} € al mes" + (" en total" if f["plusieurs_locataires"] else "") + (", gastos incluidos" if "comprises" in q else ", sin gastos" if "hors" in q else ""))
        out.append(x)
    if f["neuf"]: out.append("New-build property" if en else "Obra nueva")
    if f["dpe"]:
        out.append((f"Energy class {f['dpe']}" if en else f"Clase energética {f['dpe']}") + (f" ({f['dpe_valeur']} kWh/m²/" + ("year)" if en else "año)") if f["dpe_valeur"] else "") + ((f", climate class {f['ges']}" if en else f", clase climática {f['ges']}") if f["ges"] else ""))
        pire = max(f["dpe"], f["ges"] or "")
        if g["mention_energivore"](f): out.append(f"Home with excessive energy consumption: class {pire}" if en else f"Vivienda con consumo energético excesivo: clase {pire}")
    ag = a.get("agent") or {}; tel = g["_tel"](ag.get("telephone")); fiche = g["_fiche_agent"](ag) if ag.get("nom") else None
    qui = f"{fiche['prenom']} {fiche['nom']}, LOTIER Immobilier" if fiche else "LOTIER Immobilier"
    out.append(("Contact: " if en else "Contacto: ") + qui + ", " + (tel_int(tel[0]) if tel else "+33 4 67 11 28 31") + ((", ref. " if en else ", ref. ") + f["reference"] if f["reference"] else ""))
    return re.sub(r"(?<=\d) (?=€|m²|km\b|%)", "\u00a0", ". ".join(out) + ".")

def meta(h, pr, f, lang):
    """Description pour les moteurs : titre, prix, département si le titre ne le dit pas, puis l'agence et son téléphone s'il reste de la place (160 caractères)."""
    P = _P[lang]; vente = f["transaction"] == "vente"
    d = f"{h}. {pr}" + (P["frais"] if vente and f["prix"] else "") + "."
    lieu = f"{f['departement_nom']}, {P['sud']}." if f["departement_nom"] and f["departement_nom"] not in h else ""
    ag, tel = P["desc_meta"]
    for bout in (lieu, f"{ag}, {tel}.", f"LOTIER Immobilier, {tel}.", "LOTIER Immobilier."):
        if bout and not (bout.startswith("LOTIER") and "LOTIER" in d) and len(d) + 1 + len(bout) <= 160: d += " " + bout
    return d.replace("..", ".")

def proches(g, a, f, dispo, lang, p3, n=4):
    """Liens vers les autres fiches traduites : même transaction, même commune d'abord, puis les plus proches (40 km au plus), le même genre de bien en tête."""
    geo, dist, e = g["geo"], g["distance_km"], g["e"]; ici = geo(f["ville"], f["departement"]); cat = g["categorie_bien"](a); out = []
    for b in g["ann"]:
        if b["id"] == a["id"] or b["type"] != a["type"] or lang not in dispo.get(b["id"], []): continue
        fb = g["faits_annonce"](b); la = geo(fb["ville"], fb["departement"]); km = 0 if fb["ville"] == f["ville"] else dist(ici, la) if ici and la else 999
        if km <= 40: out.append((g["categorie_bien"](b) != cat, km, b["id"], b, fb))
    if not out: return ""
    tr = charger(g["ROOT"])["annonces"]
    li = "".join(f'<li><a class="text-link" href="{p3}{lang}/annonces/{b["id"]}/">{e((tr[b["id"]][lang].get("titre") or titre(fb, lang)))}</a>, {e(prix(b, g["_price"](b), lang))}</li>' for _, _, _, b, fb in sorted(out, key=lambda x: x[:3])[:n])
    return f'<section class="ann-card" aria-labelledby="ann-h-proches"><h2 id="ann-h-proches">{_P[lang]["proches_h"]}</h2><ul>{li}</ul></section>'

def tel_int(t):
    """« 06 51 45 06 63 » -> « +33 6 51 45 06 63 » : le numéro se compose tel quel depuis l'étranger."""
    return "+33 " + t[1:].strip() if t.startswith("0") else t

def prix(a, fr_price, lang):
    P = _P[lang]
    loc = a["type"] == "location"
    if "sur demande" in fr_price: return P["dem_loyer"] if loc else P["dem"]
    n = f"{a['prix']:,.0f}"
    if lang == "en": return f"€{n}" + (" per month" if loc else "")
    return f"{n.replace(',', '.')} €" + (" al mes" if loc else "")

def _lien_langue(code, url, actuelle=None):
    cur = ' aria-current="true"' if code == actuelle else ""
    return f'<a class="ann-lang" lang="{code}" hreflang="{code}" href="{url}" title="{_NOMS[code]}"{cur}>{SVG[code]}<span class="sr-only">{_NOMS[code]}</span></a>'

def barre_langues(a_id, SITE_PATH_PREFIX, langues, actuelle="fr"):
    """Rangée de drapeaux : {chemin relatif à la racine}. Lien vers la fiche française + les traductions disponibles."""
    items = [("fr", f"{SITE_PATH_PREFIX}annonces/{a_id}/")] + [(l, f"{SITE_PATH_PREFIX}{l}/annonces/{a_id}/") for l in langues]
    return '<nav class="ann-langs" aria-label="Langue / Language / Idioma">' + "".join(_lien_langue(c, u, actuelle) for c, u in items) + '</nav>'

def disponibles(g):
    """{id annonce: [langues]} pour les annonces dont la traduction correspond encore au texte français."""
    store = charger(g["ROOT"]); tr = store.get("annonces", {}); out = {}
    for a in g["ann"]:
        if a.get("description_html") is None: continue
        desc, mentions = unites(g, a)
        t = tr.get(a["id"]) or {}
        if t.get("cle") == cle(desc, mentions) and any(t.get(l) for l in LANGS): out[a["id"]] = [l for l in LANGS if t.get(l)]
    return out

def generer(g):
    """Appelé en fin de build_annonces.py avec son espace de noms (`globals()`)."""
    ROOT, SITE, e, shell, ann = g["ROOT"], g["SITE"], g["e"], g["shell"], g["ann"]
    store = charger(ROOT); glos = store.get("glossaire", {}); tr = store.get("annonces", {})
    _detail = [a for a in ann if a.get("description_html") is not None]
    ids = {a["id"] for a in _detail}
    for lang in LANGS:                                                 # purge : fiches disparues ou traduction périmée
        base = f"{ROOT}/{lang}/annonces"
        if os.path.isdir(base):
            import shutil
            for d in os.listdir(base):
                if os.path.isdir(f"{base}/{d}"): shutil.rmtree(f"{base}/{d}", ignore_errors=True)
    dispo = disponibles(g)
    urls = []
    for a in _detail:
        for lang in dispo.get(a["id"], []):
            page(g, a, lang, tr[a["id"]][lang], glos, dispo[a["id"]], dispo)
            urls.append((f"{SITE}/{lang}/annonces/{a['id']}/", lang))
    # plan du site : on retire les anciennes entrées puis on ajoute les fiches traduites
    sm = f"{ROOT}/sitemap.xml"
    if os.path.exists(sm):
        s = open(sm, encoding="utf-8").read()
        s = re.sub(r"  <url>\s*<loc>[^<]*/(?:en|es)/annonces/[^<]*</loc>.*?</url>\n", "", s, flags=re.S)
        maj = g["dates_annonces"]()
        add = "".join(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{(maj.get(u.rstrip('/').split('/')[-1], {}) or {}).get('maj') or ''}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.5</priority>\n  </url>\n" for u, _ in urls)
        add = add.replace("    <lastmod></lastmod>\n", "")
        s = s.replace("</urlset>", add + "</urlset>")
        open(sm, "w", encoding="utf-8").write(s)
    attente = os.environ.get("I18N_ATTENTE")           # liste des annonces à traduire (texte français + empreinte), pour la prochaine séance de traduction
    if attente:
        out = {}
        for a in _detail:
            if a["id"] in dispo and len(dispo[a["id"]]) == len(LANGS): continue
            d_, m_ = unites(g, a); out[a["id"]] = {"cle": cle(d_, m_), "desc": d_, "mentions": m_}
        json.dump(out, open(attente, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    import langues                                                     # pages essentielles (accueil, vente, location…) et page des annonces traduites
    langues.generer(); langues.page_annonces(g, dispo); langues.sitemap()
    print(f"{len(urls)} fiches traduites générées ({sum(1 for v in dispo.values() if 'en' in v)} en anglais, {sum(1 for v in dispo.values() if 'es' in v)} en espagnol) ; {len(_detail) - len(dispo)} à traduire")
    return dispo

def unites(g, a):
    """Texte libre à traduire : (description HTML, liste de mentions légales). Même traitement typographique que la fiche française."""
    NB = g["NB"]
    desc, mentions = g["_separe_mentions"](a.get("description_html") or "")
    desc = re.sub(r"(?<=\d)\s?m2\b", NB + "m²", desc, flags=re.I)
    desc = re.sub(r"(?<=\d)\s?EUR\b", NB + "€", desc)
    return desc, list(mentions or [])

def page(g, a, lang, t, glos, langues, dispo):
    ROOT, SITE, e, shell = g["ROOT"], g["SITE"], g["e"], g["shell"]
    P = _P[lang]; p3 = "../../../"
    import langues as LG
    chemin = f"{lang}/annonces/{a['id']}/"; lien = lambda s, rang=LANGS.index(lang): p3 + LG.SLUG[s][rang]
    fa = g["faits_annonce"](a); court = t.get("titre") or titre(fa, lang); h1 = t.get("titre") or titre(fa, lang, plus=True); ville = ville_en(a["ville"], lang)
    pr = prix(a, g["_price"](a), lang)
    loc = a["type"] == "location"
    photos = a.get("photos") or ([a["photo"]] if a.get("photo") else [])
    gallery = g["galerie"](photos, h1, loc, p3, lang)
    facts = []
    if a.get("surface"): facts.append(_mil(a["surface"], lang) + " m²")
    if a.get("chambres"): facts.append(f"{a['chambres']} " + P["ch"][1 if a["chambres"] > 1 else 0])
    if a.get("sdb"): facts.append(f"{a['sdb']} " + P["sdb"][1 if a["sdb"] > 1 else 0])
    facts_html = "".join(f"<li>{e(f)}</li>" for f in facts)
    # caractéristiques
    grp = ""; LOGT = fa["schema"] in ("Apartment", "House"); SURF = {"Surface habitable": "Surface du terrain" if fa["type_bien"] == "Terrain" else "Surface"}
    for b in a.get("blocs") or []:
        lignes = [(k if LOGT else SURF.get(k, k), v) for k, v in b["lignes"] if k != "Détails procédures" and not (k == "Secteur" and v.strip().lower() in ("oui", "ville", "bus"))]
        if not lignes: continue
        dl = "".join(f"<div><dt>{e(tv(glos, k, lang))}</dt><dd>{e(tv(glos, v, lang))}</dd></div>" for k, v in lignes)
        grp += f'<div class="ann-carac-grp"><h3>{e(tv(glos, b["titre"], lang))}</h3><dl>{dl}</dl></div>'
    carac = f'<section class="ann-card ann-carac" aria-labelledby="ann-h-carac"><h2 id="ann-h-carac">{P["carac_h"]}</h2><div class="ann-carac-grid">{grp}</div></section>' if grp else ""
    desc = re.sub(r"\s+[-–]\s*(?=</(?:li|p)>)", "", t.get("desc") or "")      # tiret resté seul en fin de phrase
    bref = f'<section class="ann-card ann-bref" aria-labelledby="ann-h-bref"><h2 id="ann-h-bref">{P["bref_h"]}</h2><p>{e(en_bref(g, a, fa, glos, lang, court))}</p></section>'
    desc_bloc = f'<section class="ann-card ann-desc" aria-labelledby="ann-h-desc"><h2 id="ann-h-desc">{P["desc_h"]}</h2>{desc if desc else "<p class=\"muted\">" + P["sans_desc"] + "</p>"}</section>'
    # énergie
    en = a.get("energie") or {}
    lignes_en = []
    if (en.get("dpe") or {}).get("classe"): lignes_en.append(f"<li>{P['dpe']}: <strong>{e(en['dpe']['classe'])}</strong> ({en['dpe'].get('valeur')} kWh/m²/{'year' if lang == 'en' else 'año'})</li>")
    if (en.get("ges") or {}).get("classe"): lignes_en.append(f"<li>{P['ges']}: <strong>{e(en['ges']['classe'])}</strong> ({en['ges'].get('valeur')} kg CO₂/m²/{'year' if lang == 'en' else 'año'})</li>")
    if en.get("depenses_min") and en.get("depenses_max"):
        a_, b_ = (f"€{en['depenses_min']:,}", f"€{en['depenses_max']:,}") if lang == "en" else (f"{en['depenses_min']:,} €".replace(",", "."), f"{en['depenses_max']:,} €".replace(",", "."))
        d = en.get("prix_energies") or ""
        lignes_en.append(f"<li>{P['depenses']}: {P['entre'].format(a=a_, b=b_)}" + (f" ({P['prix_ref'].format(d=e(d))})" if d else "") + "</li>")
    if g["mention_energivore"](fa): lignes_en.append("<li><strong>" + (f"Home with excessive energy consumption: class {max(fa['dpe'] or '', fa['ges'] or '')}" if lang == "en" else f"Vivienda con consumo energético excesivo: clase {max(fa['dpe'] or '', fa['ges'] or '')}") + "</strong></li>")
    energie = f'<section class="ann-card" aria-labelledby="ann-h-en"><h2 id="ann-h-en">{P["energie_h"]}</h2><ul>{"".join(lignes_en)}</ul></section>' if lignes_en else ""
    mentions = [re.sub(r"\s+[-–]\s*$", "", m) for m in (t.get("mentions") or [])]
    legal = f'<section class="ann-card ann-legal" aria-labelledby="ann-h-legal"><h2 id="ann-h-legal">{P["legal_h"]}</h2><ul>{"".join(f"<li>{e(m)}</li>" for m in mentions)}</ul></section>' if mentions else ""
    notes = "".join(f"<li>{e(note(glos, m, lang))}</li>" for m in (a.get("mentions_prix") or []))
    ref = f'<p class="ann-ref muted small">{P["ref"]} {e(a["reference"])}</p>' if a.get("reference") else ""
    # agent
    ag = a.get("agent") or {}; tel = g["_tel"](ag.get("telephone"))
    if ag.get("nom"):
        fiche = g["_fiche_agent"](ag)
        nom_aff = f'{fiche["prenom"]} {fiche["nom"]}' if fiche else g["_nom"](ag["nom"])
        prenom = nom_aff.split(" ")[0]
        appel = f'<a class="btn btn-gold btn-lg btn-block mag ann-call" href="tel:{tel[1]}">{g["PH"]}<span class="ann-call-txt"><span>{P["appeler"].format(p=e(prenom))}</span><strong>{tel_int(tel[0])}</strong></span></a>' if tel else ""
        mail = f'<a class="ann-mail" href="mailto:{e(ag["email"])}">{e(ag["email"])}</a>' if ag.get("email") else ""
        ava = (f'<img src="{p3}{e(fiche["photo"])}" alt="{e(nom_aff)}" width="96" height="96" loading="lazy">' if fiche and fiche.get("photo") else e(g["_initiales"](nom_aff)))
        agent = (f'<div class="ann-agent"><span class="ann-ava" aria-hidden="true">{ava}</span><div><strong>{e(nom_aff)}</strong><span class="muted small">{P["contact_h"]}</span></div></div>\n            {appel}\n            {mail}\n'
                 f'            <a class="btn btn-ghost btn-lg btn-block mag" href="{lien('contact')}">{P["contact_ag"]}</a>')
    else:
        agent = f'<a class="btn btn-gold btn-lg btn-block mag" href="{lien('contact')}">{P["contact_ag"]}</a>\n            <a class="btn btn-ghost btn-lg btn-block mag" href="tel:{g["PHONE_TEL"]}">{g["PH"]}+33 4 67 11 28 31</a>'
    fr_url = f"{SITE}/annonces/{a['id']}/"
    barre = barre_langues(a["id"], p3, langues, actuelle=lang)
    lead = f"<strong>{e(pr)}</strong> · {e(ville)}" + (f" ({fa['cp']}), {e(fa['departement_nom'])}" if fa["cp"] and fa["departement_nom"] else "") + ((" · " + " · ".join(e(f) for f in facts)) if facts else "")
    body = f'''    <section class="page-hero ann-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="{LG.T[lang]["crumb"]}"><a href="{lien('home')}">{P["home"]}</a><span aria-hidden="true">/</span><a href="{lien('listings')}">{P["liste"]}</a><span aria-hidden="true">/</span><span aria-current="page">{e(ville)}</span></nav>
        <h1 class="display page-title ann-title">{e(h1)}</h1>
        <p class="lead">{lead}</p>
        {barre}
      </div>
    </section>
    <section class="section container ann-detail">
      <div class="ann-layout">
        <div class="ann-left">
          {gallery}
          {bref}
          {desc_bloc}
          {carac}
          {energie}
          {legal}
          {proches(g, a, fa, dispo, lang, p3)}
          <section class="ann-card ann-trad" aria-labelledby="ann-h-trad"><h2 id="ann-h-trad">{P["avis_h"]}</h2><p>{P["avis"]} <a class="text-link" href="{p3}annonces/{a['id']}/" hreflang="fr" lang="fr">{P["voir_fr"]}</a></p></section>
        </div>
        <aside class="ann-side">
          <div class="glass ann-box">
            <span class="ann-label">{P["t_loyer"] if loc else P["t_prix"]}</span>
            <span class="price">{e(pr)}</span>
            {f'<ul class="ann-notes">{notes}</ul>' if notes else ''}
            {ref}
            <ul class="ann-facts">{facts_html}</ul>
            {agent}
            <p class="muted small">{P["agence"]}</p>
          </div>
        </aside>
      </div>
      <p style="margin-top:28px"><a class="text-link" href="{lien('listings')}">{P["retour"]}</a></p>
    </section>'''
    url = f"{SITE}/{lang}/annonces/{a['id']}/"
    d = meta(court, pr, fa, lang)
    node = {"@context": "https://schema.org", "@type": ["RealEstateListing", "WebPage"], "@id": url + "#annonce", "url": url, "name": h1, "inLanguage": lang,
            "description": re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", " ", desc))).strip()[:300] or d, "identifier": a.get("reference") or None,
            "image": [f"{SITE}/{ph}" for ph in photos], "about": {"@type": "Place", "address": g["_adresse"](fa)}, "isPartOf": {"@id": SITE + "/#website"},
            "translationOfWork": {"@id": fr_url + "#annonce"}}
    if a.get("prix") and not (a["type"] == "vente" and a["prix"] < 1000):
        node["offers"] = {"@type": "Offer", "priceCurrency": "EUR", "price": a["prix"], "availability": "https://schema.org/InStock", "seller": {"@id": SITE + "/#agence"}}
    bien = {"@type": fa["schema"], "name": h1, "address": g["_adresse"](fa)}
    if LOGT and a.get("surface"): bien["floorSize"] = {"@type": "QuantitativeValue", "value": a["surface"], "unitCode": "MTK"}
    if LOGT: bien.update({x: y for x, y in (("numberOfRooms", fa["pieces"]), ("numberOfBedrooms", fa["chambres"]), ("numberOfBathroomsTotal", fa["salles_eau"])) if y})
    node["mainEntity"] = bien
    node = {k: v for k, v in node.items() if v is not None}
    pris = _VUS.setdefault(lang, set()); t_seo = next((x for x in (court, h1, f"{court}, {pr}") if x not in pris), f"{court}, {pr}"); pris.add(t_seo)
    alt = [("fr", fr_url)] + [(l, f"{SITE}/{l}/annonces/{a['id']}/") for l in langues] + [("x-default", fr_url)]
    os.makedirs(f"{ROOT}/{lang}/annonces/{a['id']}", exist_ok=True)
    open(f"{ROOT}/{lang}/annonces/{a['id']}/index.html", "w", encoding="utf-8").write(shell(p3, t_seo + (" | LOTIER" if len(t_seo) <= 56 else ""), d, f"{lang}/annonces/{a['id']}/", body, [node],
         photos[0] if photos else "assets/og-lotier.jpg", kind="agence", lang=lang, alternates=alt,
         header_html=LG.header_i18n(lang, chemin, alt), footer_html=LG.footer_i18n(lang, chemin), widgets=False).replace("Aller au contenu", LG.T[lang]["skip"]))
