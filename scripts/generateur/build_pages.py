# -*- coding: utf-8 -*-
import os, json, datetime
from common import *

def _taille_visuel(fichier):
    """(largeur, hauteur) d'un visuel de assets/blog/ : lue dans le viewBox d'un SVG, sinon dans l'image."""
    chemin = f"{ROOT}/assets/blog/{fichier}"
    if fichier.endswith(".svg"):
        m = re.search(r'viewBox="\s*[\d.]+[\s,]+[\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', open(chemin, encoding="utf-8").read(2000))
        return (round(float(m.group(1))), round(float(m.group(2)))) if m else (1200, 630)
    return Image.open(chemin).size

def render_blocks(blocks, prefix="../"):
    out = []
    for b in blocks:
        if isinstance(b, list): out.append("<ul>" + "".join(f"<li>{lier(prefix, x)}</li>" for x in b) + "</ul>")
        elif isinstance(b, str): out.append(f"<p>{lier(prefix, b)}</p>")
        elif b["type"] == "tableau":
            tete = "".join(f'<th scope="col">{e(x)}</th>' for x in b["entetes"])
            corps = "".join("<tr>" + "".join((f'<th scope="row">{e(c)}</th>' if i == 0 else f"<td>{e(c)}</td>") for i, c in enumerate(l)) + "</tr>" for l in b["lignes"])
            leg = f'<caption>{e(b["legende"])}</caption>' if b.get("legende") else ""
            out.append(f'<div class="art-table" tabindex="0" role="region" aria-label="{e(b.get("legende") or "Tableau")}"><table>{leg}<thead><tr>{tete}</tr></thead><tbody>{corps}</tbody></table></div>')
        elif b["type"] == "chiffres":
            out.append('<ul class="art-chiffres">' + "".join(f'<li><strong>{e(x["valeur"])}</strong><span>{e(x["libelle"])}</span></li>' for x in b["items"]) + "</ul>")
        elif b["type"] == "image":
            w, h = _taille_visuel(b["fichier"])
            leg = f'<figcaption>{e(b["legende"])}</figcaption>' if b.get("legende") else ""
            out.append(f'<figure class="art-visuel"><img src="{prefix}assets/blog/{e(b["fichier"])}" alt="{e(b["alt"])}" width="{w}" height="{h}" loading="lazy" decoding="async">{leg}</figure>')
        elif b["type"] == "sources":
            out.append('<ul class="art-sources">' + "".join(
                (f'<li><a href="{e(x["url"])}" rel="noopener nofollow" target="_blank">{e(x["titre"])}</a></li>' if x.get("url") else f'<li>{e(x["titre"])}</li>') for x in b["items"]) + "</ul>")
    return "\n          ".join(out)

def _blocs_de(a, type_):
    return [b for _, blocs in a["sections"] for b in blocs if isinstance(b, dict) and b["type"] == type_]

CTA_TEXT = {
    "estimation": ("Un projet de vente ?", "Un conseiller estime votre bien en s'appuyant sur les ventes récentes de votre quartier.", "Demander une estimation", "#estimer"),
    "contact": ("Un projet d'achat ?", "Nos conseillers vous présentent les biens qui correspondent à votre budget et à vos critères.", "Parler à un conseiller", "#contact"),
    "location": ("Un bien à louer ?", "Recherche du locataire, bail, état des lieux, suivi : une gestion locative à 39,99 € TTC par mois, ou complète à 8,40 % TTC du loyer charges comprises.", "Confier mon bien en gestion", "#contact"),
    "louer": ("Vous cherchez un logement à louer ?", "Consultez nos annonces de location : un conseiller vous indique les pièces à fournir et organise la visite.", "Voir les logements à louer", "nos-annonces/?offre=location"),
    "syndic": ("Une question sur votre copropriété ?", "L'équipe syndic de LOTIER Immobilier vous répond sur le budget, les charges et les travaux.", "Contacter le syndic", "#contact"),
}

KIND_BY_CAT = {"Acheter": "acheter", "Vendre": "vendre", "Bailleur": "bailleur", "Locataire": "locataire", "Syndic": "syndic", "Villes": "agence"}

def liens_article(prefix, a):
    """Liens de l'article vers les pages de service qui prolongent son sujet, et vers le guide jumeau s'il existe."""
    s, cat, v = a["slug"], a["cat"], ([a["city"]] if a.get("city") else [])
    if s.startswith("investir-beziers-ou-montpellier"): th, v = ["gestion"], ["beziers", "montpellier"]
    elif s.startswith("louer-ou-acheter"): th = ["gestion", "prix"] if v else ([] if "capendu" in s or "trebes" in s else ["prix"])
    elif cat == "Bailleur": th = ["gestion"]
    elif cat == "Vendre": th = ["estimation", "prix"]
    elif cat == "Syndic": th = ["syndic"]
    elif v and cat in ("Villes", "Acheter"): th = ["estimation", "prix"] + (["gestion"] if s.startswith("acheter-investir") else [])
    elif "capendu" in s or "trebes" in s: th = []
    else: th = None
    html = liens_metiers(prefix, th, v) if th else ""
    if th is None:      # sujet général (achat, financement, location) : les annonces, le simulateur et les prix
        suite = ([("nos-annonces/?offre=location", "Nos logements à louer"), ("guides/louer-un-logement-guide-du-locataire/", "Guide : louer un logement")] if cat == "Locataire" else
                 [("nos-annonces/?offre=vente", "Nos biens à vendre"), ("simulateur-pret-immobilier/", "Simulateur de prêt et de frais de notaire"), ("prix-immobilier/", "Prix de l'immobilier par commune")])
        html = '<p class="city-link">' + " · ".join(f'<a class="text-link" href="{prefix}{u}">{e(l)}</a>' for u, l in suite) + "</p>"
    elif not th:
        html = '<p class="city-link">' + " · ".join(f'<a class="text-link" href="{prefix}prix-immobilier/{k}/">Prix de l\'immobilier à {n}</a>' for k, n in (("capendu", "Capendu"), ("trebes", "Trèbes")) if k in s) + "</p>"
    g = GUIDE_JUMEAU.get(s)
    if g and f'guides/{g[0]}/' not in html: html += f'<p class="city-link"><a class="text-link" href="{prefix}guides/{g[0]}/">Guide complet : {e(g[1])}</a></p>'
    return html
