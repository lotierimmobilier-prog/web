# -*- coding: utf-8 -*-
"""Page « Nos annonces » : toutes les annonces de data/annonces.json, avec filtres (vente/location, ville)."""
import os, json
from common import *
import fiche_ui as F
from common import _nice_title, _price
prefix = "../"

ann = load_annonces()
os.makedirs(f"{ROOT}/nos-annonces", exist_ok=True)
nb_v = sum(1 for a in ann if a["type"] == "vente"); nb_l = len(ann) - nb_v
import collections as _co
villes = sorted({a["ville"] for a in ann if a["ville"]})
PUB = ('<div class="ann-pub" data-ann-pub hidden><p class="ann-pub-label">Publicité</p>'
       '<ins class="adsbygoogle" style="display:block" data-ad-format="fluid" data-ad-layout-key="-5e+dk-15-ft+10u" '
       'data-ad-client="ca-pub-7116195042010490" data-ad-slot="8965979316"></ins></div>')   # affichée seulement après consentement (js/main.js)
_cartes = [annonce_card(a, prefix) for a in ann]
if len(_cartes) > 4: _cartes.insert(4, PUB)
cards = "".join(_cartes) if ann else '<p class="muted">Aucune annonce publiée pour le moment. <a class="text-link" href="../contact/">Contactez-nous</a> pour connaître nos biens à venir.</p>'
nb_biens = _co.Counter(categorie_bien(a) for a in ann)
nb_deps = _co.Counter(departement(a) for a in ann)
opts_ville = "".join(f'<option value="{e(v)}" data-dep="{e(departement(next(x for x in ann if x["ville"] == v)))}">{e(v)}</option>' for v in villes)
opts_bien = "".join(f'<option value="{k}">{e(lib)} ({nb_biens[k]})</option>' for k, lib in BIENS_LIBELLES.items() if nb_biens.get(k))
opts_dep = "".join(f'<option value="{c}">{e(nom)} ({c}) · {nb_deps[c]}</option>' for c, nom in DEPARTEMENTS.items() if nb_deps.get(c))
_liens_pages = liens_annonces(prefix)
_par_com = _co.Counter(a["ville"] for a in ann if a["ville"])
_tetes = sorted(_par_com, key=lambda v: (-_par_com[v], v))[:5]
_ou_biens = ", ".join(f"{v}\u00a0({_par_com[v]})" for v in _tetes)
_accroche = f"{nb_v} biens à vendre et {nb_l} à louer : {_ou_biens} et {len(_par_com) - len(_tetes)} autres communes de l'Aude, du Gard et de l'Hérault. Un bien vous intéresse ? Un conseiller vous rappelle." if len(_par_com) > 6 else f"{nb_v} biens à vendre et {nb_l} à louer. Un bien vous intéresse ? Un conseiller vous rappelle."
_desc_liste = f"{nb_v} biens à vendre et {nb_l} à louer avec LOTIER Immobilier : {', '.join(_tetes[:4])} et {len(_par_com) - 4} autres communes. Maisons, appartements, terrains, locaux." if len(_par_com) > 6 else "Annonces de vente et de location de LOTIER Immobilier dans l'Aude, le Gard et l'Hérault : appartements, maisons, locaux, terrains."
_par_ville = ('<nav class="ann-pages" aria-labelledby="t-pages"><h2 class="heading" id="t-pages">Chercher par type de bien et par ville</h2><div class="chip-links ann-par-ville">' + "".join(_liens_pages)
              + (f'<a class="chip-link" href="{PAGE_PRO}/">Locaux commerciaux et bureaux ({len(annonces_pro())})</a>' if annonces_pro() else "") + '</div></nav>') if _liens_pages else ""
body = f'''    <section class="page-hero ann-list-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="../index.html">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">Nos annonces</span></nav>
        <h1 class="display page-title">Nos annonces, <em class="gold-text">ventes et locations.</em></h1>
        <p class="lead">{e(_accroche)}</p>
      </div>
    </section>
    <section class="section container ann-list" aria-label="Annonces" data-annonces>
      <form class="ann-filtres" data-ann-form aria-label="Filtrer les annonces" onsubmit="return false">
        <div class="chip-links" role="group" aria-label="Vente ou location">
          <button type="button" class="chip-link is-on" data-ann-type-btn="" aria-pressed="true">Toutes ({len(ann)})</button>
          <button type="button" class="chip-link" data-ann-type-btn="vente" aria-pressed="false">À vendre ({nb_v})</button>
          <button type="button" class="chip-link" data-ann-type-btn="location" aria-pressed="false">À louer ({nb_l})</button>
        </div>
        <div class="ann-champs">
          <label><span>Type de bien</span><select data-ann-bien><option value="">Tous les biens</option>{opts_bien}</select></label>
          <label><span>Département</span><select data-ann-dep><option value="">Tous les départements</option>{opts_dep}</select></label>
          <label><span>Ville</span><select data-ann-city><option value="">Toutes les villes</option>{opts_ville}</select></label>
          <label><span>Budget min.</span><select data-ann-pmin disabled><option value="">Choisir vente ou location</option></select></label>
          <label><span>Budget max.</span><select data-ann-pmax disabled><option value="">Choisir vente ou location</option></select></label>
          <label><span>Trier par</span><select data-ann-sort><option value="">Sélection LOTIER</option><option value="prix-asc">Prix croissant</option><option value="prix-desc">Prix décroissant</option><option value="surf-desc">Surface décroissante</option></select></label>
        </div>
        <div class="ann-filtres-pied"><p class="muted small" data-ann-count aria-live="polite">{len(ann)} annonces</p><button type="button" class="text-link ann-reset" data-ann-reset hidden>Réinitialiser les filtres</button></div>
      </form>
      <h2 class="sr-only">Liste des annonces</h2>
      <div class="cards" data-ann-grid>{cards}
      </div>
      <p class="muted" data-ann-empty hidden>Aucune annonce ne correspond à ces critères. <button type="button" class="text-link ann-reset" data-ann-reset>Réinitialiser les filtres</button></p>
      {_par_ville}
      <p class="muted small" style="margin-top:24px">Prix en euros. Les honoraires, le DPE et les informations légales figurent sur chaque fiche.</p>
    </section>
    <section class="section container">
      <div class="glass cta-box">
        <div><h2>Vous êtes propriétaire ?</h2><p>Gestion locative, estimation, syndic : tarifs publiés et demande en ligne.</p>{liens_metiers("../", ["gestion", "estimation", "syndic"], ["beziers"], True)}</div>
      </div>
    </section>
    <section class="section container">
      <div class="glass cta-box">
        <div><h2>Vous ne trouvez pas votre bien ?</h2><p>Dites-nous ce que vous cherchez : nous vous prévenons dès qu'un bien correspond.</p></div>
        <div class="acts"><a class="btn btn-gold btn-lg mag" href="../contact/">Nous contacter {ARROW}</a><a class="btn btn-ghost btn-lg mag" href="tel:{PHONE_TEL}">{PH}{PHONE_DISPLAY}</a></div>
      </div>
    </section>'''
ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "@id": f"{SITE}/nos-annonces/#page", "url": f"{SITE}/nos-annonces/", "name": "Nos annonces immobilières",
       "inLanguage": "fr-FR", "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#agence"},
       "mainEntity": {"@type": "ItemList", "numberOfItems": len(ann), "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": titre_clair(a), "url": (f"{SITE}/annonces/{a['id']}/" if a.get("description_html") is not None else f"{SITE}/nos-annonces/")} for i, a in enumerate(ann)]}},
      breadcrumb_ld([("Accueil", SITE + "/"), ("Nos annonces", f"{SITE}/nos-annonces/")])]
