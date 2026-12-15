# -*- coding: utf-8 -*-
"""Fiches d'annonces traduites (anglais, espagnol) : /en/annonces/<id>/ et /es/annonces/<id>/.

Les libellés (caractéristiques, titres de blocs, valeurs usuelles) viennent d'un glossaire commun ; le titre est composé par règle à partir des
faits de la fiche (rien d'inventé) ; seul le texte libre (description et mentions) est traduit, annonce par annonce, dans data/annonces-i18n.json.
Une traduction n'est utilisée que si le texte français n'a pas changé depuis (empreinte « cle ») : sinon la fiche reste en français seule,
sans drapeau, jusqu'à la prochaine traduction. `python3 scripts/generateur/annonces_i18n.py --a-traduire` liste ces annonces."""
import os, re, json, hashlib, html as _h

LANGS = ("en", "es")
_P = {
    "en": dict(nom="English", loc="en_GB", home="Home", liste="Our listings", t_prix="PRICE", t_loyer="RENT", dem="Price on request", par_mois=" per month",
               avis_h="Translated by AI", avis="This page was translated from our French listing by artificial intelligence, for convenience. It may contain errors: the French version prevails.", voir_fr="Read the French listing",
               desc_h="Description", sans_desc="Please contact us to receive the full description of this property.", carac_h="Details", energie_h="Energy performance",
               dpe="Energy class", ges="Climate class (greenhouse gases)", depenses="Estimated annual energy costs", entre="between {a} and {b}", prix_ref="prices of {d}",
               legal_h="Legal information", ref="Ref.", appeler="Call {p}", contact_ag="Contact the agency", contact_h="Your LOTIER Immobilier contact",
               retour="← All listings (in French)", agence="Listing offered by LOTIER Immobilier.", autre="Also available in",
               ch=("bedroom", "bedrooms"), sdb=("shower or bathroom", "shower or bathrooms"), sale="for sale", rent="for rent", dans="in", piece="{n}-room ",
               desc_meta="{h1}. Listing by LOTIER Immobilier, real estate agency in Béziers, Narbonne, Carcassonne, Montpellier and Nîmes.",
               types={"Appartement": "Apartment", "Maison": "House", "Immeuble": "Building", "Terrain": "Plot of land", "Local commercial": "Commercial premises",
                      "Bureaux": "Offices", "Parking": "Parking space", "Fonds de commerce": "Business", "Studio": "Studio", "Garage": "Garage", "Grange": "Barn"},
               bien="Property"),
    "es": dict(nom="Español", loc="es_ES", home="Inicio", liste="Nuestros anuncios", t_prix="PRECIO", t_loyer="ALQUILER", dem="Precio a consultar", par_mois=" al mes",
               avis_h="Traducido por IA", avis="Esta página ha sido traducida por inteligencia artificial a partir de nuestro anuncio en francés, a título informativo. Puede contener errores: prevalece la versión francesa.", voir_fr="Ver el anuncio en francés",
               desc_h="Descripción", sans_desc="Contáctenos para recibir la descripción completa de este inmueble.", carac_h="Características", energie_h="Eficiencia energética",
               dpe="Clase energética", ges="Clase climática (gases de efecto invernadero)", depenses="Coste energético anual estimado", entre="entre {a} y {b}", prix_ref="precios de {d}",
               legal_h="Información legal", ref="Ref.", appeler="Llamar a {p}", contact_ag="Contactar con la agencia", contact_h="Su contacto en LOTIER Immobilier",
               retour="← Todos los anuncios (en francés)", agence="Anuncio ofrecido por LOTIER Immobilier.", autre="También disponible en",
               ch=("dormitorio", "dormitorios"), sdb=("cuarto de baño o ducha", "cuartos de baño o ducha"), sale="en venta", rent="en alquiler", dans="en", piece="de {n} estancias ",
               desc_meta="{h1}. Anuncio de LOTIER Immobilier, agencia inmobiliaria en Béziers, Narbona, Carcasona, Montpellier y Nîmes.",
               types={"Appartement": "Apartamento", "Maison": "Casa", "Immeuble": "Edificio", "Terrain": "Terreno", "Local commercial": "Local comercial",
                      "Bureaux": "Oficinas", "Parking": "Plaza de aparcamiento", "Fonds de commerce": "Negocio (fondo de comercio)", "Studio": "Estudio", "Garage": "Garaje", "Grange": "Granero"},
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

def _num(v, lang):
    v = re.sub(r"\s*/\s*mois\b", " / month" if lang == "en" else " / mes", v)
    v = re.sub(r"€\s*/\s*an\b", "€ / year" if lang == "en" else "€ / año", v)
    if lang == "es": v = re.sub(r"(?<=\d)\.(?=\d)", ",", v)
    return v

def tv(glos, v, lang):
    """Valeur ou libellé : glossaire d'abord, puis nombres et unités ; un nom propre (commune, quartier) reste tel quel."""
    v = (v or "").strip()
    g = glos.get(v)
    if g and g.get(lang): return g[lang]
    return _num(v, lang)

_NOTE = re.compile(r"^Charges comprises, dont (\d[\d\s.,]*) € de (forfait de charges|provisions sur charges|charges récupérables)$")
_NOTE_T = {"en": {"forfait de charges": "flat-rate charges", "provisions sur charges": "service charge advance", "charges récupérables": "recoverable charges"},
           "es": {"forfait de charges": "gastos a tanto alzado", "provisions sur charges": "provisión de gastos", "charges récupérables": "gastos repercutibles"}}
def note(glos, n, lang):
    m = _NOTE.match(n.strip())
    if m:
        if lang == "en": return f"Charges included, of which €{m.group(1).strip()} for {_NOTE_T['en'][m.group(2)]}"
        return f"Gastos incluidos, de los cuales {m.group(1).strip()} € en concepto de {_NOTE_T['es'][m.group(2)]}"
    return tv(glos, n, lang)

def titre(f, lang):
    P = _P[lang]; t = f.get("type_bien")
    nom = P["types"].get(t) or P["bien"]
    pieces = f.get("pieces"); surf = f.get("surface")
    s = f"{round(surf)}\u00a0m²" if surf else ""
    ville = f.get("ville") or ""; vente = f["transaction"] == "vente"
    pieces_ok = bool(pieces and pieces > 1 and t in ("Appartement", "Maison"))
    if lang == "en":
        t1 = (f"{pieces}-room {nom.lower()}" if pieces_ok else nom)
        t1 = t1[0].upper() + t1[1:]
        return t1 + (f", {s}" if s else "") + f" {P['sale'] if vente else P['rent']}" + (f" in {ville}" if ville else "")
    t1 = nom + (f" de {pieces} estancias" if pieces_ok else "") + ((f" y {s}" if pieces_ok else f" de {s}") if s else "")
    return t1 + f" {P['sale'] if vente else P['rent']}" + (f" en {ville}" if ville else "")

def prix(a, fr_price, lang):
    P = _P[lang]
    if fr_price.startswith("Prix sur demande"): return P["dem"]
    n = f"{a['prix']:,.0f}"
    loc = a["type"] == "location"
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
            page(g, a, lang, tr[a["id"]][lang], glos, dispo[a["id"]])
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

def page(g, a, lang, t, glos, langues):
    ROOT, SITE, e, shell = g["ROOT"], g["SITE"], g["e"], g["shell"]
    P = _P[lang]; p3 = "../../../"
    fa = g["faits_annonce"](a); h1 = titre(fa, lang)
    pr = prix(a, g["_price"](a), lang)
    loc = a["type"] == "location"
    photos = a.get("photos") or ([a["photo"]] if a.get("photo") else [])
    gallery = g["galerie"](photos, h1, loc, p3)
    facts = []
    if a.get("surface"): facts.append((f"{a['surface']:g}" if lang == "en" else f"{a['surface']:g}".replace(".", ",")) + " m²")
    if a.get("chambres"): facts.append(f"{a['chambres']} " + P["ch"][1 if a["chambres"] > 1 else 0])
    if a.get("sdb"): facts.append(f"{a['sdb']} " + P["sdb"][1 if a["sdb"] > 1 else 0])
    facts_html = "".join(f"<li>{e(f)}</li>" for f in facts)
    # caractéristiques
    grp = ""
    for b in a.get("blocs") or []:
        lignes = [(k, v) for k, v in b["lignes"] if k != "Détails procédures"]
        if not lignes: continue
        dl = "".join(f"<div><dt>{e(tv(glos, k, lang))}</dt><dd>{e(tv(glos, v, lang))}</dd></div>" for k, v in lignes)
        grp += f'<div class="ann-carac-grp"><h3>{e(tv(glos, b["titre"], lang))}</h3><dl>{dl}</dl></div>'
    carac = f'<section class="ann-card ann-carac" aria-labelledby="ann-h-carac"><h2 id="ann-h-carac">{P["carac_h"]}</h2><div class="ann-carac-grid">{grp}</div></section>' if grp else ""
    desc = t.get("desc") or ""
    desc_bloc = f'<section class="ann-card ann-desc" aria-labelledby="ann-h-desc"><h2 id="ann-h-desc">{P["desc_h"]}</h2>{desc if desc else "<p class=\"muted\">" + P["sans_desc"] + "</p>"}</section>'
    # énergie
    en = a.get("energie") or {}
    lignes_en = []
    if (en.get("dpe") or {}).get("classe"): lignes_en.append(f"<li>{P['dpe']} : <strong>{e(en['dpe']['classe'])}</strong> ({en['dpe'].get('valeur')} kWh/m²/{'year' if lang == 'en' else 'año'})</li>")
    if (en.get("ges") or {}).get("classe"): lignes_en.append(f"<li>{P['ges']} : <strong>{e(en['ges']['classe'])}</strong> ({en['ges'].get('valeur')} kg CO₂/m²/{'year' if lang == 'en' else 'año'})</li>")
    if en.get("depenses_min") and en.get("depenses_max"):
        a_, b_ = (f"€{en['depenses_min']:,}", f"€{en['depenses_max']:,}") if lang == "en" else (f"{en['depenses_min']:,} €".replace(",", "."), f"{en['depenses_max']:,} €".replace(",", "."))
        d = en.get("prix_energies") or ""
        lignes_en.append(f"<li>{P['depenses']} : {P['entre'].format(a=a_, b=b_)}" + (f" ({P['prix_ref'].format(d=e(d))})" if d else "") + "</li>")
    energie = f'<section class="ann-card" aria-labelledby="ann-h-en"><h2 id="ann-h-en">{P["energie_h"]}</h2><ul>{"".join(lignes_en)}</ul></section>' if lignes_en else ""
    mentions = t.get("mentions") or []
    legal = f'<section class="ann-card ann-legal" aria-labelledby="ann-h-legal"><h2 id="ann-h-legal">{P["legal_h"]}</h2><ul>{"".join(f"<li>{e(m)}</li>" for m in mentions)}</ul></section>' if mentions else ""
    notes = "".join(f"<li>{e(note(glos, m, lang))}</li>" for m in (a.get("mentions_prix") or []))
    ref = f'<p class="ann-ref muted small">{P["ref"]} {e(a["reference"])}</p>' if a.get("reference") else ""
    # agent
    ag = a.get("agent") or {}; tel = g["_tel"](ag.get("telephone"))
    if ag.get("nom"):
        fiche = g["_fiche_agent"](ag)
        nom_aff = f'{fiche["prenom"]} {fiche["nom"]}' if fiche else g["_nom"](ag["nom"])
        prenom = nom_aff.split(" ")[0]
        appel = f'<a class="btn btn-gold btn-lg btn-block mag ann-call" href="tel:{tel[1]}">{g["PH"]}<span class="ann-call-txt"><span>{P["appeler"].format(p=e(prenom))}</span><strong>{tel[0]}</strong></span></a>' if tel else ""
        mail = f'<a class="ann-mail" href="mailto:{e(ag["email"])}">{e(ag["email"])}</a>' if ag.get("email") else ""
        ava = (f'<img src="{p3}{e(fiche["photo"])}" alt="{e(nom_aff)}" width="96" height="96" loading="lazy">' if fiche and fiche.get("photo") else e(g["_initiales"](nom_aff)))
        agent = (f'<div class="ann-agent"><span class="ann-ava" aria-hidden="true">{ava}</span><div><strong>{e(nom_aff)}</strong><span class="muted small">{P["contact_h"]}</span></div></div>\n            {appel}\n            {mail}\n'
                 f'            <a class="btn btn-ghost btn-lg btn-block mag" href="{p3}contact/">{P["contact_ag"]}</a>')
    else:
        agent = f'<a class="btn btn-gold btn-lg btn-block mag" href="{p3}contact/">{P["contact_ag"]}</a>\n            <a class="btn btn-ghost btn-lg btn-block mag" href="tel:{g["PHONE_TEL"]}">{g["PH"]}{g["PHONE_DISPLAY"]}</a>'
    fr_url = f"{SITE}/annonces/{a['id']}/"
    barre = barre_langues(a["id"], p3, langues, actuelle=lang)
    lead = f"<strong>{e(pr)}</strong> · {e(a['ville'])}" + ((" · " + " · ".join(e(f) for f in facts)) if facts else "")
    body = f'''    <section class="page-hero ann-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Breadcrumb"><a href="{p3}index.html">{P["home"]}</a><span aria-hidden="true">/</span><a href="{p3}nos-annonces/">{P["liste"]}</a><span aria-hidden="true">/</span><span aria-current="page">{e(a["ville"])}</span></nav>
        <h1 class="display page-title ann-title">{e(h1)}</h1>
        <p class="lead">{lead}</p>
        {barre}
      </div>
    </section>
    <section class="section container ann-detail">
      <div class="ann-layout">
        <div class="ann-left">
          {gallery}
          <section class="ann-card ann-trad" aria-labelledby="ann-h-trad"><h2 id="ann-h-trad">{P["avis_h"]}</h2><p>{P["avis"]} <a class="text-link" href="{p3}annonces/{a['id']}/" hreflang="fr" lang="fr">{P["voir_fr"]}</a></p></section>
          {desc_bloc}
          {carac}
          {energie}
          {legal}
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
      <p style="margin-top:28px"><a class="text-link" href="{p3}nos-annonces/">{P["retour"]}</a></p>
    </section>'''
    url = f"{SITE}/{lang}/annonces/{a['id']}/"
    d = P["desc_meta"].format(h1=h1)
    node = {"@context": "https://schema.org", "@type": ["RealEstateListing", "WebPage"], "@id": url + "#annonce", "url": url, "name": h1, "inLanguage": lang,
            "description": re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", " ", desc))).strip()[:300] or d, "identifier": a.get("reference") or None,
            "image": [f"{SITE}/{ph}" for ph in photos], "about": {"@type": "Place", "address": g["_adresse"](fa)}, "isPartOf": {"@id": SITE + "/#website"},
            "translationOfWork": {"@id": fr_url + "#annonce"}}
    if a.get("prix") and not (a["type"] == "vente" and a["prix"] < 1000):
        node["offers"] = {"@type": "Offer", "priceCurrency": "EUR", "price": a["prix"], "availability": "https://schema.org/InStock", "seller": {"@id": SITE + "/#agence"}}
    node = {k: v for k, v in node.items() if v is not None}
    alt = [("fr", fr_url)] + [(l, f"{SITE}/{l}/annonces/{a['id']}/") for l in langues] + [("x-default", fr_url)]
    os.makedirs(f"{ROOT}/{lang}/annonces/{a['id']}", exist_ok=True)
    open(f"{ROOT}/{lang}/annonces/{a['id']}/index.html", "w", encoding="utf-8").write(shell(p3, f"{h1} | LOTIER Immobilier", d, f"{lang}/annonces/{a['id']}/", body, [node],
         photos[0] if photos else "assets/og-lotier.jpg", kind="agence", lang=lang, alternates=alt))