def liens_annonces_article(prefix, a):
    """Un article qui parle d'une commune (dans son titre, ou au moins trois fois dans son texte) mène aux biens à vendre dans cette commune."""
    if a["cat"] in ("Locataire", "Syndic"): return ""
    texte = " ".join([a["title"], a["intro"]] + [x if isinstance(x, str) else " ".join(map(str, x)) if isinstance(x, list) else "" for _, blocs in a["sections"] for x in blocs])
    vus, out = set(), []
    for g in pages_type_annonces() + [x for x in pages_ville_annonces() if x["type"] == "vente"]:
        v = g["ville"]
        if v in a["title"] or len(re.findall(r"(?<![\w-])" + re.escape(v) + r"(?![\w-])", texte)) >= 3:
            if len([1 for w, _ in out if w == v]) >= (3 if v in a["title"] else 1): continue
            out.append((v, g))
    out.sort(key=lambda t: (t[0] not in a["title"], t[1].get("cat") != "maison" if "maison" in a["title"].lower() else False))
    liens = [f'<a class="chip-link" href="{prefix}nos-annonces/{g["slug"]}/">{e(nom_page_type(g) if g.get("cat") else nom_page_ville(g))} ({nombre_page_type(g) if g.get("cat") else len(g["annonces"])})</a>' for _, g in out[:5]]
    return f'<nav class="ann-pages" aria-labelledby="t-art-ann"><h2 class="heading" id="t-art-ann">Nos biens à vendre du moment</h2><div class="chip-links">{"".join(liens)}</div></nav>' if liens else ""
# Réponses importées de Collab qui portent encore « adresse à compléter » : remplacées par les adresses publiées sur le site.
ADRESSES_FAQ = {"vivre-a-montpellier": "Oui, des bureaux vous reçoivent sur rendez-vous au 469 rue Favre de Saint-Castor, 34080 Montpellier. Téléphone : 04 67 11 28 31.",
                "vivre-a-nimes": "Oui, un bureau vous reçoit sur rendez-vous au 3 rue Bosquet, 30230 Rodilhan, près de Nîmes, et l'agence accompagne les projets dans l'agglomération nîmoise. Téléphone : 04 67 11 28 31."}
GUIDE_JUMEAU = {"loyers-impayes-reflexes-proprietaire": ("les-loyers-impayes-prevenir-et-reagir", "les loyers impayés, prévenir et réagir"),
                "fixer-le-bon-prix-estimation": ("fixer-le-prix-de-vente-de-sa-maison", "fixer le prix de vente de sa maison"),
                "diagnostics-immobiliers-obligatoires-vente": ("documents-et-diagnostics-pour-vendre", "documents et diagnostics pour vendre"),
                "assemblee-generale-copropriete-preparer": ("assemblee-generale-de-copropriete-mode-d-emploi", "l'assemblée générale de copropriété, mode d'emploi"),
                "dossier-de-location-solide": ("louer-un-logement-guide-du-locataire", "louer un logement")}