open(f"{ROOT}/nos-annonces/index.html", "w", encoding="utf-8").write(shell(prefix, "Nos annonces immobilières : vente et location | LOTIER",
     _desc_liste,
     "nos-annonces/", body, ld, "assets/og-lotier.jpg", kind="agence"))
print(f"page annonces générée ({len(ann)} annonces)")


# ---------- Fiches détaillées : /annonces/<id>/ ----------
import html as _h, re as _re
def _clip(s, n):
    s = _re.sub(r"\s+", " ", s).strip()
    if len(s) <= n: return s
    cut = s[:n].rsplit(" ", 1)[0].rstrip(" ,;:.-")
    return cut + "\u2026"

def _plain(htmlstr): return _re.sub(r"\s+", " ", _h.unescape(_re.sub(r"<[^>]+>", " ", htmlstr or ""))).strip()

# ---- Outils d'affichage d'une fiche ----
NB = " "  # espace insécable

def _honoraires_du_texte(a):
    """Honoraires d'agence écrits par l'agent dans le descriptif (« Honoraires de l'agence : 400EUR »), quand la fiche n'a pas de champ dédié.
    Le texte est repris tel qu'écrit (typographie de l'euro seulement) : rien n'est calculé ni interprété (TTC, bénéficiaire, postes compris)."""
    t = _h.unescape(_re.sub(r"<[^>]+>", "\n", a.get("description_html") or ""))
    m = _re.search(r"Honoraires\s+(?:de\s+l[’']|d[’'])agence\s*:\s*([^\n]{1,160})", t, _re.I)
    if not m: return None
    v = m.group(1).strip()
    if not _re.match(r"^\s*(?:à partir de\s*)?\d", v, _re.I): return None          # pas un montant : on n'affiche rien
    v = _re.split(r"(?<=[\d€R\)])\s*(?:\.|;)\s|(?<=EUR)\s+(?=[A-ZÀ-Ý])|(?<=€)\s+(?=[A-ZÀ-Ý])", v)[0].strip().rstrip(".")   # s'arrête à la fin de la phrase
    return _re.sub(r"(\d)\s?(?:EUR|euros?)\b", lambda x: x.group(1) + NB + "€", v)

def _eur(t):
    """« 650EUR » -> « 650 € » (les descriptions Hektor écrivent EUR)."""
    return _re.sub(r"(\d)\s?EUR\b", lambda m: m.group(1) + NB + "€", t or "")

def _tel(t):
    """« 0651450663 » -> (« 06 51 45 06 63 », « +33651450663 »), ou None."""
    d = _re.sub(r"\D", "", t or "")
    if d.startswith("33") and len(d) == 11: d = "0" + d[2:]
    if len(d) != 10 or not d.startswith("0"): return None
    return " ".join(d[i:i + 2] for i in range(0, 10, 2)), "+33" + d[1:]

def _nom(n):
    """« BARBARA BOUBA » -> « Barbara Bouba » (prénoms composés compris)."""
    return " ".join("-".join(w.capitalize() for w in part.split("-")) for part in (n or "").strip().split())

def _fiche_agent(ag):
    """Retrouve l'agent (data/agents.json, issu de Collab) d'une annonce : par e-mail, sinon par nom. Rend sa fiche (photo, page) ou None."""
    try:
        liste = json.load(open(f"{ROOT}/data/agents.json", encoding="utf-8")).get("agents", [])
    except Exception:
        return None
    mail = (ag.get("email") or "").lower().strip()
    cle = " ".join(_unaccent((ag.get("nom") or "").lower()).split())
    for a in liste:
        if mail and a.get("email", "").lower() == mail: return a
    for a in liste:
        if cle and _unaccent(f'{a["prenom"]} {a["nom"]}'.lower()) == cle: return a
    return None

def _unaccent(s):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")

