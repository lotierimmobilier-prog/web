# -*- coding: utf-8 -*-
"""Pages locales pour propriétaires : gestion locative, estimation et syndic, par ville.
Les chiffres viennent des fichiers du dépôt : barème (nos-honoraires), data/prix-communes.json (DVF), data/loyers-communes.json (ANIL).
Rien n'est inventé : sans donnée pour une ville, la page n'est pas créée."""
import os, json
from common import *
from common import _nice_title, _price

PRIX = json.load(open(f"{ROOT}/data/prix-communes.json", encoding="utf-8"))
LOY = {c["insee"]: c for c in json.load(open(f"{ROOT}/data/loyers-communes.json", encoding="utf-8"))["communes"]}
PER, DER = PRIX["periode"], PRIX["derniere_vente"]
PX = {c["slug"]: c for c in PRIX["communes"]}
MAJ = "2026-12-25"          # date de rédaction de ces pages ; les chiffres DVF et ANIL ont leur propre date, indiquée sur la page
DATE_CHIFFRES = "5 décembre 2026"

# Villes concernées. « syndic » : là où LOTIER est syndic (Béziers, Montpellier, Nîmes, Carcassonne) ; pas de page syndic pour Narbonne, Agde, Avignon (service non confirmé).
VILLES = [
    dict(slug="beziers", syndic=True, lieu="Le siège de l'agence est au 40 rue Française, 1er étage, 34500 Béziers."),
    dict(slug="montpellier", syndic=True, lieu="Les bureaux de Montpellier, sur rendez-vous : 469 rue Favre de Saint-Castor, 34080 Montpellier."),
    dict(slug="nimes", syndic=True, lieu="Le bureau de Nîmes, sur rendez-vous : 3 rue Bosquet, 30230 Rodilhan."),
    dict(slug="carcassonne", syndic=True, lieu="Nos conseillers interviennent à Carcassonne et dans l'Aude. Les bureaux de l'agence sont à Béziers (siège), à Montpellier et à Nîmes (sur rendez-vous), voir la page Contact."),
    dict(slug="narbonne", syndic=False, lieu="Nos conseillers interviennent à Narbonne et dans l'Aude. Les bureaux de l'agence sont à Béziers (siège), à Montpellier et à Nîmes (sur rendez-vous), voir la page Contact."),
    dict(slug="agde", syndic=False, lieu="Nos conseillers interviennent à Agde et dans l'Hérault. Le siège de l'agence est au 40 rue Française, 1er étage, 34500 Béziers."),
    dict(slug="avignon", syndic=False, lieu="Nos conseillers interviennent à Avignon et dans le Vaucluse. Les bureaux de l'agence sont à Béziers (siège), à Montpellier et à Nîmes (sur rendez-vous), voir la page Contact."),
]
CITY = {c["key"]: c for c in CITIES}
POUR = ("de ", "d'")

def n(x): return f"{x:,}".replace(",", " ")
def virg(x): return f"{x:.1f}".replace(".", ",")
def de(nom): return ("d'" if nom[:1] in "AEIOUYH" else "de ") + nom
def a_(nom): return "à " + nom
def hero(prefix, crumbs, h1, lead):
    cr = "".join(f'<span aria-hidden="true">/</span>' + (f'<a href="{h}">{e(t)}</a>' if h else f'<span aria-current="page">{e(t)}</span>') for t, h in crumbs)
    return f'''    <section class="page-hero guide-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a>{cr}</nav>
        <h1 class="display page-title">{e(h1)}</h1>
        <p class="lead">{e(lead)}</p>
      </div>
    </section>'''