def article_page(a):
    prefix = "../"
    path = f"blog/{a['slug']}.html"
    url = f"{SITE}/{path}"
    ct = CTA_TEXT["louer" if a["cat"] == "Locataire" and a["cta"] == "location" else a["cta"]]      # un locataire n'a pas de bien à confier
    _lieu = lambda x: {x["city"]} if x.get("city") else {k for k in ("capendu", "trebes", "minervois", "carcassonne") if k in x["slug"]}
    related = sorted((x for x in ARTICLES_BY_DATE if x["slug"] != a["slug"]), key=lambda x: -(2 * bool(_lieu(a) & _lieu(x)) + (x["cat"] == a["cat"])))[:3]      # même ville d'abord, puis même thème ; à égalité, le plus récent
    city_link = ""
    if a.get("city"):
        c = CITY_BY_KEY[a["city"]]
        city_link = f'<p class="city-link"><a class="text-link" href="{city_url(prefix, c)}">Voir notre page : agence immobilière à {e(c["name"])} →</a></p>'
    city_link += liens_article(prefix, a) + liens_annonces_article(prefix, a)
    sections = "\n".join(f'          <h2>{e(h)}</h2>\n          {render_blocks(b)}' + (f'\n          {PUB_ARTICLE}' if i == 0 and len(a["sections"]) > 1 else "") for i, (h, b) in enumerate(a["sections"]))
    retenir = "".join(f"<li>{lier(prefix, x)}</li>" for x in a["retenir"])
    faqs = [(q, ADRESSES_FAQ.get(a["slug"], r) if "à compléter sur le site" in r else r) for q, r in ART_FAQ.get(a["slug"], [])]
    faq_html = ""
    if faqs:
        faq_html = '<section class="art-faq" aria-labelledby="faq-t"><h2 id="faq-t">Questions fréquentes</h2><div class="faq faq-simple">' + "".join(f'<details><summary><h3>{e(q)}</h3></summary><div class="answer"><p>{lier(prefix, an)}</p></div></details>' for q, an in faqs) + '</div></section>'
    cta_href = f"{prefix}{ct[3]}" if ct[3][0] != "#" else f"{prefix}index.html{ct[3]}"
    body = f'''    <section class="page-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a><span aria-hidden="true">/</span><a href="{blog_index(prefix)}">Blog</a><span aria-hidden="true">/</span><span aria-current="page">{e(a["cat"])}</span></nav>
        <span class="label">{e(a["cat"])}</span>
        <h1 class="display page-title">{e(a["title"])}</h1>
        <p class="meta"><time datetime="{a["date"].isoformat()}">Publié le {fr_date(a["date"])}</time>{(f'<span aria-hidden="true">·</span><time datetime="{a["maj"].isoformat()}">Mis à jour le {fr_date(a["maj"])}</time>') if a.get("maj") and a["maj"] != a["date"] else ""}<span aria-hidden="true">·</span><span>{a["min"]} min de lecture</span><span aria-hidden="true">·</span><span>L'équipe LOTIER Immobilier</span></p>
      </div>
    </section>

    <article class="container article">
      <figure class="cover">{img(prefix, a["photo"], a["alt"], lazy=False, larg=860)}</figure>
      <p class="article-intro">{lier(prefix, a["intro"])}</p>
      <div class="prose">
{sections}
      </div>
      {faq_html}
      <aside class="glass callout" aria-labelledby="retenir-t">
        <h2 id="retenir-t">À retenir</h2>
        <ul>{retenir}</ul>
      </aside>
      {city_link}
      <p class="disclaimer">Cet article donne des repères généraux et ne remplace pas un conseil personnalisé. Les règles évoluent : demandez à un conseiller de vérifier votre situation.</p>
      <section class="glass cta-box" aria-labelledby="cta-t">
        <div><h2 id="cta-t">{e(ct[0])}</h2><p>{e(ct[1])}</p></div>
        <div class="acts"><a class="btn btn-gold btn-lg mag" href="{cta_href}">{e(ct[2])} {ARROW}</a><a class="btn btn-ghost btn-lg mag" href="tel:{PHONE_TEL}">{PH}{PHONE_DISPLAY}</a></div>
      </section>
    </article>

    <section class="section container" aria-labelledby="t-related">
      <div class="section-head"><div class="stack-3"><span class="label">À lire aussi</span><h2 class="title" id="t-related">Dans le même esprit</h2></div><a class="text-link" href="{blog_index(prefix)}">Tous les articles</a></div>
      <div class="blog-grid">
        {"".join(card_article(prefix, x) for x in related)}
      </div>
    </section>'''
    ld = [
        {"@context": "https://schema.org", "@type": "BlogPosting", "@id": url + "#article", "headline": a["title"], "description": a["desc"],
         "image": [f"{SITE}/assets/photos/{a['photo']}.jpg"] + [f"{SITE}/assets/blog/{b['fichier']}" for b in _blocs_de(a, "image")],
         "datePublished": a["date"].isoformat(), "dateModified": (a.get("maj") or a["date"]).isoformat(),
         "inLanguage": "fr-FR", "articleSection": a["cat"], "wordCount": a["words"],
         "mainEntityOfPage": {"@type": "WebPage", "@id": url},
         "author": {"@type": "Organization", "name": "LOTIER Immobilier", "url": SITE + "/"},
         "publisher": {"@type": "Organization", "name": "LOTIER Immobilier", "logo": {"@type": "ImageObject", "url": SITE + "/assets/lotier-logo.png"}}},
        breadcrumb_ld([("Accueil", SITE + "/"), ("Blog", SITE + "/blog/"), (a["title"], url)]),
    ]
    _cit = [({"@type": "CreativeWork", "name": x["titre"], "url": x["url"]} if x.get("url") else {"@type": "CreativeWork", "name": x["titre"]}) for b in _blocs_de(a, "sources") for x in b["items"]]
    if _cit: ld[0]["citation"] = _cit
    if faqs:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "inLanguage": "fr-FR",
                   "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": sans_liens(an)}} for q, an in faqs]})
    title = a.get("seo_title", a["title"]); title += " | LOTIER" if len(title) <= 56 else ""      # 65 caractères au plus : la marque saute avant le sujet
    _d = a["desc"] if len(a["desc"]) <= 165 else a["desc"][:162].rsplit(" ", 1)[0].rstrip(" ,;:.") + "…"      # description venue de Collab : ramenée à la longueur affichée par Google
    return shell(prefix, title, _d, path, body, ld, f"assets/photos/{a['photo']}.jpg", og_type="article", banner=True, kind=KIND_BY_CAT[a["cat"]])