def _initiales(n):
    return "".join(w[0] for w in (n or "").split()[:2]).upper() or "L"

_LIEN = _re.compile(r"((?:https?://|www\.)[^\s<>()]*[^\s<>().,;:!?])")
def _liens(txt):
    """Texte brut -> HTML échappé, adresses web cliquables."""
    out, last = "", 0
    for m in _LIEN.finditer(txt):
        out += e(txt[last:m.start()]); u = m.group(1)
        href = u if u.startswith("http") else "https://" + u
        out += f'<a class="text-link" href="{e(href)}" target="_blank" rel="noopener noreferrer">{e(u)}</a>'
        last = m.end()
    return out + e(txt[last:])

# Paragraphes de la description qui sont des MENTIONS LÉGALES (honoraires, mandataire, risques) : ils vont dans leur propre bloc.
_LEGAL = _re.compile(r"^(honoraires|les honoraires|frais d['’]agence|dont honoraires|cette annonce vous est propos|les informations sur les risques|annonce rédigée|barème)|\bR\.?S\.?A\.?C\b|\bRCS\b|carte professionnelle|garantie financi", _re.I)

def _separe_mentions(desc_html):
    """(description sans les mentions légales, [mentions en texte brut])."""
    garde, mentions = [], []
    for blk in _re.findall(r"<p>.*?</p>|<ul>.*?</ul>", desc_html or "", _re.S):
        if blk.startswith("<p>") and _LEGAL.search(_plain(blk)): mentions.append(_eur(_plain(blk)))
        else: garde.append(_eur(blk))
    return "".join(garde), mentions

def _montant(n):
    return f"{n:,.0f}".replace(",", NB) if n is not None else ""

def _echelle(kind, lettre, valeur, unite):
    """Une échelle DPE (A à G) ou GES : la classe du bien est mise en avant, avec sa valeur."""
    lignes = ""
    for L in "ABCDEFG":
        on = L == lettre
        val = f'<span class="dpe-val"><b>{e(str(valeur))}</b> {unite}</span>' if on and valeur is not None else ""
        lignes += f'<li class="dpe-row l-{L.lower()}{" is-on" if on else ""}"><span class="dpe-pt">{val}</span><span class="dpe-bar">{L}</span></li>'
    return f'<ol class="dpe-scale {kind}" aria-hidden="true">{lignes}</ol>'

def energie_bloc(a, titre=True):
    en = a.get("energie") or {}
    dpe, ges = en.get("dpe"), en.get("ges")
    if not dpe and not ges: return ""
    parts, resume = "", []
    if dpe:
        v = dpe.get("valeur")
        resume.append(f"DPE classe {dpe['classe']}" + (f", {v} kWh/m².an" if v is not None else ""))
        parts += ('<figure class="dpe"><figcaption>Diagnostic de performance énergétique</figcaption><div class="dpe-legend"><span>Logement économe</span></div>'
                  + _echelle("dpe-e", dpe["classe"], v, "kWh/m².an") + '<div class="dpe-legend"><span>Logement énergivore</span></div></figure>')
    if ges:
        v = ges.get("valeur")
        resume.append(f"GES classe {ges['classe']}" + (f", {v} kg CO₂/m².an" if v is not None else ""))
        parts += ('<figure class="dpe"><figcaption>Émissions de gaz à effet de serre</figcaption><div class="dpe-legend"><span>Faible émission</span></div>'
                  + _echelle("dpe-g", ges["classe"], v, "kg CO₂/m².an") + '<div class="dpe-legend"><span>Forte émission</span></div></figure>')
    note = ""
    if en.get("depenses_min") is not None and en.get("depenses_max") is not None:
        note += f"<p>Montant estimé des dépenses annuelles d’énergie pour un usage standard : entre {_montant(en['depenses_min'])}{NB}€ et {_montant(en['depenses_max'])}{NB}€ par an.</p>"
    if mention_energivore(faits_annonce(a)): note = f"<p><strong>{mention_energivore(faits_annonce(a))}</strong></p>" + note
    if en.get("prix_energies"):
        note += f"<p>Prix moyens des énergies indexés au {e(en['prix_energies'])} (abonnement compris).</p>"
    note += '<p>Les informations sur les risques auxquels ce bien est exposé sont disponibles sur le site Géorisques : <a class="text-link" href="https://www.georisques.gouv.fr" target="_blank" rel="noopener noreferrer">www.georisques.gouv.fr</a>.</p>'
    tt = '<h2>Diagnostic énergétique du bien</h2>' if titre else ''
    return (f'<div class="ann-diag-in">{tt}<p class="sr-only">{e(" ; ".join(resume))}.</p>'
            f'<div class="dpe-grid">{parts}</div><div class="ann-note">{note}</div></div>')

def mentions_bloc(mentions, p2):
    items = "".join(f"<li>{_liens(_re.sub(r'\s+[-–]\s*$', '', m))}</li>" for m in mentions)
    bareme = f'<li>Barème des honoraires de LOTIER Immobilier : <a class="text-link" href="{p2}nos-honoraires/">voir la page Honoraires</a>.</li>'
    return f'<div class="glass ann-bloc ann-legal"><h2>Mentions légales</h2><ul>{items}{bareme}</ul></div>'

