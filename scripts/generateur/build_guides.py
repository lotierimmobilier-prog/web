# -*- coding: utf-8 -*-
"""Guides pratiques LOTIER : page d'accueil /guides/ et une page par guide /guides/<adresse>/.
Lecture en ligne (bouton « Imprimer ou enregistrer en PDF » : le navigateur produit le PDF) ; aucune collecte de données."""
import os, json, re, datetime
from common import *
from content_guides import GUIDES

PARU = datetime.date(2026, 12, 5)
DATE = datetime.date(2026, 12, 30)      # dernière mise à jour des guides
ROOTG = f"{ROOT}/guides"
BY = {g["slug"]: g for g in GUIDES}
ART = {a["slug"]: a for a in ARTICLES}

def mots(g):
    t = g["intro"] + " ".join(p for _, ps, _b in g["etapes"] for p in ps) + " ".join(g["check"])
    return len(t.split())

def minutes(g):
    return max(3, round(mots(g) / 190))

def blog_titre(slug):
    a = ART.get(slug)
    return (a.get("title") or a.get("titre")) if a else None

def liens_acheteur(prefix):
    """Guide de l'acheteur : maisons à vendre par ville, toutes les annonces, simulateur."""
    maisons = [g for g in pages_type_annonces() if g["cat"] == "maison"]
    out = [f'<a class="text-link" href="{prefix}nos-annonces/{g["slug"]}/">{e(nom_page_type(g))} ({nombre_page_type(g)})</a>' for g in maisons]
    out += [f'<a class="text-link" href="{prefix}nos-annonces/?offre=vente">Tous nos biens à vendre</a>', f'<a class="text-link" href="{prefix}simulateur-pret-immobilier/">Simuler les frais de notaire et ma mensualité</a>']
    return "<ul>" + "".join(f"<li>{x}</li>" for x in out) + "</ul>"

def liens_locataire(prefix):
    """Guide du locataire : logements à louer par ville, puis toutes les locations."""
    out = [f'<a class="text-link" href="{prefix}nos-annonces/{g["slug"]}/">{e(nom_page_ville(g))} ({len(g["annonces"])})</a>' for g in pages_ville_annonces() if g["type"] == "location"]
    out.append(f'<a class="text-link" href="{prefix}nos-annonces/?offre=location">Tous nos biens à louer</a>')
    return "<ul>" + "".join(f"<li>{x}</li>" for x in out) + "</ul>"

def card(g, prefix):
    return (f'<article class="guide-card"><span class="guide-cat">{e(g["cat"])}</span><h3><a href="{prefix}guides/{g["slug"]}/">{e(g["titre"])}</a></h3>'
            f'<p>{e(g["desc"])}</p><span class="guide-lire">{minutes(g)} min de lecture</span></article>')