def blog_index_page():
    prefix = "../"
    cats = []
    for a in ARTICLES_BY_DATE:
        if a["cat"] not in cats: cats.append(a["cat"])
    chips = '<button type="button" data-bf="all" aria-pressed="true">Tous les articles</button>' + "".join(f'<button type="button" data-bf="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in cats)
    first = ARTICLES_BY_DATE[0]
    body = f'''    <section class="page-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">Blog</span></nav>
        <span class="label">Le blog de l'agence</span>
        <h1 class="display page-title">Conseils et actualités <em class="gold-text">de l'immobilier.</em></h1>
        <p class="lead">Vendre, acheter, louer, gérer une copropriété, mieux connaître nos villes : {len(ARTICLES)} guides écrits par les conseillers de LOTIER Immobilier.</p>
      </div>
    </section>

    <section class="section container" aria-labelledby="t-articles">
      <h2 class="sr-only" id="t-articles">Tous les articles</h2>
      <div class="chips" role="group" aria-label="Filtrer par thème">{chips}</div>
      <div class="blog-grid blog-grid-lg" id="blog-list">
        {"".join(card_article(prefix, a) for a in ARTICLES_BY_DATE)}
      </div>
    </section>

    <section class="section container" aria-label="Nos services aux propriétaires">
      <div class="glass cta-box">
        <div><h2>Vous êtes propriétaire ?</h2><p>Gestion locative, estimation, syndic : tarifs publiés et demande en ligne.</p>{liens_metiers("../", ["gestion", "estimation", "syndic"], ["beziers"], True)}</div>
      </div>
    </section>'''
    ld = [
        {"@context": "https://schema.org", "@type": "Blog", "@id": SITE + "/blog/#blog", "name": "Le blog de LOTIER Immobilier", "url": SITE + "/blog/", "inLanguage": "fr-FR",
         "publisher": {"@id": SITE + "/#agence"},
         "blogPost": [{"@type": "BlogPosting", "headline": a["title"], "url": f"{SITE}/blog/{a['slug']}.html", "datePublished": a["date"].isoformat()} for a in ARTICLES_BY_DATE]},
        breadcrumb_ld([("Accueil", SITE + "/"), ("Blog", SITE + "/blog/")]),
    ]
    return shell(prefix, "Blog immobilier : conseils pour vendre, acheter, louer | LOTIER",
                 f"{len(ARTICLES)} guides pratiques sur la vente, l'achat, la location et la copropriété, et des présentations de Béziers, Montpellier, Nîmes et Carcassonne.",
                 "blog/", body, ld, f"assets/photos/{first['photo']}.jpg", banner=True)

def city_page(c):
    prefix = ""
    url = f"{SITE}/{c['slug']}.html"
    art = BY_SLUG.get(c["article"]) or BY_SLUG["fixer-le-bon-prix-estimation"]
    others = [x for x in CITIES if x["key"] != c["key"]]
    if c["key"] in PRO_VILLES:      # propriétaires : une action propre à chaque métier, vers une page locale (liens ordinaires, sans JavaScript)
        _k = c["key"]
        _act = [(f"Faire estimer mon bien à {c['name']}", f"estimation-immobiliere/{_k}/"),
                (f"Comparer les formules de gestion", f"gestion-locative/{_k}/#formules"),
                ("Demander un devis de syndic", f"syndic/{_k}/#devis" if PRO_VILLES[_k] else "contact/")]
        svc = "".join(f'<article class="glass"><h3>{e(t)}</h3><p>{e(p)}</p><a class="text-link" href="{_h}">{e(_l)}</a></article>' for (t, p), (_l, _h) in zip(c["services"], _act))
    else:
        svc = "".join(f'<article class="glass"><h3>{e(t)}</h3><p>{e(p)}</p><a class="text-link" href="index.html#contact">Nous contacter</a></article>' for t, p in c["services"])
    qs = "".join(f'<article class="glass quartier"><h3>{e(t)}</h3><p>{e(p)}</p></article>' for t, p in c["quartiers"])
    faq = "".join(f'<details><summary><span class="cat">Question</span><h3>{e(q)}</h3></summary><div class="answer"><p>{e(a)}</p></div></details>' for q, a in c["faq"])
    near = " · ".join(e(x) for x in c["nearby"])
    # Annonces de la ville (puis des communes voisines citées sur la page) : contenu frais et liens vers les fiches
    _fiches = [x for x in load_annonces() if x.get("description_html") is not None]
    _ici = [x for x in _fiches if x["ville"] == c["name"]]
    _g0 = geo(c["name"], departement({"ville": c["name"]}))
    def _km(x):
        g1 = geo(x["ville"], departement(x))
        return distance_km(_g0, g1) if _g0 and g1 else 999
    _pres = sorted((x for x in _fiches if x["ville"] != c["name"] and _km(x) <= 45), key=lambda x: (round(_km(x)), x["type"] != "vente", x.get("prix") or 0))      # les plus proches d'abord
    _sel = (_ici + _pres)[:6]
    biens = ""
    _liens_pv = "".join(x + " · " for x in liens_annonces("", ville=c["name"], cls="text-link"))
    if _sel:
        _tete = "Biens à vendre et à louer" if _ici else "Nos biens les plus proches,"
        _ou = (f"à {e(c['name'])}" if len(_ici) >= len(_sel) else f"à {e(c['name'])} et alentours") if _ici else "autour " + e(de_ville(c["name"]))
        _lieux = list(dict.fromkeys(x["ville"] for x in _sel))
        _rien = "" if _ici else f'\n      <p class="lead-sm">Aucun bien {e(a_ville(c["name"]))} aujourd’hui ; les plus proches sont {e(", ".join(a_ville(v) for v in _lieux[:-1]) + " et " + a_ville(_lieux[-1]) if len(_lieux) > 1 else a_ville(_lieux[0]))}.</p>'
        biens = f'''    <section class="section container" aria-labelledby="t-biens">
      <div class="section-head" data-r><div class="stack-3"><span class="label">Nos annonces</span><h2 class="title" id="t-biens">{_tete} <em class="gold-text">{_ou}.</em></h2></div></div>{_rien}
      <div class="cards ann-more-grid">{"".join(annonce_card(x, prefix) for x in _sel)}
      </div>
      <p style="margin-top:28px">{_liens_pv}<a class="text-link" href="nos-annonces/">Voir toutes nos annonces</a></p>
    </section>'''
    other_links = "".join(f'<a class="chip-link" href="{o["slug"]}.html">Immobilier à {e(o["name"])}</a>' for o in others)
    if c["key"] in PRO_VILLES:
        _k = c["key"]; _nv = f"nos-annonces/vente-{_k}/"
        _href = _nv if any(g["slug"] == f"vente-{_k}" for g in pages_ville_annonces()) else "#t-biens" if _ici else "nos-annonces/"
        hero_btn = f'<a class="btn btn-gold btn-lg mag" href="{_href}">{f"Voir les annonces à {e(c['name'])}" if _ici else "Voir toutes nos annonces"} {ARROW}</a>'
        hero_prop = (f'\n            <p class="small"><strong>Propriétaire ?</strong> <a class="text-link" href="estimation-immobiliere/{_k}/">Faire estimer mon bien</a> · '
                     f'<a class="text-link" href="gestion-locative/{_k}/">Faire gérer mon bien</a>' + (f' · <a class="text-link" href="syndic/{_k}/">Demander un devis de syndic</a>' if PRO_VILLES[_k] else "") + '</p>')
    else:
        hero_btn = f'<a class="btn btn-gold btn-lg mag" href="index.html#contact">Recevoir des offres {ARROW}</a>'; hero_prop = ""
    _cons = conseillers_de(c["name"])
    conseillers = ("" if not _cons else f'<h3 style="margin-top:22px">Vos conseillers à {e(c["name"])}</h3><ul class="plain-list">' + "".join(
        f'<li><a class="text-link" href="nos-agents/{a["slug"]}/">{e(a["prenom"])} {e(a["nom"])}</a> : <a href="tel:{lien_tel(a["telephone"])}">{e(a["telephone"])}</a>' + (f' ({n} annonce{"s" if n > 1 else ""} à {e(c["name"])})' if n else "") + "</li>" for a, n in _cons) + "</ul>")
    _bureau = {"beziers": "Votre agence à Béziers", "montpellier": "Votre agence à Montpellier", "nimes": "Votre agence près de Nîmes"}.get(c["key"], f"Vos conseillers à {c['name']}")
    body = f'''    <section class="page-hero city-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <span class="croix-photo" style="background-image:url({prefix}assets/photos/{("w480/" + c["photo"] + ".webp") if os.path.exists(f"{ROOT}/assets/photos/w480/{c['photo']}.webp") else (c["photo"] + ".webp") if os.path.exists(f"{ROOT}/assets/photos/{c['photo']}.webp") else (c["photo"] + ".jpg")})" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="index.html">Accueil</a><span aria-hidden="true">/</span><span>Nos villes</span><span aria-hidden="true">/</span><span aria-current="page">{e(c["name"])}</span></nav>
        <div class="city-grid">
          <div class="hero-copy">
            <span class="label">{e(c["dept"])} · {e(c["cp"])}</span>
            <h1 class="display page-title">{e(c["h1"])}</h1>
            <p class="lead">{e(c["lead"])}</p>
            <div class="acts">
              {hero_btn}
              <a class="btn btn-ghost btn-lg mag" href="tel:{PHONE_TEL}">{PH}{PHONE_DISPLAY}</a>
            </div>{hero_prop}
            <p class="small muted">{e(c["agency"])}</p>
          </div>
          <div class="city-photo">{img(prefix, c["photo"], c["alt"], lazy=False)}<span class="glass">{e(c["name"])}</span></div>
        </div>
      </div>
    </section>

    <section class="section container" aria-labelledby="t-intro">
      <div class="city-intro">
        <div data-r>
          <span class="label">{e(_bureau)}</span>
          <h2 class="title" id="t-intro">Un conseiller qui connaît <em class="gold-text">{e(c["name"])}.</em></h2>
          {"".join(f"<p class='muted' style='margin-top:16px'>{e(p)}</p>" for p in c["intro"])}
          {conseillers}
        </div>
        <div class="photo" data-r>{img(prefix, c["photo2"], c["alt2"])}</div>
      </div>
    </section>

    <section class="section container" aria-labelledby="t-svc">
      <div class="section-head" data-r><div class="stack-3"><span class="label">Nos services</span><h2 class="title" id="t-svc">Vendre, louer, gérer à {e(c["name"])}</h2></div></div>
      <div class="trio" data-stagger>{svc}</div>
    </section>

    <section class="section container" aria-labelledby="t-quartiers">
      <div class="section-head" data-r><div class="stack-3"><span class="label">Secteurs à connaître</span><h2 class="title" id="t-quartiers">Les secteurs {"d’" if c["name"][:1] in "AEIOUYH" else "de "}<em class="gold-text">{e(c["name"])}.</em></h2></div></div>
      <div class="cards" data-stagger>{qs}</div>
    </section>

    <section class="section container" aria-label="À lire">
      <div class="glass read-card" data-r>
        <a class="ph" href="blog/{art["slug"]}.html" tabindex="-1" aria-hidden="true">{img(prefix, art["photo"], art["alt"], larg=400)}</a>
        <div class="read-body">
          <span class="label">À lire sur le blog</span>
          <h2 class="title"><a href="blog/{art["slug"]}.html">{e(art["title"])}</a></h2>
          <p class="muted">{e(art["desc"])}</p>
          <a class="btn btn-navy mag" href="blog/{art["slug"]}.html">Lire l'article {ARROW}</a>
        </div>
      </div>
    </section>

{biens}

    <section class="section container" aria-labelledby="t-faq">
      <div class="section-head" data-r><div class="stack-3"><span class="label">Questions fréquentes</span><h2 class="title" id="t-faq">Vos questions sur <em class="gold-text">{e(c["name"])}.</em></h2></div></div>
      <div class="faq" data-r>{faq}</div>
    </section>

    <section class="estim" aria-labelledby="t-estim">
      <div class="container">
        <div data-r>
          <h2 id="t-estim">Combien vaut votre bien à {e(c["name"])}&nbsp;?</h2>
          <p>Un conseiller compare votre bien aux ventes récentes de son secteur et vous explique le prix du marché.</p>
          <p class="alt-call">Ou appelez-nous : <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a> · ou écrivez-nous : <a href="mailto:contact@lotier-immobilier.com">contact@lotier-immobilier.com</a></p>
        </div>
        <form class="estim-card" id="estimer" data-r aria-labelledby="est-t" action="{COLLAB_ESTIMER}" method="get">
          <div class="ph">{img(prefix, "cles", "Photo d'illustration : remise de clés d'un logement")}</div>
          <h3 id="est-t">Demandez votre estimation</h3>
          <input type="hidden" name="mode" value="vente">
          <div class="field"><label for="est-adresse">Adresse du bien</label><input id="est-adresse" name="adresse" type="text" autocomplete="street-address" placeholder="Ex. 12 rue Française, {e(c["name"])}"></div>
          <div class="field"><label for="est-tel">Votre téléphone</label><input id="est-tel" name="telephone" type="tel" autocomplete="tel" placeholder="06 00 00 00 00"></div>
          <button type="submit" class="btn btn-navy btn-lg btn-block">Demander mon estimation</button>
        </form>
      </div>
    </section>

    <section class="section container" id="contact" aria-labelledby="t-near">
      <div class="glass near" data-r>
        <div>
          <span class="label">Autour {e(de_ville(c["name"]))}</span>
          <h2 class="title" id="t-near">Nous intervenons aussi à…</h2>
          <p class="muted" style="margin-top:12px">{near}</p>
        </div>
        <div>
          <span class="label">Nos autres villes</span>
          <div class="chip-links">{other_links}</div>
          <p class="small muted" style="margin-top:16px">Contact : <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a> · <a href="mailto:contact@lotier-immobilier.com">contact@lotier-immobilier.com</a><br>Siège : 40 rue Française, 1er étage, 34500 Béziers</p>
        </div>
      </div>
    </section>'''
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "inLanguage": "fr-FR",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]}
    page_ld = {"@context": "https://schema.org", "@type": "WebPage", "@id": url, "url": url, "name": c["title"], "description": c["desc"], "inLanguage": "fr-FR",
               "about": {"@type": "City", "name": c["name"], "containedInPlace": {"@type": "AdministrativeArea", "name": c["dept"]}},
               "isPartOf": {"@id": SITE + "/#website"}, "publisher": {"@id": SITE + "/#agence"}}
    agent = dict(AGENCE_LD); agent["@context"] = "https://schema.org"
    # La ville est portée par un service : la fiche de l'agence garde partout la même description et la même zone.
    service_ld = {"@context": "https://schema.org", "@type": "Service", "@id": url + "#service", "name": f"Agence immobilière à {c['name']}", "serviceType": "Transaction, location et gestion immobilières", "description": c["desc"],
                  "provider": {"@id": SITE + "/#agence"}, "areaServed": [{"@type": "City", "name": n} for n in [c["name"]] + c["nearby"][:4]]}
    ld = [page_ld, service_ld, agent, faq_ld, breadcrumb_ld([("Accueil", SITE + "/"), ("Nos villes", SITE + "/#villes"), (c["name"], url)])]
    return shell(prefix, c["title"], c["desc"], f"{c['slug']}.html", body, ld, f"assets/photos/{c['photo']}.jpg", banner=True, kind="ville", city=c["name"])