def galerie(photos, title, loc, p2, lang="fr"):
    """Galerie : flèches, compteur, clavier, balayage au doigt, miniatures, agrandissement plein écran (js/main.js)."""
    if not photos: return ""
    n = len(photos); T = F.TXT_GAL[lang]
    thumbs = "".join(f'<button type="button" class="ann-thumb{" is-on" if i == 0 else ""}" data-gal-i="{i}" data-ann-photo="{p2}{ph}" aria-label="{T["photo"].format(i=i + 1, n=n).capitalize()}"><img src="{p2}{ph}" alt="{e(title)}, {T["photo"].format(i=i + 1, n=n)}" width="120" height="90" loading="lazy" decoding="async"></button>' for i, ph in enumerate(photos)) if n > 1 else ""
    fleches = (f'<button type="button" class="ann-nav prev" data-gal-prev aria-label="{T["prec"]}">{LEFT}</button>'
               f'<button type="button" class="ann-nav next" data-gal-next aria-label="{T["suiv"]}">{ARROW}</button>') if n > 1 else ""
    compteur = f'<span class="ann-count" data-gal-count aria-live="polite">1 / {n}</span>' if n > 1 else ""
    zoom = (f'<button type="button" class="ann-zoom" data-gal-open aria-label="{T["grand"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg><span class="ann-zoom-txt">{T["voir"].format(n=n)}</span></button>' if n > 1 else
            f'<button type="button" class="ann-zoom" data-gal-open aria-label="{T["grand"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button>')
    tuiles = F.vignettes(photos, title, p2, lang=lang)
    boite = (f'<dialog class="ann-lightbox" data-gal-box aria-label="{T["biens"]}"><button type="button" class="ann-close" data-gal-close aria-label="{T["fermer"]}">{CLOSE}</button>'
             f'<img alt="{e(title)}, {T["agr"]}" data-gal-big>{fleches}{compteur.replace("data-gal-count", "data-gal-count2")}</dialog>')
    return (f'<div class="ann-gallery{" has-tiles" if tuiles else ""}" data-gal data-ann-gallery="">\n'
            f'          <div class="ann-mosaic">\n'
            f'          <div class="ann-main" data-gal-stage tabindex="0" aria-roledescription="carrousel" aria-label="{T["biens"]} ({n})"><img src="{p2}{photos[0]}" alt="{e(title)}" width="1000" height="750" data-ann-main fetchpriority="high"><span class="badge{" loc" if loc else ""}">{T["loc"] if loc else T["vente"]}</span>{fleches}{compteur}{zoom}</div>\n'
            f'          {tuiles}\n          </div>\n'
            f'          <div class="ann-thumbs">{thumbs}</div>\n          {boite}\n        </div>')


# ---------- Biens de l'agent et biens proches (bas de fiche) ----------
import unicodedata as _ud
_PROX = json.load(open(f"{ROOT}/data/proximite.json", encoding="utf-8"))["zones"]
def _cle_ville(v): return _re.sub(r"[^a-z0-9]+", "-", _ud.normalize("NFD", (v or "").lower()).encode("ascii", "ignore").decode()).strip("-")
_ZONE_DE = {_cle_ville(c): z for z in _PROX for c in z["communes"]}
_ZONES = {z["id"]: z for z in _PROX}
def _agent_cle(a):
    ag = a.get("agent") or {}
    return (ag.get("email") or "").strip().lower() or _nom(ag.get("nom") or "").strip().lower()
def _eloignement(a, b):
    """0 = même commune, 1 = même secteur, 2+ = secteurs voisins (plus petit = plus proche) ; None = trop loin."""
    ka, kb = _cle_ville(a["ville"]), _cle_ville(b["ville"])
    if ka == kb: return 0
    za, zb = _ZONE_DE.get(ka), _ZONE_DE.get(kb)
    if not za or not zb: return None
    if za["id"] == zb["id"]: return 1
    return 2 + za["proches"].index(zb["id"]) if zb["id"] in za["proches"] else None
def suggestions(a, tous, n_agent=4, n_proches=3):
    """(autres biens de l'agent, biens proches) : uniquement des fiches qui existent, sans doublon ni la fiche elle-même."""
    ok = [b for b in tous if b["id"] != a["id"] and b.get("description_html") is not None]
    cle = _agent_cle(a); cat = categorie_bien(a)
    ecart = lambda b: abs((b.get("prix") or 0) - (a.get("prix") or 0))      # à distance égale : même type de bien, puis budget le plus proche
    agent = [b for b in ok if cle and _agent_cle(b) == cle]
    agent.sort(key=lambda b: (b["type"] != a["type"], _eloignement(a, b) if _eloignement(a, b) is not None else 99, categorie_bien(b) != cat, ecart(b), b["id"]))
    agent = agent[:n_agent]
    vus = {b["id"] for b in agent}
    proches = [(d, b) for b in ok if b["id"] not in vus for d in [_eloignement(a, b)] if d is not None]
    proches.sort(key=lambda t: (t[1]["type"] != a["type"], t[0], categorie_bien(t[1]) != cat, ecart(t[1]), t[1]["id"]))
    return agent, [b for _, b in proches[:n_proches]]
def suggestions_bloc(a, tous, p2):
    agent, proches = suggestions(a, tous)
    def liste(titre, items, id_):
        if not items: return ""
        return (f'<div class="ann-more-grp"><h2 class="heading" id="{id_}">{titre}</h2>'
                f'<div class="cards ann-more-grid" aria-labelledby="{id_}">{"".join(annonce_card(b, p2) for b in items)}\n      </div></div>')
    ag = a.get("agent") or {}
    prenom = _nom(ag["nom"]).split(" ")[0] if ag.get("nom") and not ag["nom"].lower().startswith("lotier") else ""
    html = liste(f"Les autres biens {e(de_prenom(prenom))}" if prenom else "Les autres biens de l'agence" if ag.get("nom") else "Les autres biens de votre conseiller", agent, "ann-agent-biens") + liste("Biens à proximité", proches, "ann-proches")
    return f'<section class="section container ann-more" aria-label="Autres biens">{html}</section>' if html else ""