def page_guide(g):
    prefix = "../../"
    toc = "".join(f'<li><a href="#etape-{i}">{e(t)}</a></li>' for i, (t, _p, _b) in enumerate(g["etapes"], 1))
    steps = ""
    for i, (t, ps, box) in enumerate(g["etapes"], 1):
        steps += f'<section class="guide-etape" id="etape-{i}"><h2><span class="guide-num" aria-hidden="true">{i}</span>{e(t)}</h2>' + "".join(f"<p>{e(p)}</p>" for p in ps)
        if box: steps += f'<p class="guide-box">{e(box)}</p>'
        steps += "</section>"
        if i == 1 and len(g["etapes"]) > 1: steps += PUB_ARTICLE
    check = "".join(f"<li>{e(c)}</li>" for c in g["check"])
    faq = "".join(f'<details><summary><h3>{e(q)}</h3></summary><div class="answer"><p>{e(a)}</p></div></details>' for q, a in g["faq"])
    liens = "".join(f'<li><a class="text-link" href="{prefix}guides/{s}/">{e(BY[s]["titre"])}</a></li>' for s in g["liens"])
    blogs = "".join(f'<li><a class="text-link" href="{prefix}blog/{s}.html">{e(blog_titre(s))}</a></li>' for s in g["blog"] if blog_titre(s))
    metier = {"Bailleur": liens_metiers(prefix, ["gestion"], VILLES_SIEGE), "Vendre": liens_metiers(prefix, ["estimation"], VILLES_SIEGE),
              "Copropriété": liens_metiers(prefix, ["syndic"], VILLES_SIEGE), "Acheter": liens_acheteur(prefix) + liens_metiers(prefix, ["prix"]), "Locataire": liens_locataire(prefix)}.get(g["cat"], "")
    srcs = "".join(f'<li><a class="text-link" href="{s["url"]}" rel="noopener" target="_blank">{e(s["titre"])}</a></li>' for s in g["src"])
    body = f'''    <section class="page-hero guide-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a><span aria-hidden="true">/</span><a href="{prefix}guides/">Guides</a><span aria-hidden="true">/</span><span aria-current="page">{e(g["cat"])}</span></nav>
        <div class="guide-meta"><span class="guide-chip">Guide LOTIER · {e(g["cat"])}</span><span class="guide-chip">{minutes(g)} min de lecture</span><span class="guide-chip">Mis à jour le {fr_date(DATE)}</span></div>
        <h1 class="display page-title">{e(g["titre"])}</h1>
        <p class="lead">{e(g["intro"])}</p>
      </div>
    </section>

    <article class="container article guide">
      <div class="guide-actions"><button type="button" class="btn btn-outline" data-print>Imprimer ou enregistrer en PDF</button></div>
      <nav class="guide-toc" aria-label="Sommaire du guide"><h2>Sommaire</h2><ol>{toc}</ol></nav>
      <div class="prose guide-corps">
        {steps}
        <section class="guide-liste" id="liste-de-controle"><h2>Votre liste de contrôle</h2><ul class="guide-check">{check}</ul></section>
        <section id="questions"><h2>Questions fréquentes</h2><div class="faq faq-simple">{faq}</div></section>
        <p class="muted small">Ce guide donne une information générale : les règles évoluent et chaque situation est particulière. Pour votre dossier, parlez-en à un conseiller LOTIER Immobilier ou au notaire.</p>
        <section class="guide-suite"><h2>Pour aller plus loin</h2>
          {metier}
          <ul>{liens}{blogs}</ul>
          <h3>Sources et informations officielles</h3><ul>{srcs}</ul>
        </section>
      </div>
    </article>'''
    url = f"{SITE}/guides/{g['slug']}/"
    ld = [breadcrumb_ld([("Accueil", SITE + "/"), ("Guides", SITE + "/guides/"), (g["titre"], url)]),
          {"@context": "https://schema.org", "@type": "Article", "@id": url + "#guide", "headline": g["titre"], "description": g["desc"], "inLanguage": "fr-FR",
           "datePublished": PARU.isoformat(), "dateModified": DATE.isoformat(), "mainEntityOfPage": url, "image": f"{SITE}/assets/og-lotier.jpg",
           "author": {"@id": SITE + "/#agence"}, "publisher": {"@id": SITE + "/#agence"}, "wordCount": mots(g)},
          {"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "inLanguage": "fr-FR",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in g["faq"]]}]
    os.makedirs(f"{ROOTG}/{g['slug']}", exist_ok=True)
    open(f"{ROOTG}/{g['slug']}/index.html", "w", encoding="utf-8").write(
        shell(prefix, g["seo"] + " | LOTIER", g["desc"], f"guides/{g['slug']}/", body, ld, "assets/og-lotier.jpg", og_type="article"))

def page_index():
    prefix = "../"
    cats = ["Vendre", "Acheter", "Bailleur", "Locataire", "Copropriété"]
    blocs = ""
    for c in cats:
        gs = [g for g in GUIDES if g["cat"] == c]
        if gs: blocs += f'<h2 class="guides-h">{e(c)}</h2><div class="guides-grid">{"".join(card(g, prefix) for g in gs)}</div>'
    title, desc = "Guides immobiliers : vendre, louer, copropriété", "Dix guides pratiques LOTIER Immobilier à lire en ligne ou à imprimer : vendre sa maison, louer, gérer un bien en location, copropriété."
    body = f'''    <section class="page-hero guide-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">Guides</span></nav>
        <h1 class="display page-title">Les guides LOTIER</h1>
        <p class="lead">Dix guides pratiques pour vendre, acheter, louer, gérer un bien en location ou comprendre la copropriété. À lire en ligne, ou à imprimer et enregistrer en PDF depuis chaque page.</p>
      </div>
    </section>
    <section class="container guides-liste">{blocs}</section>'''
    ld = [breadcrumb_ld([("Accueil", SITE + "/"), ("Guides", SITE + "/guides/")]),
          {"@context": "https://schema.org", "@type": "CollectionPage", "@id": SITE + "/guides/#liste", "name": title, "url": SITE + "/guides/", "inLanguage": "fr-FR",
           "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/guides/{g['slug']}/", "name": g["titre"]} for i, g in enumerate(GUIDES)]}}]
    os.makedirs(ROOTG, exist_ok=True)
    open(f"{ROOTG}/index.html", "w", encoding="utf-8").write(
        shell(prefix, title + " | LOTIER", desc, "guides/", body, ld, "assets/og-lotier.jpg"))

for g in GUIDES: page_guide(g)
page_index()
print(f"guides OK : {len(GUIDES)} guides")