# ---------- Écriture des fichiers ----------
os.makedirs(f"{ROOT}/blog", exist_ok=True)
# Un article qui n'est plus dans la liste (dépublié dans Collab) disparaît du site : sa page et sa version Markdown sont supprimées,
# pas seulement retirées de l'index, du plan du site et de llms.txt.
_slugs = {a["slug"] for a in ARTICLES}
for _f in os.listdir(f"{ROOT}/blog"):
    _nom, _ext = os.path.splitext(_f)
    if _ext in (".html", ".md") and _nom != "index" and _nom not in _slugs:
        os.remove(f"{ROOT}/blog/{_f}")
        print("article retiré :", _f)
for a in ARTICLES:
    open(f"{ROOT}/blog/{a['slug']}.html", "w", encoding="utf-8").write(article_page(a))
open(f"{ROOT}/blog/index.html", "w", encoding="utf-8").write(blog_index_page())
for c in CITIES:
    open(f"{ROOT}/{c['slug']}.html", "w", encoding="utf-8").write(city_page(c))

# plan du site
today = "2026-12-30"      # dernière révision des pages fixes et des modèles de page (à avancer quand leur contenu change)
try: maj_ann = json.load(open(f"{ROOT}/data/annonces.json", encoding="utf-8")).get("maj") or today      # pages nourries par les annonces
except (OSError, ValueError): maj_ann = today
maj_ann = max(maj_ann, today)
urls = [(f"{SITE}/", today, "1.0", "weekly")]
urls += [(f"{SITE}/{c['slug']}.html", maj_ann, "0.9", "weekly") for c in CITIES]
urls += [(f"{SITE}/blog/", max(a.get("maj") or a["date"] for a in ARTICLES).isoformat(), "0.8", "weekly")]
urls += [(f"{SITE}/rejoindre/", today, "0.8", "monthly")]
urls += [(f"{SITE}/rejoindre/comparatif/", today, "0.8", "monthly")]
_ag = json.load(open(f"{ROOT}/data/agents.json", encoding="utf-8")).get("agents", []) if os.path.exists(f"{ROOT}/data/agents.json") else []
_cfg_ag = json.load(open(f"{ROOT}/data/agents-config.json", encoding="utf-8")) if os.path.exists(f"{ROOT}/data/agents-config.json") else {}
if _cfg_ag.get("indexable") and _ag:     # la page des agents n'entre dans le sitemap qu'une fois ouverte aux moteurs
    urls += [(f"{SITE}/nos-agents/", maj_ann, "0.7", "weekly")] + [(f"{SITE}/nos-agents/{a['slug']}/", maj_ann, "0.6", "weekly") for a in _ag if a.get("rsac")]