# ---- Référencement d'une fiche : titre, description et entité « bien » construits à partir des données, pas du titre saisi ----
_TYPES = {"Appartement": ("Appartement", "Apartment"), "Maison/villa": ("Maison", "House"), "Immeuble": ("Immeuble", "Residence"),
          "Terrain": ("Terrain", "LandForm"), "Local": ("Local commercial", "Place"), "Boutique": ("Local commercial", "Place"),
          "Bureaux": ("Bureaux", "Place"), "Parking/box": ("Parking", "Place")}
_TITRES_VUS = {}
_DESC_VUES = set()

def _adresse(fa):
    ad = {"@type": "PostalAddress", "addressLocality": fa["ville"], "addressCountry": "FR"}
    if fa.get("cp"): ad["postalCode"] = fa["cp"]
    if fa["departement_nom"]: ad["addressRegion"] = fa["departement_nom"]
    return ad

def _seo_annonce(a, title, desc, vals, price):
    """(description, titre, entité schema.org) : « Appartement 3 pièces 68 m² à louer à Béziers | LOTIER »."""
    loc = a["type"] == "location"
    fa = faits_annonce(a)
    nom, sch, pieces = fa["type_bien"], fa["schema"], fa["pieces"]
    surf = f"{round(a['surface'])}{NB}m²" if a.get("surface") else ""       # arrondi : le détail exact est dans la fiche
    action = "à louer" if loc else "à vendre"
    if nom:
        base = fa["titre"]
    else:
        base = _clip(title, 52)
    prix = _re.sub(r"\s+", " ", _plain(price)) if a.get("prix") and not (not loc and a["prix"] < 1000) else ""
    if fa.get("cp") and nom and len(base) + 8 <= 70 and fa["ville"] in base: base = f"{base} ({fa['cp']})"     # le code postal lève toute ambiguïté sur la commune
    faits, t = base, base            # deux biens de même libellé : le prix, puis la référence, les distinguent dans le titre
    for suffixe in ("", f" – {prix}" if prix else "", f" (réf. {a['reference']})" if a.get("reference") else ""):
        t = base + suffixe
        if t not in _TITRES_VUS: break
    _TITRES_VUS[t] = 1
    if len(t) + 9 <= 65: t += " | LOTIER"      # la marque saute plutôt que de tronquer le libellé
    # description : faits d'abord, puis le début du texte de l'annonce sans la ligne de titre en capitales
    paras = [_plain(x) for x in _re.findall(r"<p>(.*?)</p>", desc or "", _re.S)] or ([_plain(desc)] if desc else [])
    paras = [x for x in paras if x and not (_re.sub(r"\bm²|\bm2\b", "", x).upper() == _re.sub(r"\bm²|\bm2\b", "", x) and len(x) < 160)]
    extra = [f"{a['chambres']} chambre" + ("s" if a["chambres"] > 1 else "")] if a.get("chambres") else []
    if prix: extra.append(prix)
    d = _clip(faits + (", " + ", ".join(extra) if extra else "") + ". " + " ".join(paras), 160) if nom else (_clip(" ".join(paras), 160) if paras else "")
    if len(d) < 80: d = _clip(f"{d} Annonce LOTIER Immobilier : photos, caractéristiques et contact.".strip(), 165)
    if d in _DESC_VUES and a.get("reference"): d = _clip(d, 150 - len(a["reference"])) + f" Réf. {a['reference']}."   # même bien publié deux fois à la source
    _DESC_VUES.add(d)
    if len(t) > 70 and a.get("reference"): t = _clip(faits, 50) + f" (réf. {a['reference'][-6:]})"
    bien = {"@type": sch, "name": faits, "address": _adresse(fa)}
    com = commune(a)
    if com:
        lieu = {"@type": "City", "name": fa["ville"], "sameAs": [u for u in (com.get("wikipedia"), com.get("wikidata")) if u]}
        if com.get("population"): lieu["description"] = f"{fa['ville']}, commune de l'Aude (11), {com['population']} habitants, à {' et '.join(f'{k} km de {v}' for v, k in com.get('distances', []))}."
        bien["containedInPlace"] = lieu
    props = []
    if a.get("surface") and nom == "Terrain": props.append(("Surface du terrain", f"{a['surface']:g} m²"))
    elif a.get("surface"): bien["floorSize"] = {"@type": "QuantitativeValue", "value": a["surface"], "unitCode": "MTK"}
    if nom: props.append(("Type de bien", nom))
    for lib, cle in (("Terrain", "terrain"), ("Étage", "etage"), ("Chauffage", "chauffage"), ("Exposition", "exposition"), ("Classe énergie (DPE)", "dpe"), ("Classe climat (GES)", "ges"), ("Référence", "reference")):
        if fa.get(cle): props.append((lib, str(fa[cle])))
    if fa["dpe_valeur"]: props.append(("Consommation d'énergie primaire", f"{fa['dpe_valeur']} kWh/m²/an"))
    if props: bien["additionalProperty"] = [{"@type": "PropertyValue", "name": k, "value": v} for k, v in props]
    if fa["equipements"]: bien["amenityFeature"] = [{"@type": "LocationFeatureSpecification", "name": x, "value": True} for x in fa["equipements"]]
    if fa["annee"] and sch in ("Apartment", "House", "Residence") and str(fa["annee"]).isdigit(): bien["yearBuilt"] = int(fa["annee"])
    if sch in ("Apartment", "House"):
        if pieces: bien["numberOfRooms"] = pieces
        if a.get("chambres"): bien["numberOfBedrooms"] = a["chambres"]
        if a.get("sdb"): bien["numberOfBathroomsTotal"] = a["sdb"]
    return d, t, bien

