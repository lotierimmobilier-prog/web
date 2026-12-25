# -*- coding: utf-8 -*-
"""Pages « Prix de l'immobilier » : /prix-immobilier/ (comparatif) et /prix-immobilier/<commune>/.
Chiffres : data/prix-communes.json (base DVF de la DGFiP, prix médians au m² des ventes de maisons et d'appartements)."""
import os, json
from common import *

D = json.load(open(f"{ROOT}/data/prix-communes.json", encoding="utf-8"))
COMS = D["communes"]; PER = D["periode"]; DER = D["derniere_vente"]
SRC_DVF = ("DGFiP, demandes de valeurs foncières (DVF)", "https://app.dvf.etalab.gouv.fr/")

def n(x): return f"{x:,}".replace(",", " ")
def eur(x): return f"{n(round(x))} €"
def surf(budget, m2): return f"environ {round(budget / m2)} m²"

def exemple_budgets(c):
    m = c["maison"]["m2"]
    return [150000, 250000] if m < 3500 else [250000, 400000]

def page_commune(c):
    prefix = "../../"; nom = c["nom"]; m = c["maison"]; a = c.get("appartement")
    chiffres = [{"v": f"{n(m['m2'])} €", "l": f"Prix médian au m² des maisons vendues à {nom} ({n(m['ventes'])} ventes enregistrées)"}]
    if a: chiffres.append({"v": f"{n(a['m2'])} €", "l": f"Prix médian au m² des appartements vendus à {nom} ({n(a['ventes'])} ventes enregistrées)"})
    chiffres.append({"v": f"{DER}", "l": "Date de la vente la plus récente de la base"})
    ch = '<ul class="art-chiffres">' + "".join(f'<li><strong>{e(x["v"])}</strong><span>{e(x["l"])}</span></li>' for x in chiffres) + "</ul>"
    bud = exemple_budgets(c)
    ent = "<tr><th>Budget (hors frais de notaire)</th><th>Maison</th>" + ("<th>Appartement</th>" if a else "") + "</tr>"
    rows = "".join(f"<tr><td>{eur(b)}</td><td>{surf(b, m['m2'])}</td>" + (f"<td>{surf(b, a['m2'])}</td>" if a else "") + "</tr>" for b in bud)
    tab = f'<div class="art-table" tabindex="0" role="region" aria-label="Surface selon le budget à {e(nom)}"><table><thead>{ent}</thead><tbody>{rows}</tbody></table></div>'
    voisins = [x for x in COMS if x["slug"] != c["slug"]]
    voisins.sort(key=lambda x: abs(x["maison"]["m2"] - m["m2"]))
    liens_v = "".join(f'<li><a class="text-link" href="{prefix}prix-immobilier/{x["slug"]}/">Prix de l\'immobilier à {e(x["nom"])}</a></li>' for x in voisins[:3])
    liens = []
    if os.path.exists(f"{ROOT}/agence-immobiliere-{c['slug']}.html"): liens.append(f'<li><a class="text-link" href="{prefix}agence-immobiliere-{c["slug"]}.html">Notre agence immobilière à {e(nom)}</a></li>')
    if os.path.exists(f"{ROOT}/nos-annonces/vente-{c['slug']}/index.html"): liens.append(f'<li><a class="text-link" href="{prefix}nos-annonces/vente-{c["slug"]}/">Les maisons et appartements à vendre à {e(nom)}</a></li>')
    if c["slug"] in PRO_VILLES: liens.append(f'<li><a class="text-link" href="{prefix}estimation-immobiliere/{c["slug"]}/">Faire estimer mon bien à {e(nom)} : méthode et demande d\'estimation</a></li>')
    if c["slug"] in PRO_VILLES: liens.append(f'<li><a class="text-link" href="{prefix}gestion-locative/{c["slug"]}/">Gestion locative à {e(nom)} : tarifs et formules</a></li>')
    liens.append(f'<li><a class="text-link" href="{prefix}simulateur-pret-immobilier/">Simuler les frais de notaire et ma mensualité</a></li>')
    liens.append(f'<li><a class="text-link" href="{prefix}guides/fixer-le-prix-de-vente-de-sa-maison/">Guide : fixer le prix de vente de sa maison</a></li>')
    faq = [(f"Quel est le prix d'une maison à {nom} ?",
            f"D'après la base DVF de la DGFiP, le prix médian des maisons vendues à {nom} entre {PER} est d'environ {n(m['m2'])} € le m², sur {n(m['ventes'])} ventes enregistrées. Le prix réel d'un bien dépend de son état, de son quartier et de son terrain."),
           (f"Quel est le prix du m² des appartements à {nom} ?" if a else f"Ces prix incluent-ils les appartements à {nom} ?",
            (f"Le prix médian des appartements vendus à {nom} est d'environ {n(a['m2'])} € le m², sur {n(a['ventes'])} ventes enregistrées entre {PER}." if a else f"Cette page ne présente que les maisons : le nombre d'appartements vendus à {nom} est trop faible pour donner un prix médian fiable.")),
           ("D'où viennent ces chiffres ?",
            f"De la base publique des demandes de valeurs foncières (DVF), publiée par la DGFiP. Elle recense les ventes enregistrées chez les notaires. Elle est mise à jour deux fois par an : les chiffres s'arrêtent ici au {DER}. Une vente de plusieurs lots peut y figurer plusieurs fois."),
           (f"Comment faire estimer mon bien à {nom} ?",
            "Les prix médians donnent un ordre de grandeur, pas la valeur d'un bien précis. Un conseiller LOTIER Immobilier compare votre bien aux ventes récentes de son quartier et vous remet une estimation après visite.")]
    faq_h = '<div class="faq faq-simple">' + "".join(f'<details><summary><h3>{e(q)}</h3></summary><div class="answer"><p>{e(r)}</p></div></details>' for q, r in faq) + "</div>"
    titre = f"Prix de l'immobilier à {nom} : ce que disent les ventes réelles"
    seo = f"Prix de l'immobilier à {nom} : prix au m²"
    desc = f"Prix au m² à {nom} : {n(a['m2'])} € en médiane pour un appartement, {n(m['m2'])} € pour une maison, d'après les ventes enregistrées par la DGFiP de fin 2023 à fin 2025." if a else f"Prix médian au m² des maisons{' et des appartements' if a else ''} à {nom} d'après les ventes réelles enregistrées par la DGFiP, de décembre 2023 à décembre 2025."
    body = f'''    <section class="page-hero guide-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a><span aria-hidden="true">/</span><a href="{prefix}prix-immobilier/">Prix de l'immobilier</a><span aria-hidden="true">/</span><span aria-current="page">{e(nom)}</span></nav>
        <h1 class="display page-title">{e(titre)}</h1>
        <p class="lead">Les prix affichés dans les annonces sont des prix demandés. Voici les prix réellement signés à {e(nom)} ({c["cp"]}), d'après les ventes enregistrées par l'administration fiscale entre {e(PER)}.</p>
      </div>
    </section>

    <article class="container article">
      <div class="prose">
        <h2>Les prix à {e(nom)} en chiffres</h2>
        {ch}
        <p>Le prix médian partage les ventes en deux moitiés égales : la moitié s'est faite en dessous, l'autre au-dessus. Il est moins sensible aux ventes exceptionnelles que la moyenne.</p>
        <h2>Quelle surface pour quel budget à {e(nom)} ?</h2>
        <p>En divisant un budget par le prix médian au m², on obtient un ordre de grandeur de la surface accessible. C'est un calcul d'illustration : il ne tient compte ni des frais de notaire, ni des travaux, ni de l'état réel du bien.</p>
        {tab}
        <h2>Comment lire ces prix</h2>
        <ul>
          <li>Ce sont des prix de vente enregistrés chez les notaires, hors frais de notaire.</li>
          <li>Ils couvrent toute la commune, tous quartiers et tous états confondus : un bien rénové et bien placé se vend plus cher, un bien à rénover moins cher.</li>
          <li>La base est publiée deux fois par an : les ventes les plus récentes n'y figurent pas encore.</li>
          <li>Une vente de plusieurs lots peut apparaître sur plusieurs lignes et être comptée plusieurs fois.</li>
        </ul>
        <p>Vous souhaitez connaître la valeur de votre bien ou vous préparez un achat ? {f'<a class="text-link" href="{prefix}estimation-immobiliere/{c["slug"]}/">Demandez une estimation gratuite à {e(nom)}</a>' if c["slug"] in PRO_VILLES else f'<a class="text-link" href="{prefix}contact/">Parlez-en à un conseiller LOTIER Immobilier</a>'}.</p>
        <h2>Questions fréquentes</h2>
        {faq_h}
        <section class="guide-suite"><h2>Pour aller plus loin</h2><ul>{"".join(liens)}{liens_v}</ul>
          <h3>Source</h3><ul><li><a class="text-link" href="{SRC_DVF[1]}" rel="noopener" target="_blank">{e(SRC_DVF[0])}</a>, ventes de maisons{" et d'appartements" if a else ""} à {e(nom)}, {e(PER)}.</li></ul></section>
      </div>
    </article>'''
    url = f"{SITE}/prix-immobilier/{c['slug']}/"
    ld = [breadcrumb_ld([("Accueil", SITE + "/"), ("Prix de l'immobilier", SITE + "/prix-immobilier/"), (nom, url)]),
          {"@context": "https://schema.org", "@type": "Article", "@id": url + "#prix", "headline": titre, "description": desc, "inLanguage": "fr-FR",
           "dateModified": "2026-12-05", "datePublished": "2026-12-05", "mainEntityOfPage": url, "image": f"{SITE}/assets/og-lotier.jpg",
           "author": {"@id": SITE + "/#agence"}, "publisher": {"@id": SITE + "/#agence"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "inLanguage": "fr-FR",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]}]
    os.makedirs(f"{ROOT}/prix-immobilier/{c['slug']}", exist_ok=True)
    open(f"{ROOT}/prix-immobilier/{c['slug']}/index.html", "w", encoding="utf-8").write(shell(prefix, seo + " | LOTIER", desc, f"prix-immobilier/{c['slug']}/", body, ld, "assets/og-lotier.jpg", og_type="article"))