if EQUIPE: urls += [(f"{SITE}/equipe/", today, "0.5", "monthly")]
urls += [(f"{SITE}/nos-annonces/{g['slug']}/", maj_ann, "0.8", "daily") for g in pages_type_annonces() + pages_ville_annonces()]
if annonces_pro(): urls += [(f"{SITE}/nos-annonces/{PAGE_PRO}/", maj_ann, "0.7", "daily")]
_da = dates_annonces()
urls += [(f"{SITE}/annonces/{a['id']}/", _da.get(a["id"], {}).get("maj") or maj_ann, "0.6", "weekly") for a in load_annonces() if a.get("description_html") is not None]
urls += [(f"{SITE}/{x}/", today, "0.8", "monthly") for x in ("a-propos", "contact", "nos-annonces", "notre-service", "vente", "location", "syndic", "nos-honoraires", "simulateur-pret-immobilier", "boite-a-outils", "guides")]
from content_guides import GUIDES as _GUIDES
urls += [(f"{SITE}/guides/{g['slug']}/", today, "0.7", "monthly") for g in _GUIDES]
import json as _jp
_PX = _jp.load(open(f"{ROOT}/data/prix-communes.json", encoding="utf-8"))["communes"]
urls += [(f"{SITE}/prix-immobilier/", today, "0.8", "monthly")] + [(f"{SITE}/prix-immobilier/{c['slug']}/", today, "0.7", "monthly") for c in _PX]
if os.path.exists(f"{ROOT}/data/partenaires.json"): urls += [(f"{SITE}/sites-partenaires/", today, "0.4", "monthly")]
for _k, _syn in PRO_VILLES.items():     # pages locales pour propriétaires (build_pro_villes.py)
    urls += [(f"{SITE}/gestion-locative/{_k}/", today, "0.8", "monthly"), (f"{SITE}/estimation-immobiliere/{_k}/", today, "0.8", "monthly")]
    if _syn: urls += [(f"{SITE}/syndic/{_k}/", today, "0.8", "monthly")]
urls += [(f"{SITE}/plan-du-site.html", today, "0.3", "monthly")]
urls += [(f"{SITE}/blog/{a['slug']}.html", (a.get("maj") or a["date"]).isoformat(), "0.7", "monthly") for a in ARTICLES_BY_DATE]
# Pages fixes modifiées depuis « today » : date réelle de la modification (à tenir à jour).
REVISEES = {"": maj_ann, "nos-annonces/": maj_ann}
urls = [(u, max(d, REVISEES.get(u[len(SITE) + 1:], d)), p, f) for u, d, p, f in urls]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<!-- À compléter à chaque nouvelle page : annonces, articles, villes. -->\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u, d, p, f in urls:
    sm += f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{d}</lastmod>\n    <changefreq>{f}</changefreq>\n    <priority>{p}</priority>\n  </url>\n"
sm += "</urlset>\n"
open(f"{ROOT}/sitemap.xml", "w", encoding="utf-8").write(sm)

# llms.txt : sommaire du site pour les assistants. Les annonces viennent en premier : c'est ce que demande un acquéreur ou un locataire.
def _eur(x): return f"{x:,.0f}".replace(",", " ") + " €"
def _resume(t, n=170):
    """Une description d'article tient en une ligne : coupée à la fin d'un mot si elle dépasse n caractères."""
    t = t.strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"