def localisation_bloc(fa):
    """Sous la galerie : secteur, commune et code postal (lien Google Maps) + calcul d'un temps de trajet. Seule la commune est transmise : l'adresse exacte du bien n'est pas publiée."""
    if not fa["ville"]: return ""
    import urllib.parse as _u
    q = _u.quote_plus(" ".join(x for x in (fa["ville"], fa["cp"], "France") if x))
    lib = fa["ville"] + (f" ({fa['cp']})" if fa["cp"] else "")
    sect = fa["secteur"] if fa["secteur"] and fa["secteur"].lower() not in fa["ville"].lower() and "," not in fa["secteur"] else ""
    sous = f"<small>Secteur {e(sect)}</small>" if sect else ""
    pin = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-6-5.6-6-10a6 6 0 0 1 12 0c0 4.4-6 10-6 10z"/><circle cx="12" cy="11" r="2.2"/></svg>'
    route = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h6a3 3 0 0 0 0-6h-4a3 3 0 0 1 0-6h6"/></svg>'
    chev = '<svg class="chev" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg>'
    return (
            f'<ul class="ann-lieu" aria-label="Localisation du bien">'
            f'<li><a href="https://www.google.com/maps/search/?api=1&amp;query={q}" target="_blank" rel="noopener"><span class="pic">{pin}</span><span class="txt"><span>{e(lib)}</span>{sous}</span>{chev}<span class="sr-only"> (ouvre Google Maps)</span></a></li>'
            f'<li><a href="https://www.google.com/maps/dir/?api=1&amp;destination={q}&amp;travelmode=driving" target="_blank" rel="noopener"><span class="pic">{route}</span><span class="txt"><span>Calculer un temps de trajet</span><small>Pour aller au travail, à l\'école, …</small></span>{chev}<span class="sr-only"> (ouvre Google Maps)</span></a></li></ul>')

def periode_fr(p):
    """« décembre 2023 et juin 2026 » ou « décembre 2023 à juin 2026 » -> « de décembre 2023 à juin 2026 »."""
    x = _re.split(r"\s+(?:et|à)\s+", p or "", maxsplit=1)
    if len(x) != 2: return f"sur la période {p}"
    return ("d'" if x[0][:1].lower() in "ao" else "de ") + x[0] + " à " + x[1]
def commune_bloc(a, fa):
    """Encadré « La commune » : faits vérifiables sur la commune (INSEE, DGFiP) pour situer le bien. Absent si la commune n'est pas dans data/communes.json."""
    c = commune(a)
    if not c: return ""
    v, loc = fa["ville"], fa["transaction"] == "location"
    eur = lambda n: f"{int(round(n)):,}".replace(",", NB) + NB + "€"
    ph = [f"{v} ({c['cp']}) est une commune de l'{c['departement']} en {c['region']}, dans {c['intercommunalite']}. Elle compte {_montant(c['population'])} habitants ({c['population_annee']}, Insee)"
          + (f" et se trouve à {' et à '.join(f'{k}{NB}km de {x}' for x, k in c['distances'])}." if c.get("distances") else ".")]
    d = c.get("dvf")
    if d and not loc:
        ph.append(f"Repère de marché : {periode_fr(d['periode'])}, {d['ventes']} {d['type']} ont été vendues à {v}, à un prix médian de {eur(d['prix_median'])}, soit environ {eur(d['prix_m2_median'])} le m² "
                  f"(la moitié des ventes se situe entre {eur(d['prix_m2_q1'])} et {eur(d['prix_m2_q3'])} le m²). Source : {d['source']}, données publiques. Ces chiffres décrivent le passé de la commune : le prix d'un bien dépend de son état, de sa surface et de son terrain.")
    corps = "".join(f"<p>{e(x)}</p>" for x in ph)
    src = f'<p class="muted small">En savoir plus : <a href="{e(c["wikipedia"])}" rel="noopener">{e(v)} sur Wikipédia</a>.</p>' if c.get("wikipedia") else ""
    return f'<section class="ann-card ann-commune" aria-labelledby="ann-h-com"><h2 id="ann-h-com">{e(v)} en quelques repères</h2>{corps}{src}</section>'