def table(label, head, rows):
    th = "".join(f'<th scope="col">{e(h)}</th>' for h in head)
    tr = "".join("<tr>" + "".join((f'<th scope="row">{e(c)}</th>' if i == 0 else f"<td>{e(c)}</td>") for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="art-table" tabindex="0" role="region" aria-label="{e(label)}"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'
def cta(prefix, libelle, titre, intro, placeholder):
    """Vrai lien vers la page Contact ; avec JavaScript, ouvre la fenêtre de contact avec le service et la ville déjà indiqués (aucune donnée personnelle dans l'adresse)."""
    # Suivi de la mesure d'audience (Umami) : service et ville seulement, jamais de donnée personnelle.
    service = "gestion" if titre.startswith("Gestion") else ("estimation" if titre.startswith("Estimation") else "syndic")
    ville = titre.split(" à ", 1)[1] if " à " in titre else ""
    suivi = f'data-suivi-service="{service}" data-suivi-ville="{e(ville)}"'
    return (f'<a class="btn btn-gold btn-lg mag" href="{prefix}contact/" data-contact-open="contact" data-titre="{e(titre)}" data-intro="{e(intro)}" data-placeholder="{e(placeholder)}" {suivi}>{e(libelle)} {ARROW}</a>'
            f'<a class="btn btn-ghost btn-lg mag" href="tel:{PHONE_TEL}" {suivi}>{PH}{PHONE_DISPLAY}</a>')
def faq_html(items):
    return '<div class="faq faq-simple">' + "".join(f'<details><summary><h3>{e(q)}</h3></summary><div class="answer"><p>{e(r)}</p></div></details>' for q, r in items) + "</div>"
def ld_page(url, titre, desc, service, nom, crumbs, faq, parent):
    ld = [breadcrumb_ld([("Accueil", SITE + "/")] + crumbs),
          {"@context": "https://schema.org", "@type": "WebPage", "@id": url, "url": url, "name": titre, "description": desc, "inLanguage": "fr-FR",
           "dateModified": MAJ, "isPartOf": {"@id": SITE + "/#website"}, "publisher": {"@id": SITE + "/#agence"}},
          {"@context": "https://schema.org", "@type": "Service", "@id": url + "#service", "name": service, "serviceType": service, "url": url, "inLanguage": "fr-FR",
           "provider": {"@id": SITE + "/#agence"}, "areaServed": {"@type": "City", "name": nom}},
          {"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "inLanguage": "fr-FR",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]}]
    return ld
def ecrire(folder, titre_seo, desc, body, ld):
    os.makedirs(f"{ROOT}/{folder}", exist_ok=True)
    open(f"{ROOT}/{folder}/index.html", "w", encoding="utf-8").write(shell("../../", titre_seo, desc, f"{folder}/", body, ld, "assets/og-lotier.jpg", kind="agence"))

def existe(p): return os.path.exists(f"{ROOT}/{p}")

# ---------------------------------------------------------------- Gestion locative
def page_gestion(v):
    c, nom, s = CITY[v["slug"]], CITY[v["slug"]]["name"], v["slug"]
    pre = "../../"
    loy = next((x for x in LOY.values() if x["nom"] == nom), None)
    px = PX.get(s)
    titre_seo = f"Gestion locative à {nom} : 39,99 € TTC/mois | LOTIER"
    h1 = f"Gestion locative à {nom} : tarifs et services"
    rep = (f"À {nom}, LOTIER Immobilier propose deux formules de gestion locative : la gestion locative à 39,99 € TTC par mois (soit 479,88 € TTC par an), "
           f"ou la gestion complète à 7 % HT par mois (8,40 % TTC), qui ajoute le contentieux, le suivi des travaux et le règlement des appels de fonds du syndic. Mise en location, état des lieux et assurance facultative sont facturés à part.")
    desc = f"Gestion locative à {nom} : 39,99 € TTC par mois ou 7 % HT par mois (gestion complète). Ce qui est inclus, ce qui est facturé à part, tarifs publiés."
    rows = [
        ["Gestion administrative, quotidienne et financière", "Incluse", "Incluse"],
        ["Encaissement des loyers et quittances", "Inclus", "Inclus"],
        ["Révision du loyer", "Incluse", "Incluse"],
        ["Suivi des règlements, relances et mise en demeure de payer", "Inclus", "Inclus"],
        ["Dossier contentieux (mise en demeure, commissaire de justice)", "Non inclus", "Inclus"],
        ["Règlement des appels de fonds du syndic", "Non inclus", "Inclus"],
        ["Éléments pour la déclaration des revenus fonciers", "Non inclus", "Inclus"],
        ["Demandes d'intervention et suivi des travaux", "Non inclus", "Inclus"],
        ["Gestion d'un sinistre", "180 € (facturé à part)", "80 € (facturé à part)"],
        ["Mise en location (visite, dossier, bail)", "Facturée à part, par m²", "Facturée à part, par m²"],
        ["État des lieux d'entrée et de sortie", "Facturé à part, par m²", "Facturé à part, par m²"],
        ["Assurance loyers impayés", "Facultative", "Facultative"],
    ]
    tab = table(f"Comparaison des formules de gestion locative à {nom}", ["Prestation", "Gestion locative (39,99 € TTC/mois)", "Gestion complète (7 % HT/mois)"], rows)
    honor = table("Honoraires facturés à part", ["Prestation", "Tarif publié"], [
        ["Mise en location, par m² de surface habitable", "8,07 € TTC (autre zone), 10,09 € TTC (zone tendue) ou 12,10 € TTC (zone très tendue)"],
        ["État des lieux d'entrée, par m²", "3,03 € TTC, quelle que soit la zone (état des lieux de sortie en gestion : 3 € par m²)"],
        ["Assurance loyers impayés, facultative", "4 % du loyer charges comprises (Assurances Chevalier) ou 3,5 % TTC du loyer charges comprises (Mila / Zelok, avec la gestion complète)"]])
    comparateur = """<div class="art-table" id="comparateur" hidden style="padding:18px 20px;margin:18px 0;border:1px solid #d9d2c3;border-radius:14px;background:#f4efe4">
          <h3 style="margin:0 0 10px;color:#0f2744">Calculez le coût selon votre loyer</h3>
          <p style="margin:0 0 12px"><label for="cmp-loyer"><strong>Loyer mensuel charges comprises (en euros)</strong></label><br>
          <input id="cmp-loyer" type="number" inputmode="decimal" min="0" step="10" value="700" style="margin-top:6px;min-height:46px;width:min(100%,240px);padding:8px 12px;font:inherit;border:1px solid #52647c;border-radius:10px"></p>
          <div id="cmp-res" role="status" aria-live="polite"></div>
          <p class="muted small" style="margin:10px 0 0">Calcul indicatif d'après le barème : 39,99 € TTC par mois, ou 7 % HT du loyer charges comprises (8,40 % TTC). Les formules ne comprennent pas les mêmes prestations (voir le tableau). Mise en location, état des lieux et assurance facultative sont facturés à part.</p>
          <script>(function(){var d=document,i=d.getElementById('cmp-loyer'),r=d.getElementById('cmp-res'),b=d.getElementById('comparateur');if(!i||!r||!b)return;
          function f(x){return x.toLocaleString('fr-FR',{minimumFractionDigits:2,maximumFractionDigits:2})+'\u00a0\u20ac';}
          function c(){var l=parseFloat(String(i.value).replace(',','.'));if(!(l>0)){r.textContent='Indiquez un loyer pour voir le calcul.';return;}
          var m=Math.round(l*0.084*100)/100,h=Math.round(l*0.07*100)/100,fo=39.99;
          var t='<div class="art-table" tabindex="0" role="region" aria-label="Coût des deux formules pour un loyer de '+f(l)+'"><table><thead><tr><th scope="col">Formule</th><th scope="col">Mois TTC</th><th scope="col">An TTC</th></tr></thead><tbody>'
          +'<tr><th scope="row">Gestion locative</th><td>'+f(fo)+'</td><td>'+f(fo*12)+'</td></tr>'
          +'<tr><th scope="row">Gestion complète (7\u00a0% HT\u00a0: '+f(h)+')</th><td>'+f(m)+'</td><td>'+f(m*12)+'</td></tr></tbody></table></div>';
          var e=Math.round((m-fo)*100)/100;
          t+='<p style="margin:10px 0 0">'+(e>0?'À ce loyer, la gestion complète coûte '+f(e)+' de plus par mois que la gestion locative, soit '+f(e*12)+' par an.':(e<0?'À ce loyer, la gestion complète coûte '+f(-e)+' de moins par mois que la gestion locative, soit '+f(-e*12)+' par an.':'À ce loyer, les deux formules coûtent le même prix.'))+'</p>';
          r.innerHTML=t;}
          var u=false;i.addEventListener('input',function(){c();if(!u){u=true;try{if(window.umami&&umami.track)umami.track('comparateur_utilise',{service:'gestion',ville:__VILLE__});}catch(x){}}});c();b.hidden=false;})();</script>
        </div>""".replace("__VILLE__", "'" + nom.replace("'", "") + "'")
    exemples = table("Gestion complète : exemples de calcul sur le loyer charges comprises", ["Loyer mensuel charges comprises", "7 % HT par mois", "8,40 % TTC par mois", "Gestion locative à 39,99 € TTC"],
        [[f"{l} €", f"{l*0.07:.2f}".replace(".", ",") + " €", f"{l*0.084:.2f}".replace(".", ",") + " €", "39,99 €"] for l in (500, 700, 900)])
    local = ""
    if loy:
        t12, t3 = loy["t12"], loy["t3"]
        local = (f"<p>Pour situer le loyer, la carte des loyers de l'ANIL et du ministère du Logement (millésime 2025, consultée le {DATE_CHIFFRES}) classe {e(nom)} en zone {e(loy['zone'])}. "
                 f"Elle estime à {virg(t12['m2'])} € par m² et par mois, hors charges, le loyer d'un appartement T1 ou T2 (intervalle de {virg(t12['bas'])} à {virg(t12['haut'])} €) "
                 f"et à {virg(t3['m2'])} € celui d'un T3 ou plus (intervalle de {virg(t3['bas'])} à {virg(t3['haut'])} €). Ce sont des loyers d'annonce modélisés, pas le loyer de votre logement : seul un conseiller peut le fixer après avoir vu le bien.</p>")
    cas = biens_loc = ""
    if loy:
        l40 = round(40 * loy["t12"]["m2"]); mai = loy["maison"]
        cas = (f"<p><strong>Exemple à {e(nom)} :</strong> à ce niveau, un T1 ou T2 de 40 m² se louerait environ {l40} € par mois hors charges. Sur cette seule base, la gestion complète coûterait "
               + f"{l40 * 0.084:.2f}".replace(".", ",") + f" € TTC par mois, contre 39,99 € pour la gestion locative. C'est un calcul indicatif : les honoraires portent sur le loyer charges comprises.</p>"
               + f"<p>Pour une maison, la même carte estime le loyer à {virg(mai['m2'])} € par m² et par mois hors charges (intervalle de {virg(mai['bas'])} à {virg(mai['haut'])} €).</p>")
    _loc = [x for x in load_annonces() if x["type"] == "location" and x["ville"] == nom and x.get("description_html") is not None and x.get("prix") and categorie_bien(x) in ("appartement", "maison")][:4]
    if _loc:
        biens_loc = f"<h3>Logements que nous proposons à la location à {e(nom)}</h3><ul>" + "".join(f'<li><a class="text-link" href="{pre}annonces/{x["id"]}/">{e(_nice_title(x))}</a> : {e(_price(x))}</li>' for x in _loc) + "</ul>"
    prix = ""
    if px:
        a = px.get("appartement"); m = px["maison"]
        prix = (f"<p>Côté prix, la base DVF de la DGFiP donne, pour les ventes de {e(PER)}, un prix médian de {n(m['m2'])} € le m² pour une maison"
                + (f" et de {n(a['m2'])} € pour un appartement" if a else "") + f" à {e(nom)} : voir <a class=\"text-link\" href=\"{pre}prix-immobilier/{s}/\">les prix de l'immobilier à {e(nom)}</a>.</p>")
    liens = [f'<li><a class="text-link" href="{pre}nos-honoraires/#gestion">Barème complet des honoraires de gestion</a></li>',
             f'<li><a class="text-link" href="{pre}location/">Location et gestion locative : toutes nos formules</a></li>',
             f'<li><a class="text-link" href="{pre}guides/gerer-son-bien-en-location/">Guide : gérer son bien en location</a></li>',
             f'<li><a class="text-link" href="{pre}guides/les-loyers-impayes-prevenir-et-reagir/">Guide : les loyers impayés, prévenir et réagir</a></li>',
             f'<li><a class="text-link" href="{pre}agence-immobiliere-{s}.html">Notre agence immobilière à {e(nom)}</a></li>']
    if existe(f"blog/louer-ou-acheter-a-{s}-appartement-50-m2.html"):
        liens.append(f'<li><a class="text-link" href="{pre}blog/louer-ou-acheter-a-{s}-appartement-50-m2.html">Louer ou acheter à {e(nom)} : le calcul pour un 50 m²</a></li>')
    if existe(f"nos-annonces/location-{s}/index.html"):
        cherche = f'<p><strong>Vous cherchez un logement à louer ?</strong> Ce n\'est pas cette page : <a class="text-link" href="{pre}nos-annonces/location-{s}/">voir les logements à louer à {e(nom)}</a>.</p>'
    else:
        cherche = f'<p><strong>Vous cherchez un logement à louer ?</strong> Ce n\'est pas cette page : <a class="text-link" href="{pre}nos-annonces/">consultez nos annonces de location</a>.</p>'
    faq = [(f"Combien coûte la gestion locative d'un appartement à {nom} ?", f"Deux formules sont publiées : 39,99 € TTC par mois (479,88 € TTC par an) pour la gestion locative, ou 7 % HT par mois (8,40 % TTC) pour la gestion complète. La mise en location, l'état des lieux et l'assurance loyers impayés facultative sont facturés à part. Pour un chiffrage sur votre logement, demandez une proposition de gestion."),
           ("Que comprend la gestion locative ?", "La gestion administrative, quotidienne et financière : encaissement des loyers, quittances, révision du loyer et suivi du dossier. Les relances et la mise en demeure de payer sont incluses. La gestion complète y ajoute le dossier contentieux, le règlement des appels de fonds du syndic, les éléments pour la déclaration des revenus fonciers et le suivi des travaux ; la gestion d'un sinistre est facturée à part (180 € ou 80 € selon la formule)."),
           ("L'assurance loyers impayés est-elle obligatoire ?", "Non, elle est facultative : 4 % du loyer charges comprises avec les Assurances Chevalier, ou 3,5 % TTC du loyer charges comprises avec Mila / Zelok (Zelok : avec la gestion complète)."),
           ("Mon logement est déjà loué : puis-je vous le confier ?", "Dites-nous, dès le premier échange, si le logement est vacant ou déjà loué : la démarche n'est pas la même et un conseiller vous l'explique."),
           ]
    body = hero(pre, [("Gestion locative", pre + "location/"), (nom, None)], h1, rep) + f'''
    <article class="container article">
      <div class="prose">
        <div class="acts" style="margin:6px 0 26px">{cta(pre, "Demander une proposition de gestion", f"Gestion locative à {nom}", f"Un conseiller vous répond au sujet de la gestion de votre bien à {nom}.", "Votre logement : type de bien, adresse approximative, vacant ou déjà loué…")}</div>
        <p class="muted small">Tarifs publiés dans le barème de l'agence, applicables aux baux signés à partir du 1er janvier 2026 pour les honoraires de mise en location. {e(v['lieu'])}</p>
        <h2 id="formules">Comparer les formules de gestion à {e(nom)}</h2>
        {tab}
        {comparateur}
        <p class="muted small">Source : barème des honoraires de LOTIER Immobilier et page Location. Le contrat de gestion précise le détail des prestations.</p>
        <h2>Ce qui est facturé à part</h2>
        {honor}
        <p>Les honoraires de mise en location et d'état des lieux d'entrée sont partagés entre le locataire et le propriétaire, au même montant pour chacun : pour un appartement de 42 m² hors zone tendue, chacun paie 338,94 € de mise en location et 127,26 € d'état des lieux, soit 466,20 € TTC. Ces montants s'appliquent aux baux signés à partir du 1er janvier 2026 ; l'entremise et la négociation sont offertes. La zone du logement se vérifie avec le <a class="text-link" href="https://www.service-public.fr/simulateur/calcul/zones-tendues" rel="noopener">simulateur officiel de Service-Public.fr</a>. Le mandat de gestion fait foi.</p>
        <p>Pour la gestion locative à 39,99 € TTC par mois, le coût est de 479,88 € TTC par an, hors honoraires de mise en location, état des lieux et assurance facultative. Pour la gestion complète, le barème indique 7 % HT par mois du loyer charges comprises, soit 8,40 % TTC. Exemples de calcul, à titre indicatif :</p>
        {exemples}
        <p>Le montant de la gestion complète dépend donc du loyer. Les deux formules reviennent au même prix pour un loyer d'environ 476 € charges comprises : au-delà, le forfait coûte moins cher, mais il comprend moins de prestations.</p>
        <h2>Quelle formule pour quel propriétaire ?</h2>
        <ul>
          <li><strong>La gestion locative à 39,99 € TTC par mois</strong> convient si vous voulez déléguer les loyers, les quittances, la révision et les relances, et suivre vous-même les travaux et les appels de fonds du syndic.</li>
          <li><strong>La gestion complète à 7 % HT</strong> convient si vous habitez loin ou souhaitez aussi déléguer les travaux, le dossier contentieux, le règlement du syndic et la préparation des revenus fonciers.</li>
        </ul>
        <h2>Quelques repères sur {e(nom)}</h2>
        {local}{cas}{prix}
        {biens_loc}
        <h2>Confier un logement à LOTIER</h2>
        <ol>
          <li><strong>Premier échange.</strong> Vous nous décrivez le logement et indiquez s'il est vacant ou déjà loué.</li>
          <li><strong>Proposition de gestion.</strong> Un conseiller vous présente la formule adaptée et les tarifs.</li>
          <li><strong>Mise en location ou reprise du bail.</strong> Visites, dossier du locataire et bail pour un logement vacant ; pour un logement déjà loué, nous reprenons le suivi.</li>
          <li><strong>Suivi dans MyLotier.</strong> Vous retrouvez vos documents dans <a class="text-link" href="{pre}mylotier/">l'espace client MyLotier</a>.</li>
        </ol>
        {cherche}
        <div class="acts" style="margin:18px 0">{cta(pre, "Demander une proposition de gestion", f"Gestion locative à {nom}", f"Un conseiller vous répond au sujet de la gestion de votre bien à {nom}.", "Votre logement : type de bien, adresse approximative, vacant ou déjà loué…")}</div>
        <h2>Questions fréquentes</h2>
        {faq_html(faq)}
        <section class="guide-suite"><h2>Pour aller plus loin</h2><ul>{"".join(liens)}</ul>
          <h3>Sources</h3><ul><li>Barème des honoraires de LOTIER Immobilier : <a class="text-link" href="{pre}nos-honoraires/">nos-honoraires</a>.</li>
          <li>ANIL et ministère du Logement, carte des loyers, millésime 2025 (consultée le {e(DATE_CHIFFRES)}) ; DGFiP, base DVF ({e(PER)}).</li></ul></section>
      </div>
    </article>'''
    url = f"{SITE}/gestion-locative/{s}/"
    ld = ld_page(url, titre_seo, desc, "Gestion locative", nom, [("Gestion locative", SITE + "/location/"), (nom, url)], faq, "location")
    ecrire(f"gestion-locative/{s}", titre_seo, desc, body, ld)

# ---------------------------------------------------------------- Estimation
def page_estimation(v):
    c, nom, s = CITY[v["slug"]], CITY[v["slug"]]["name"], v["slug"]
    pre = "../../"
    px = PX[s]; a = px.get("appartement"); m = px["maison"]
    titre_seo = f"Estimation immobilière gratuite à {nom} | LOTIER"
    h1 = f"Estimation immobilière à {nom} : combien vaut votre bien ?"
    if a:
        rep = (f"À {nom}, les ventes enregistrées de {PER} donnent un prix médian de {n(a['m2'])} € le m² pour un appartement ({n(a['ventes'])} lignes de vente) "
               f"et de {n(m['m2'])} € pour une maison ({n(m['ventes'])}). C'est un repère, pas la valeur de votre bien : seul un conseiller peut l'estimer après visite.")
    else:
        rep = f"À {nom}, le prix médian d'une maison est de {n(m['m2'])} € le m² d'après les ventes de {PER} ({n(m['ventes'])} lignes de vente). C'est un repère, pas la valeur de votre bien."
    desc = (f"Estimation gratuite à {nom} : prix médians de {n(a['m2'])} € le m² en appartement, {n(m['m2'])} € en maison (ventes 2023-2025) et avis d'un conseiller après visite." if a
            else f"Estimation gratuite à {nom} : prix médian de {n(m['m2'])} € le m² en maison (ventes 2023-2025) et avis d'un conseiller après visite.")
    if a:
        ex = (f"À titre d'exemple de calcul, un appartement de 60 m² au prix médian ({n(a['m2'])} € le m²) ferait environ {n(round(60 * a['m2']))} € : "
              "c'est un ordre de grandeur qui ignore l'étage, l'état, l'extérieur ou la copropriété, donc pas une estimation.")
    else:
        ex = ""
    comp = ""
    if a:
        part = round(100 * a["ventes"] / (a["ventes"] + m["ventes"]))
        autres = sorted((x for k, x in PX.items() if k != s and k in CITY and x.get("appartement")), key=lambda x: abs(x["appartement"]["m2"] - a["m2"]))[:2]
        comp = (f"À {nom}, les appartements représentent {part} % des lignes de vente de la période, les maisons {100 - part} %. À titre de comparaison, le prix médian d'un appartement est de "
                + " et de ".join(f"{n(x['appartement']['m2'])} € le m² à {x['nom']}" for x in autres) + ", sur la même période.")
    facteurs = table("Ce qui fait varier un prix", ["Critère", "Pourquoi il compte"], [
        ["Étage et ascenseur", "Un étage élevé sans ascenseur ne se vend pas comme un étage élevé avec ascenseur."],
        ["Extérieur", "Balcon, terrasse, jardin ou cour changent l'usage du bien et donc sa comparaison."],
        ["État et travaux", "Un bien rénové et un bien à rafraîchir ne se comparent pas au m²."],
        ["Occupation", "Un bien vendu libre ou loué n'intéresse pas les mêmes acquéreurs."],
        ["Copropriété", "Charges, travaux votés ou à venir et état de l'immeuble pèsent sur le prix."],
        ["Quartier", f"Une médiane couvre toute la commune de {nom} : le quartier et la rue comptent."]])
    liens = [f'<li><a class="text-link" href="{pre}prix-immobilier/{s}/">Prix de l\'immobilier à {e(nom)} : le détail des ventes</a></li>',
             f'<li><a class="text-link" href="{pre}vente/">Vendre avec LOTIER : étapes et honoraires</a></li>',
             f'<li><a class="text-link" href="{pre}nos-honoraires/#vente">Barème des honoraires de vente</a></li>',
             f'<li><a class="text-link" href="{pre}guides/fixer-le-prix-de-vente-de-sa-maison/">Guide : fixer le prix de vente de sa maison</a></li>',
             f'<li><a class="text-link" href="{pre}agence-immobiliere-{s}.html">Notre agence immobilière à {e(nom)}</a></li>']
    if existe(f"nos-annonces/vente-{s}/index.html"):
        liens.append(f'<li><a class="text-link" href="{pre}nos-annonces/vente-{s}/">Les biens à vendre à {e(nom)} (prix affichés)</a></li>')
    if existe(f"blog/acheter-a-{s}-prix-m2-appartements-maisons.html"):
        liens.append(f'<li><a class="text-link" href="{pre}blog/acheter-a-{s}-prix-m2-appartements-maisons.html">Acheter à {e(nom)} : le prix au m² des appartements et des maisons</a></li>')
    faq = [(f"Comment faire estimer mon bien à {nom} ?", f"Contactez un conseiller LOTIER Immobilier : il compare votre bien aux ventes récentes de son secteur, puis vous remet une estimation après visite. L'estimation est gratuite et sans engagement."),
           ("Quelle différence entre prix constaté, prix affiché et estimation ?", "Le prix constaté est celui d'une vente enregistrée chez le notaire. Le prix affiché est celui que demande un vendeur : il peut être négocié. L'estimation est un avis de valeur sur un bien précis, fondé sur la comparaison avec des ventes proches."),
           ("D'où viennent les prix de cette page ?", f"De la base publique des demandes de valeurs foncières (DVF) de la DGFiP, pour les ventes de {PER} (dernière vente : {DER}). Une vente de plusieurs lots peut y figurer plusieurs fois."),
           ("Qui paie les honoraires de vente ?", "Ils sont à la charge du vendeur, toutes taxes comprises, et inclus dans le prix affiché du bien. Le barème est publié sur la page Honoraires.")]
    body = hero(pre, [("Vente", pre + "vente/"), (f"Estimation à {nom}", None)], h1, rep) + f'''
    <article class="container article">
      <div class="prose">
        <div class="acts" style="margin:6px 0 26px">{cta(pre, f"Faire estimer mon bien à {nom}", f"Estimation d'un bien à {nom}", f"Un conseiller vous recontacte pour estimer votre bien à {nom}.", "Votre bien : type, adresse approximative, surface, étage, état…")}</div>
        <p class="muted small">{e(v['lieu'])}</p>
        <h2>Prix constatés, prix affichés, estimation</h2>
        <ul>
          <li><strong>Prix constatés :</strong> les ventes réellement enregistrées. Elles servent de base de comparaison.</li>
          <li><strong>Prix affichés :</strong> ceux des annonces, avant négociation. Ils ne disent pas à quel prix le bien se vend.</li>
          <li><strong>Estimation :</strong> l'avis de valeur d'un conseiller sur votre bien précis, après visite.</li>
        </ul>
        <h2>Les prix de vente à {e(nom)} en chiffres</h2>
        <p>Prix médians au m² des ventes de {e(PER)}, d'après la base DVF de la DGFiP (dernière vente enregistrée : {e(DER)} ; chiffres relevés le {e(DATE_CHIFFRES)}) :</p>
        <ul class="art-chiffres">{f'<li><strong>{n(a["m2"])} €</strong><span>Prix médian au m² d\'un appartement à {e(nom)} ({n(a["ventes"])} lignes de vente)</span></li>' if a else ''}<li><strong>{n(m['m2'])} €</strong><span>Prix médian au m² d'une maison à {e(nom)} ({n(m['ventes'])} lignes de vente)</span></li></ul>
        <p>{e(comp)}</p>
        <p>{e(ex)} Les « ventes » sont des lignes de la base : une vente de plusieurs lots peut y figurer plusieurs fois. Ces prix couvrent toute la commune et ne datent pas d'aujourd'hui : le marché a pu bouger depuis la dernière vente enregistrée.</p>
        <h2>Pourquoi deux biens voisins n'ont pas le même prix</h2>
        {facteurs}
        <h2>Comment se passe l'estimation</h2>
        <ol>
          <li><strong>Votre demande.</strong> Vous nous décrivez le bien et vos disponibilités.</li>
          <li><strong>La visite.</strong> Un conseiller de l'agence voit le bien et recueille les informations utiles (surface, état, copropriété).</li>
          <li><strong>La comparaison.</strong> Il rapproche votre bien des ventes récentes de son secteur et vous explique son raisonnement.</li>
          <li><strong>L'avis de valeur.</strong> Vous décidez ensuite de la suite : mandat, prix de départ, calendrier.</li>
        </ol>
        <div class="acts" style="margin:18px 0">{cta(pre, f"Faire estimer mon bien à {nom}", f"Estimation d'un bien à {nom}", f"Un conseiller vous recontacte pour estimer votre bien à {nom}.", "Votre bien : type, adresse approximative, surface, étage, état…")}</div>
        <h2>Questions fréquentes</h2>
        {faq_html(faq)}
        <section class="guide-suite"><h2>Pour aller plus loin</h2><ul>{"".join(liens)}</ul>
          <h3>Source</h3><ul><li><a class="text-link" href="https://app.dvf.etalab.gouv.fr/" rel="noopener" target="_blank">DGFiP, demandes de valeurs foncières (DVF)</a>, ventes à {e(nom)}, {e(PER)}.</li></ul></section>
      </div>
    </article>'''
    url = f"{SITE}/estimation-immobiliere/{s}/"
    ld = ld_page(url, titre_seo, desc, "Estimation immobilière", nom, [("Vente", SITE + "/vente/"), (f"Estimation à {nom}", url)], faq, "vente")
    ecrire(f"estimation-immobiliere/{s}", titre_seo, desc, body, ld)

# ---------------------------------------------------------------- Syndic
def page_syndic(v):
    c, nom, s = CITY[v["slug"]], CITY[v["slug"]]["name"], v["slug"]
    pre = "../../"
    titre_seo = f"Syndic de copropriété à {nom} | Devis LOTIER"
    h1 = f"Syndic de copropriété à {nom} : demander un devis"
    rep = (f"Pour obtenir un devis de syndic à {nom}, indiquez-nous le nombre de lots principaux de votre copropriété et, si vous la connaissez, la date de la prochaine assemblée générale. "
           "Les honoraires de LOTIER Immobilier sont annuels, toutes taxes comprises, et calculés par lot principal selon un barème publié.")
    desc = f"Syndic de copropriété à {nom} : 2 000 € TTC par an jusqu'à 10 lots, puis de 160 à 144 € par lot. Barème publié, documents utiles et demande de devis."
    bar = table("Barème des honoraires annuels de syndic", ["Taille de la copropriété", "Honoraires annuels (TTC)"], [
        ["De 1 à 10 lots", "2 000 €"], ["De 11 à 50 lots", "160 € par lot"], ["De 51 à 100 lots", "150 € par lot"], ["De 101 à 200 lots", "144 € par lot"], ["Plus de 200 lots", "Sur devis"]])
    def _eur(x): return f"{x:,}".replace(",", "\u202f") + " €"
    exs = table("Exemples de calcul selon le nombre de lots principaux", ["Lots principaux", "Calcul", "Honoraires annuels (TTC)"],
        [["8 lots", "forfait", _eur(2000)], ["20 lots", "20 × 160 €", _eur(20*160)], ["50 lots", "50 × 160 €", _eur(50*160)],
         ["60 lots", "60 × 150 €", _eur(60*150)], ["120 lots", "120 × 144 €", _eur(120*144)]])
    docs = ["le nombre de lots principaux (appartements, locaux) et de lots accessoires (caves, parkings) ;",
            "le règlement de copropriété et l'état descriptif de division ;",
            "le procès-verbal de la dernière assemblée générale et le budget voté ;",
            "le contrat du syndic actuel, avec sa date d'échéance ;",
            "la date de la prochaine assemblée générale, si elle est connue ;",
            "les contrats d'entretien en cours (ascenseur, chauffage, nettoyage) et les travaux votés ou prévus."]
    liens = [f'<li><a class="text-link" href="{pre}syndic/">Le syndic LOTIER : missions et honoraires</a></li>',
             f'<li><a class="text-link" href="{pre}nos-honoraires/#syndic">Barème complet des honoraires de syndic</a></li>',
             f'<li><a class="text-link" href="{pre}mylotier/">MyLotier : l\'espace client des copropriétaires</a></li>',
             f'<li><a class="text-link" href="{pre}guides/copropriete-les-regles-essentielles/">Guide : copropriété, les règles essentielles</a></li>',
             f'<li><a class="text-link" href="{pre}guides/assemblee-generale-de-copropriete-mode-d-emploi/">Guide : l\'assemblée générale de copropriété, mode d\'emploi</a></li>',
             f'<li><a class="text-link" href="{pre}agence-immobiliere-{s}.html">Notre agence immobilière à {e(nom)}</a></li>']
    liens += [f'<li><a class="text-link" href="{pre}blog/{x["slug"]}.html">{e(x["title"])}</a></li>' for x in ARTICLES if x["cat"] == "Syndic" and x.get("city") in (s, None)]
    faq = [(f"Combien coûte un syndic à {nom} ?", "Chez LOTIER Immobilier, les honoraires sont annuels, toutes taxes comprises : 2 000 € de 1 à 10 lots, puis 160 € par lot de 11 à 50 lots, 150 € par lot de 51 à 100 lots et 144 € par lot de 101 à 200 lots ; sur devis au-delà. Ils sont répartis selon les millièmes."),
           ("Quels lots comptent pour le devis ?", "Le barème s'applique par lot principal (un appartement, par exemple) et non aux lots accessoires (garage, parking, cave), sauf si ces lots sont indépendants, par exemple lorsque leur propriétaire ne possède pas d'appartement."),
           ("Comment suivre ma copropriété une fois le syndic choisi ?", "Les copropriétaires retrouvent leurs documents dans l'espace client MyLotier, et un gestionnaire identifié répond à leurs questions."),
           ("Comment changer de syndic ?", "Le changement de syndic se décide en assemblée générale : la désignation du nouveau syndic et son projet de contrat sont inscrits à l'ordre du jour, puis votés par les copropriétaires. Contactez-nous pour préparer le dossier.")]
    body = hero(pre, [("Syndic", pre + "syndic/"), (nom, None)], h1, rep) + f'''
    <article class="container article">
      <div class="prose">
        <div class="acts" style="margin:6px 0 26px" id="devis">{cta(pre, "Demander un devis de syndic", f"Devis de syndic à {nom}", f"Un conseiller vous répond au sujet du syndic de votre copropriété à {nom}.", f"Votre copropriété à {nom} : adresse, nombre de lots principaux, date de la prochaine assemblée générale si elle est connue…")}</div>
        <p class="muted small">{e(v['lieu'])} L'agence gère plus de 40 copropriétés et plus de 900 lots, tous lieux confondus.</p>
        <h2>Ce que fait le syndic</h2>
        <ul>
          <li><strong>Assemblées générales :</strong> convocations, ordre du jour, procès-verbal.</li>
          <li><strong>Budget et charges :</strong> budget prévisionnel, appels de fonds, comptes présentés clairement.</li>
          <li><strong>Travaux et sinistres :</strong> mise en concurrence, suivi des chantiers, déclaration et suivi des sinistres.</li>
          <li><strong>Suivi en ligne :</strong> les documents sont consultables dans <a class="text-link" href="{pre}mylotier/">MyLotier</a>.</li>
        </ul>
        <h2>Comment le devis est calculé</h2>
        <p>Les honoraires sont annuels, toutes taxes comprises (TVA à 20 %), et répartis entre les copropriétaires selon leurs millièmes. Le barème s'applique par lot principal : c'est donc le nombre de lots principaux de votre copropriété qui fixe le point de départ du devis.</p>
        {bar}
        <p>Le tarif de la tranche s'applique à tous les lots principaux de la copropriété, pas seulement à ceux qui dépassent le seuil. Exemples, à titre indicatif :</p>
        {exs}
        <p class="muted small">Source : barème des honoraires de LOTIER Immobilier (page Honoraires). Le devis précise ce que couvre le contrat proposé à votre copropriété.</p>
        <h2>Les documents utiles pour établir un devis</h2>
        <ul>{"".join(f"<li>{e(d)}</li>" for d in docs)}</ul>
        <p>Rien n'est obligatoire pour une première demande : le nombre de lots suffit pour commencer.</p>
        <div class="acts" style="margin:18px 0">{cta(pre, "Demander un devis de syndic", f"Devis de syndic à {nom}", f"Un conseiller vous répond au sujet du syndic de votre copropriété à {nom}.", f"Votre copropriété à {nom} : adresse, nombre de lots principaux, date de la prochaine assemblée générale si elle est connue…")}</div>
        <h2>Questions fréquentes</h2>
        {faq_html(faq)}
        <section class="guide-suite"><h2>Pour aller plus loin</h2><ul>{"".join(liens)}</ul></section>
      </div>
    </article>'''
    url = f"{SITE}/syndic/{s}/"
    ld = ld_page(url, titre_seo, desc, "Syndic de copropriété", nom, [("Syndic", SITE + "/syndic/"), (nom, url)], faq, "syndic")
    ecrire(f"syndic/{s}", titre_seo, desc, body, ld)

_n = 0
for v in VILLES:
    s = v["slug"]
    assert PRO_VILLES.get(s) == v["syndic"], f"PRO_VILLES (common.py) et VILLES ne concordent pas pour {s}"
    if s in PX and s in CITY:
        page_gestion(v); page_estimation(v); _n += 2
        if v["syndic"]: page_syndic(v); _n += 1
print("pages locales propriétaires :", _n)