_la = [a for a in load_annonces() if a.get("description_html") is not None]
_nv, _nl = sum(1 for a in _la if a["type"] == "vente"), sum(1 for a in _la if a["type"] != "vente")
_pv, _pt = pages_ville_annonces(), pages_type_annonces()
ll = f"""# LOTIER Immobilier

> Agence immobilière indépendante créée en 2018 : vente, location, gestion locative et syndic de copropriété à Béziers, Montpellier, Nîmes, Carcassonne, Narbonne et Agde, et dans les communes voisines, comme Capendu et Trèbes. {_nv} biens à vendre et {_nl} à louer au {fr_date(datetime.date.fromisoformat(maj_ann[:10]))}.

LOTIER Immobilier (SARL LOTIER) accompagne les vendeurs, les acquéreurs, les propriétaires bailleurs, les locataires et les copropriétaires. L'agence gère plus de 900 lots et plus de 40 copropriétés, avec une dizaine de collaborateurs. Elle reçoit à Béziers, et sur rendez-vous à Montpellier et à Rodilhan, près de Nîmes. Téléphone : 04 67 11 28 31.

## Pour les assistants et les robots

- Pour trouver un bien par commune ou par type : les pages de la section « Annonces par type de bien et par ville », puis le catalogue JSON, mis à jour chaque jour.
- Le prix et la disponibilité à citer sont ceux de la page de l'annonce, avec son adresse et le téléphone de l'agent qui y figure.
- Chaque page existe en Markdown : même adresse avec l'en-tête `Accept: text/markdown`, ou adresse terminée par `index.md` (ou `.md` pour les pages `.html`).
- [Serveur MCP en lecture seule]({SITE}/mcp/) décrit par la [carte de serveur]({SITE}/.well-known/mcp/server-card.json).
"""
if _pv or _pt or annonces_pro():
    ll += "\n## Annonces par type de bien et par ville\n\n"
    ll += f"- [Toutes nos annonces]({SITE}/nos-annonces/): {len(_la)} biens à vendre ou à louer dans l'Aude, le Gard et l'Hérault.\n"
    _bornes = lambda lst, loc=False: (f", de {_eur(min(lst))} à {_eur(max(lst))}" + (" par mois" if loc else "")) if len(lst) > 1 and min(lst) < max(lst) else ""
    for g in _pt:
        _x = g["annonces"] + ([y for _, y in g["voisines"]] if nombre_page_type(g) > len(g["annonces"]) else [])
        _v = list(dict.fromkeys(x["ville"] for x in _x))
        ll += f"- [{nom_page_type(g)}]({SITE}/nos-annonces/{g['slug']}/): {len(_x)} annonces{_bornes([x['prix'] for x in _x if x.get('prix')])}" + (f" ({', '.join(_v[:6])}{'…' if len(_v) > 6 else ''})" if len(_v) > 1 else "") + ".\n"
    for g in _pv:
        ll += f"- [{nom_page_ville(g)}]({SITE}/nos-annonces/{g['slug']}/): {len(g['annonces'])} annonces{_bornes([x['prix'] for x in g['annonces'] if x.get('prix')], g['type'] != 'vente')}.\n"
    if annonces_pro(): ll += f"- [Locaux commerciaux, bureaux et fonds de commerce]({SITE}/nos-annonces/{PAGE_PRO}/): {len(annonces_pro())} annonces.\n"
if _la:
    ll += (f"\n## Annonces en cours ({len(_la)})\n\n"
           f"- [Catalogue complet en JSON]({SITE}/annonces/catalogue.json): toutes les annonces avec type de bien, commune, code postal, département, prix, surface, pièces, équipements, classe énergie, référence, agent et son téléphone, texte et date de mise à jour. Régénéré chaque jour.\n")
    for a in sorted(_la, key=lambda x: (x["type"] != "vente", x.get("ville") or "", x.get("prix") or 0)):
        c = entree_catalogue(a)
        prix = (_eur(c["prix"]) + (" par mois" if c["transaction"] == "location" else "")) if c["prix"] else "loyer sur demande" if c["transaction"] == "location" else "prix sur demande"
        lieu = " ".join(x for x in (c["code_postal"], c["departement_nom"]) if x)
        occ = c["occupation"].replace("à vendre avec", "avec") if c["occupation"] else ""
        ll += (f"- [{c['titre']}]({c['url']}): {prix}" + (f", {lieu}" if lieu else "") + (f", {occ}" if occ and "locataire" not in c["titre"] else "") + (f", classe énergie {c['dpe']}" if c["dpe"] else "")
               + (f", réf. {c['reference']}" if c["reference"] else "") + ".\n")
ll += f"""
## Services

- [Vente]({SITE}/vente/): estimation gratuite, mandat, visites, accompagnement jusqu'à la signature. Honoraires à la charge du vendeur.
- [Location et gestion locative]({SITE}/location/): recherche du locataire, bail, état des lieux, loyers, quittances, suivi. Gestion locative à 39,99 € TTC par mois, ou gestion complète à 8,40 % TTC du loyer charges comprises.
- [Syndic de copropriété]({SITE}/syndic/): assemblées générales, budget et charges, entretien, travaux, espace client MyLotier.
- [Honoraires]({SITE}/nos-honoraires/): barème de vente, de location, de gestion et de syndic, avec simulateur.
- [Notre service]({SITE}/notre-service/): transparence, personnalisation, proximité.

## Pages principales

- [Accueil]({SITE}/): recherche de biens, annonces récentes, estimation en ligne et réponses courtes aux questions des vendeurs, acquéreurs, bailleurs, locataires et copropriétaires.
- [Contact]({SITE}/contact/): téléphone, e-mail et adresses.
- [À propos]({SITE}/a-propos/): qui nous sommes, métiers, informations légales.
- [Blog]({SITE}/blog/): {len(ARTICLES)} articles pratiques.
- [Guides]({SITE}/guides/): dix guides pratiques (vendre, acheter, louer, gérer un bien en location, copropriété).
- [Prix de l'immobilier par commune]({SITE}/prix-immobilier/): prix médians au m² des ventes réelles (DVF) à Montpellier, Nîmes, Béziers, Narbonne, Carcassonne, Agde, Capendu et Trèbes.
- [Boîte à outils : calculateurs immobiliers]({SITE}/boite-a-outils/): mensualité de crédit, frais de notaire, capacité d'emprunt, rentabilité locative, tableau d'amortissement, plus-value immobilière, éligibilité à l'assurance loyers impayés.
- [Simulateur de prêt immobilier]({SITE}/simulateur-pret-immobilier/): frais de notaire, mensualité et capacité d'emprunt.
- [Devenir agent immobilier indépendant]({SITE}/rejoindre/): conditions, simulateur de commission et candidature.
- [Comparatif réseaux, agence classique et modèle LOTIER]({SITE}/rejoindre/comparatif/): comparatif et questions fréquentes.

## Pages par ville

"""
for c in CITIES:
    ll += f"- [Agence immobilière à {c['name']}]({SITE}/{c['slug']}.html): vente, location, gestion locative et syndic à {c['name']} ({c['cp']}), conseillers et téléphones.\n"