def detail_page(a, tous=()):
    p2 = "../../"
    title = _nice_title(a); price = _price(a)
    photos = a.get("photos") or ([a["photo"]] if a.get("photo") else [])
    loc = a["type"] == "location"
    gallery = galerie(photos, titre_clair(a), loc, p2)
    facts = []
    if a.get("surface"): facts.append(f"{a['surface']:g}".replace(".", ",") + " m²")
    if a.get("chambres"): facts.append(f"{a['chambres']} chambre" + ("s" if a["chambres"] > 1 else ""))
    if a.get("sdb"): facts.append(f"{a['sdb']} salle" + ("s" if a["sdb"] > 1 else "") + " d'eau/bain")
    facts_html = "".join(f"<li>{e(f)}</li>" for f in facts)
    vals = F.valeurs(a.get("blocs"))
    fa = faits_annonce(a)
    h1 = fa["h1"] or title
    accroche = f'<p class="ann-accroche">{e(title)}</p>' if fa["titre"] and _unaccent(title).lower() != _unaccent(h1).lower() else ""
    bref = en_bref(a, fa)
    liste_p = page_liste_de(a)      # page d'annonces la plus précise : « Maisons à vendre à Capendu »
    marche = commune_bloc(a, fa)
    lieu_bloc = localisation_bloc(fa)
    desc, mentions = _separe_mentions(a.get("description_html") or "")
    desc = _re.sub(r"(?<=\d)\s?m2\b", NB + "m²", desc, flags=_re.I)        # typographie seulement : « 95m2 » -> « 95 m² », « 750 EUR » -> « 750 € »
    desc = _re.sub(r"(?<=\d)\s?EUR\b", NB + "€", desc)
    desc = _re.sub(r"\bvendu(e?)(s?)\s+(lou[ée]|occup[ée])\1\2(?!\w)(?!\s+dans le cadre)", lambda m: "à vendre avec " + ("leur" if m.group(2) else "son") + " locataire en place", desc, flags=_re.I)      # « vendue louée » se lit « déjà vendue » hors du métier
    desc = _re.sub(r"\b([Cc])oeur", lambda m: ("C" if m.group(1) == "C" else "c") + "œur", desc)
    dispo = _re.search(r"(?i)\b(disponib(?:le|ilité))((?:\s|:|à partir du|à compter du|dès le|le|au)*)(\d{1,2})(?:er)?(?:[/.](\d{1,2})[/.]|\s+(" + "|".join(MOIS) + r")\s+)(\d{4})", desc)
    if dispo and loc:      # date passée : le logement est libre
        import datetime as _d
        try: passee = _d.date(int(dispo.group(6)), int(dispo.group(4) or MOIS.index(dispo.group(5).lower()) + 1), int(dispo.group(3))) < _d.date.today()
        except ValueError: passee = False
        if passee: desc = desc[:dispo.start()] + dispo.group(1)[0] + "isponible dès maintenant" + desc[dispo.end():]
    diag = F.bilan_energie(a, energie_bloc(a, titre=False), mention_energivore(fa))
    legal = mentions_bloc(mentions, p2)
    ag = a.get("agent") or {}
    tel = _tel(ag.get("telephone"))
    notes_l = [_eur(m) for m in (a.get("mentions_prix") or [])]
    notes = "".join(f"<li>{e(m)}</li>" for m in notes_l)
    cles = F.cles_bloc(a, vals); atouts = F.atouts_bloc(vals); carac = F.caracteristiques_bloc(a.get("blocs")); prix_det = F.prix_bloc(a, vals, price, notes_l, _honoraires_du_texte(a) if loc else None, a.get("honoraires") if loc else None)
    ref = f'<p class="ann-ref muted small">Réf. {e(a["reference"])}</p>' if a.get("reference") else ""
    rappel_attrs = (f'data-contact-open="rappel" data-ref="{e(a.get("reference") or "")}" data-titre="{e(title)}" '
                    f'data-url="{SITE}/annonces/{a["id"]}/" data-agent="{e(ag.get("email") or "")}" '
                    f'data-agent-prenom="{e(_nom(ag["nom"]).split(" ")[0]) if ag.get("nom") else ""}"{attr_tel_agent(ag)}')
    if ag.get("nom"):
        fiche = _fiche_agent(ag)
        nom_aff = f'{fiche["prenom"]} {fiche["nom"]}' if fiche else _nom(ag["nom"])
        prenom = nom_aff.split(" ")[0]
        appel = f'<a class="btn btn-gold btn-lg btn-block mag ann-call" href="tel:{tel[1]}">{PH}<span class="ann-call-txt"><span>Appeler {e(prenom)}</span><strong>{tel[0]}</strong></span></a>' if tel else ""
        mail = f'<a class="ann-mail" href="mailto:{e(ag["email"])}">{e(ag["email"])}</a>' if ag.get("email") else ""
        ava = (f'<img src="{p2}{e(fiche["photo"])}" alt="Portrait de {e(nom_aff)}, conseiller LOTIER Immobilier" width="96" height="96" loading="lazy">' if fiche and fiche.get("photo") else e(_initiales(nom_aff)))
        nom_html = f'<a href="{p2}nos-agents/{fiche["slug"]}/">{e(nom_aff)}</a>' if fiche else e(nom_aff)
        agent = (f'<div class="ann-agent"><span class="ann-ava" aria-hidden="true">{ava}</span><div><strong>{nom_html}</strong><span class="muted small">Votre contact LOTIER Immobilier</span></div></div>\n'
                 f'            {appel}\n            {mail}\n'
                 f'            <a class="btn btn-ghost btn-lg btn-block mag" href="{p2}contact/" {rappel_attrs}>Être rappelé {ARROW}</a>')
        if fiche and fiche.get("rsac"):
            agent += (f'\n            <p class="muted small ann-rsac">{e(fiche.get("role") or "Agent commercial")} · immatriculé'
                      + ((" au RSAC d’" if _unaccent(fiche["rsac_ville"])[:1].lower() in "aeiouyh" else " au RSAC de ") + e(fiche["rsac_ville"]) if fiche.get("rsac_ville") else ' au RSAC') + f' n° {e(fiche["rsac"])}</p>')
    else:
        agent = (f'<a class="btn btn-gold btn-lg btn-block mag" href="{p2}contact/" {rappel_attrs}>Être rappelé {ARROW}</a>\n'
                 f'            <a class="btn btn-ghost btn-lg btn-block mag" href="tel:{PHONE_TEL}">{PH}{PHONE_DISPLAY}</a>')
    body = f'''    <section class="page-hero ann-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{p2}index.html">Accueil</a><span aria-hidden="true">/</span><a href="{p2}nos-annonces/">Nos annonces</a><span aria-hidden="true">/</span>{f'<a href="{p2}nos-annonces/{liste_p[0]}/">{e(liste_p[1])}</a>' if liste_p else f'<span aria-current="page">{e(a["ville"])}</span>'}</nav>
        <h1 class="display page-title ann-title">{e(h1)}</h1>
        {accroche}
        <p class="lead"><strong>{price}</strong> · {e(a['ville'])}{(' · ' + ' · '.join(facts)) if facts else ''}</p>{I18N.barre_langues(a["id"], p2, LANGUES_DISPO[a["id"]], "fr") if a["id"] in LANGUES_DISPO else ""}
      </div>
    </section>
    <section class="section container ann-detail">
      <div class="ann-layout">
        <div class="ann-left">
          {gallery}
          {lieu_bloc}
          <section class="ann-card ann-bref" aria-labelledby="ann-h-bref"><h2 id="ann-h-bref">En bref</h2><p>{e(bref)}</p></section>
          {cles}
          <section class="ann-card ann-desc" aria-labelledby="ann-h-desc"><h2 id="ann-h-desc">Description</h2>{desc if desc else '<p class="muted">Contactez-nous pour recevoir la description complète de ce bien.</p>'}</section>
          {atouts}
          {carac}
          {marche}
          {prix_det}
          {diag}
          {F.simulation_bloc(a)}
          {F.rentabilite_bloc(a)}
          {F.partenaire_bloc()}
          {legal}
        </div>
        <aside class="ann-side">
          <div class="glass ann-box">
            <span class="ann-label">{'LOYER' if loc else 'PRIX'}</span>
            <span class="price">{price}</span>
            {f'<ul class="ann-notes">{notes}</ul>' if notes else ''}
            {ref}
            <ul class="ann-facts">{facts_html}</ul>
            {agent}
            <p class="muted small">Annonce proposée par LOTIER Immobilier.</p>
          </div>
        </aside>
      </div>
      <p style="margin-top:28px">{f'<a class="text-link" href="{p2}nos-annonces/{liste_p[0]}/">{e(liste_p[1])}</a> · ' if liste_p else ""}<a class="text-link" href="{p2}nos-annonces/">Toutes les annonces</a></p>
    </section>
    {suggestions_bloc(a, tous, p2)}'''

    url = f"{SITE}/annonces/{a['id']}/"
    d, t, bien = _seo_annonce(a, title, desc, vals, price)
    offer = {"@type": "Offer", "priceCurrency": "EUR", "price": a["prix"], "availability": "https://schema.org/InStock", "seller": {"@id": SITE + "/#agence"}} if a.get("prix") and not (a["type"] == "vente" and a["prix"] < 1000) else None
    node = {"@context": "https://schema.org", "@type": ["RealEstateListing", "WebPage"], "@id": url + "#annonce", "url": url, "name": h1, "alternateName": title if title != h1 else None, "description": bref, "inLanguage": "fr-FR",
            "identifier": a.get("reference") or None, "image": [f"{SITE}/{ph}" for ph in photos], "about": {"@type": "Place", "address": _adresse(fa)},
            "isPartOf": {"@id": SITE + "/#website"}}
    if offer:
        offer["businessFunction"] = "http://purl.org/goodrelations/v1#LeaseOut" if loc else "http://purl.org/goodrelations/v1#Sell"
        if ag.get("nom"):
            offer["offeredBy"] = {k: v for k, v in {"@type": "Person", "name": nom_aff, "telephone": tel[1] if tel else None, "email": ag.get("email") or None,
                                  "url": f"{SITE}/nos-agents/{fiche['slug']}/" if fiche else None, "worksFor": {"@id": SITE + "/#agence"}}.items() if v}
        if loc: offer["priceSpecification"] = {"@type": "UnitPriceSpecification", "price": a["prix"], "priceCurrency": "EUR", "unitCode": "MON"}
        node["offers"] = offer
    if bien: node["mainEntity"] = bien
    _dt = dates_annonces().get(a["id"], {})
    if _dt.get("publie"): node["datePosted"] = _dt["publie"]
    if _dt.get("maj"): node["dateModified"] = _dt["maj"]
    node = {k: v for k, v in node.items() if v is not None}
    os.makedirs(f"{ROOT}/annonces/{a['id']}", exist_ok=True)
    open(f"{ROOT}/annonces/{a['id']}/index.html", "w", encoding="utf-8").write(shell(p2, t, d, f"annonces/{a['id']}/", body, [node, breadcrumb_ld([("Accueil", SITE + "/"), ("Nos annonces", f"{SITE}/nos-annonces/")] + ([(liste_p[1], f"{SITE}/nos-annonces/{liste_p[0]}/")] if liste_p else []) + [(h1, url)])],
        photos[0] if photos else "assets/og-lotier.jpg", kind="agence", alternates=([("fr", url)] + [(l, f"{SITE}/{l}/annonces/{a['id']}/") for l in LANGUES_DISPO[a["id"]]] + [("x-default", url)]) if a["id"] in LANGUES_DISPO else None))