def page_index():
    prefix = "../"
    rows = ""
    for c in sorted(COMS, key=lambda x: x["maison"]["m2"], reverse=True):
        a = c.get("appartement")
        rows += f'<tr><td><a class="text-link" href="{c["slug"]}/">{e(c["nom"])}</a></td><td>{eur(c["maison"]["m2"])}</td><td>{eur(a["m2"]) if a else "—"}</td></tr>'
    tab = f'<div class="art-table" tabindex="0" role="region" aria-label="Prix médians au m² par commune"><table><thead><tr><th>Commune</th><th>Maisons (€/m²)</th><th>Appartements (€/m²)</th></tr></thead><tbody>{rows}</tbody></table></div>'
    cards = "".join(f'<li><a class="text-link" href="{c["slug"]}/">Prix de l\'immobilier à {e(c["nom"])}</a></li>' for c in COMS)
    title, desc = "Prix de l'immobilier : les prix réels par commune", f"Prix médians au m² des maisons et des appartements dans huit communes du Languedoc, d'après les ventes réelles ({PER})."
    body = f'''    <section class="page-hero guide-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">Prix de l'immobilier</span></nav>
        <h1 class="display page-title">{e(title)}</h1>
        <p class="lead">Les prix médians au mètre carré des ventes enregistrées par l'administration fiscale, commune par commune, de {e(PER)}.</p>
      </div>
    </section>
    <article class="container article"><div class="prose">
      <h2>Comparatif des communes</h2>
      {tab}
      <p class="muted small">Prix médians au m² des ventes de {e(PER)}, d'après la base DVF de la DGFiP (dernière vente : {e(DER)}). Une vente de plusieurs lots peut y figurer plusieurs fois ; les prix couvrent toute la commune, tous états confondus.</p>
      <h2>Le détail par commune</h2>
      <ul>{cards}</ul>
      <p>Pour estimer votre bien ou préparer un achat, <a class="text-link" href="{prefix}contact/">parlez-en à un conseiller LOTIER Immobilier</a> ou utilisez le <a class="text-link" href="{prefix}simulateur-pret-immobilier/">simulateur de prêt et de frais de notaire</a>.</p>
    </div></article>'''
    ld = [breadcrumb_ld([("Accueil", SITE + "/"), ("Prix de l'immobilier", SITE + "/prix-immobilier/")]),
          {"@context": "https://schema.org", "@type": "CollectionPage", "@id": SITE + "/prix-immobilier/#liste", "name": title, "url": SITE + "/prix-immobilier/", "inLanguage": "fr-FR",
           "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/prix-immobilier/{c['slug']}/", "name": f"Prix de l'immobilier à {c['nom']}"} for i, c in enumerate(COMS)]}}]
    os.makedirs(f"{ROOT}/prix-immobilier", exist_ok=True)
    open(f"{ROOT}/prix-immobilier/index.html", "w", encoding="utf-8").write(shell(prefix, "Prix de l'immobilier par commune | LOTIER", desc, "prix-immobilier/", body, ld, "assets/og-lotier.jpg"))

for c in COMS: page_commune(c)
page_index()
print(f"prix OK : {len(COMS)} communes")