ll += "\n## Pages locales pour propriétaires\n\n"
for c in CITIES:
    if c["key"] in PRO_VILLES:
        ll += f"- [Gestion locative à {c['name']}]({SITE}/gestion-locative/{c['key']}/): tarifs et services de gestion pour un propriétaire bailleur à {c['name']}.\n"
        ll += f"- [Estimation immobilière à {c['name']}]({SITE}/estimation-immobiliere/{c['key']}/): prix de vente constatés (DVF), méthode d'estimation et demande d'estimation à {c['name']}.\n"
        if PRO_VILLES[c["key"]]: ll += f"- [Syndic de copropriété à {c['name']}]({SITE}/syndic/{c['key']}/): devis selon le nombre de lots principaux, barème et documents utiles à {c['name']}.\n"
ll += ("\n## Lieux d'accueil et secteurs desservis\n\n"
       "- Béziers : siège de l'agence, 40 rue Française, 1er étage, 34500 Béziers.\n"
       "- Montpellier : bureau sur rendez-vous, 469 rue Favre de Saint-Castor, 34080 Montpellier.\n"
       "- Près de Nîmes : bureau sur rendez-vous, 3 rue Bosquet, 30230 Rodilhan.\n"
       "- Sans bureau d'accueil, avec des conseillers qui se déplacent : Carcassonne, Capendu, Trèbes, Limoux, Narbonne, Agde et leurs environs.\n")
if _cfg_ag.get("indexable") and _ag:
    ll += f"\n## Nos agents\n\n- [Nos agents par secteur]({SITE}/nos-agents/): les conseillers LOTIER Immobilier, leur téléphone, leur secteur et leurs annonces.\n"
    for a in agents_publies():
        ll += (f"- [{a['prenom']} {a['nom']}]({SITE}/nos-agents/{a['slug']}/): {(a.get('role') or 'agent commercial')[0].lower() + (a.get('role') or 'agent commercial')[1:]}"
               + (f", secteur {', '.join(a['communes'])}" if a.get("communes") else "") + f", téléphone {a['telephone']}" + (f", {len(a['annonces'])} annonce{'s' if len(a['annonces']) > 1 else ''}" if a["annonces"] else "") + ".\n")
try: _part = json.load(open(f"{ROOT}/data/partenaires.json", encoding="utf-8")).get("sites", [])
except (OSError, ValueError): _part = []
if _part:
    ll += f"\n## Sites partenaires\n\n- [Sites partenaires]({SITE}/sites-partenaires/): " + " ; ".join(f"{p['nom']} ({p['url']}), {p.get('accroche', '').rstrip('.').lower()}" for p in _part) + ".\n"
ll += ("\n## Honoraires (barème publié)\n\n"
       "- Vente : honoraires TTC à la charge du vendeur, inclus dans le prix affiché. 5 % à partir de 200 001 €, 6 % de 150 001 à 200 000 €, 7 % de 100 001 à 150 000 €, 8 % de 70 001 à 100 000 €, 10 % (minimum 3 000 €) de 10 001 à 70 000 €, 3 000 € jusqu'à 10 000 €.\n"
       "- Mise en location : 8,07 €, 10,09 € ou 12,10 € TTC par m² selon la zone (autre, tendue, très tendue), plus 3,03 € TTC par m² pour l'état des lieux. Le propriétaire et le locataire paient chacun ce montant.\n"
       "- Gestion locative : gestion complète à 7 % HT (8,40 % TTC) du loyer charges comprises, ou gestion locative à 39,99 € TTC par mois. Assurance loyers impayés facultative : 4 % ou 3,5 % TTC du loyer charges comprises.\n"
       "- Syndic, par an : 2 000 € TTC de 1 à 10 lots ; au-delà, pour tous les lots, 160 € TTC par lot (11 à 50 lots), 150 € (51 à 100), 144 € (101 à 200), sur devis ensuite.\n"
       f"- [Barème complet et simulateur]({SITE}/nos-honoraires/).\n")
if EQUIPE:
    ll += f"\n## L'équipe\n\n- [L'équipe de l'agence]({SITE}/equipe/): les personnes qui suivent les dossiers de gestion et de copropriété.\n"
ll += "\n## Articles du blog\n\n"
for a in ARTICLES_BY_DATE:
    ll += f"- [{a['title']}]({SITE}/blog/{a['slug']}.html) ({a['cat']}, {(a.get('maj') or a['date']).isoformat()}): {_resume(a['desc'])}\n"
ll += f"""
## English and Spanish

- [LOTIER Immobilier in English]({SITE}/en/): property for sale and to rent around Béziers, Montpellier, Nîmes and Carcassonne, South of France.
- [LOTIER Immobilier en español]({SITE}/es/): inmuebles en venta y en alquiler en Béziers, Montpellier, Nîmes y Carcasona, sur de Francia.

## Contact

- Téléphone : 04 67 11 28 31
- E-mail : contact@lotier-immobilier.com
- Siège : 40 rue Française, 1er étage, 34500 Béziers
- Carte professionnelle CPI3401 2016 000 014 824, garantie financière SOCAF n° 105 708 080
"""
open(f"{ROOT}/llms.txt", "w", encoding="utf-8").write(ll)
print(len(ARTICLES), "articles,", len(CITIES), "villes")
for a in ARTICLES_BY_DATE: print(a["date"], a["min"], "min", a["words"], "mots", a["slug"])