import shutil
_detail = [a for a in ann if a.get("description_html") is not None]
_ids = {a["id"] for a in _detail}
for _d in (os.listdir(f"{ROOT}/annonces") if os.path.isdir(f"{ROOT}/annonces") else []):   # seules les fiches disparues sont retirées
    if _d not in _ids and os.path.isdir(f"{ROOT}/annonces/{_d}"): shutil.rmtree(f"{ROOT}/annonces/{_d}", ignore_errors=True)            # (le reste du dossier porte aussi les versions Markdown)
import annonces_i18n as I18N
LANGUES_DISPO = I18N.disponibles(globals())      # fiches dont la traduction est à jour : drapeaux sur la fiche française
for a in _detail: detail_page(a, ann)
I18N.generer(globals())
# Catalogue des annonces pour les agents IA et les intégrations (lu aussi par le serveur MCP)
_cat = {"maj": json.load(open(f"{ROOT}/data/annonces.json", encoding="utf-8")).get("maj"), "source": "LOTIER Immobilier", "site": SITE + "/",
        "licence": "Lecture libre ; citer LOTIER Immobilier et l'adresse de la fiche.", "nombre": len(_detail), "annonces": [entree_catalogue(a) for a in _detail]}
open(f"{ROOT}/annonces/catalogue.json", "w", encoding="utf-8").write((json.dumps(_cat, ensure_ascii=False, indent=1) + "\n").replace("Nîmes, Avignon, Narbonne", "Nîmes, Narbonne"))
print(f"{len(_detail)} fiches d\u00e9taill\u00e9es g\u00e9n\u00e9r\u00e9es")
