# -*- coding: utf-8 -*-
"""Page « Simulateur de prêt immobilier et de frais de notaire » (/simulateur-pret-immobilier/).
Mêmes formules et mêmes paramètres par défaut (data/financement.json) que le bloc « Estimer mon financement » des fiches de vente.
Le calcul se fait dans le navigateur (js/main.js) : aucune donnée n'est envoyée."""
import os, json
from common import *
from fiche_ui import _fin, _fr, options_dep, DEP_NOTE

FOLDER = "simulateur-pret-immobilier"
TITLE = "Simulateur de prêt immobilier et de frais de notaire"
SEO_TITLE = "Simulateur prêt immobilier et frais de notaire | LOTIER"
DESC = "Calculez gratuitement vos frais de notaire, votre mensualité de crédit et votre capacité d'emprunt. Simulation indicative, sans inscription, sans envoi de données."
LEAD = "Estimez en quelques secondes les frais de notaire, la mensualité de votre crédit et le prix du logement que vous pouvez viser. Gratuit, sans inscription."

f = _fin()
def _mens(capital, taux, ans):
    """Mensualité hors assurance d'un prêt à taux fixe."""
    i = taux / 1200; n = ans * 12
    return capital * i / (1 - (1 + i) ** -n)
_fr0 = lambda x: f"{x:,.0f}".replace(",", "\u202f") + "\u00a0€"
_t, _d = float(f.get("taux_credit", 3.31)), int(f.get("duree_ans", 20))
EXEMPLE = f"Exemple : 200\u202f000\u00a0€ empruntés sur {_d} ans à {_fr(_t)}\u00a0% coûtent {_fr0(_mens(200000, _t, _d))} par mois, hors assurance."
duree = int(f.get("duree_ans", 20)); taux = _fr(f.get("taux_credit", 3.31)); assur = _fr(f.get("taux_assurance", 0.30))
maj = f.get("date_maj", "")

FAQ = [
 (f"Quelle est la mensualité d'un prêt de 200\u202f000\u00a0€ sur {_d} ans ?",
  f"À {_fr(_t)}\u00a0%, le taux moyen relevé en décembre 2026 pour 20 ans, un prêt de 200\u202f000\u00a0€ coûte {_fr0(_mens(200000, _t, _d))} par mois hors assurance. Sur 25 ans au même taux, la mensualité descend à {_fr0(_mens(200000, _t, 25))}, mais les intérêts augmentent. Votre taux dépend de votre dossier."),
 ("Comment sont calculés les frais de notaire ?",
  "Ils comprennent les émoluments du notaire (un barème fixé par l'État, avec TVA), les droits et taxes reversés à l'État, au département et à la commune, la contribution de sécurité immobilière et des débours (frais avancés par le notaire). Dans l'ancien, ils représentent en général 7 à 8 % du prix ; dans le neuf, de l'ordre de 2 à 3 %. Dans l'Aude, le Gard et l'Hérault, le droit départemental a été porté à 5 % en 2025 ; il reste à 4,5 % pour une première propriété achetée comme résidence principale."),
 ("Les frais de notaire sont-ils négociables ?",
  "La plus grande partie correspond à des taxes qui ne se négocient pas. Les émoluments suivent un barème réglementé, avec une remise possible sur la part la plus élevée du prix selon les cas. Demandez une estimation écrite au notaire avant la signature."),
 ("Quelle mensualité puis-je supporter ?",
  "Les banques retiennent en principe un taux d'endettement d'au plus 35 % des revenus, assurance comprise, et une durée de prêt de 25 ans au plus (27 ans pour certains achats dans le neuf ou avec travaux). Le simulateur de capacité d'emprunt de cette page applique ce taux de 35 % à vos revenus, après déduction de vos crédits en cours."),
 ("Comment réduire le coût total d'un crédit immobilier ?",
  "Trois leviers : un apport plus élevé, une durée plus courte (les intérêts diminuent, la mensualité augmente) et la comparaison des offres, y compris celle de l'assurance emprunteur. Modifiez la durée et l'apport dans le simulateur pour voir l'effet sur le coût total."),
 ("Ce simulateur remplace-t-il une offre de prêt ?",
  "Non. C'est une estimation indicative et non contractuelle : elle ne constitue ni une offre de prêt ni un conseil en financement. Votre taux réel dépend de votre dossier. Pour une offre personnalisée, contactez votre banque ou un courtier."),
 ("Mes données sont-elles enregistrées ?",
  "Non. Le calcul s'effectue dans votre navigateur et rien n'est envoyé ni conservé. Aucune inscription n'est demandée."),
]

def build():
    prefix = "../"
    sim = f'''<section class="ann-card ann-sim" id="simulation" aria-labelledby="sim-h" data-sim data-prix="250000" data-debours="{int(f.get("debours", 1200))}">
        <h2 id="sim-h">Frais de notaire et mensualité</h2>
        <div class="sim-champs">
          <label>Prix du bien (€)<input type="text" inputmode="numeric" data-sim-prix value="250000" autocomplete="off"></label>
          <label>Apport personnel (€)<input type="text" inputmode="numeric" data-sim-apport value="50000" autocomplete="off"></label>
          <label><span>Durée du crédit : <output data-sim-duree-out>{duree}</output> ans</span><input type="range" min="7" max="30" step="1" value="{duree}" data-sim-duree></label>
          <label>Taux du crédit (% par an)<input type="text" inputmode="decimal" data-sim-taux value="{taux}" autocomplete="off"></label>
          <label>Assurance emprunteur (% par an)<input type="text" inputmode="decimal" data-sim-assur value="{assur}" autocomplete="off"></label>
          <label>Type de bien<select data-sim-neuf><option value="0">Ancien</option><option value="1">Neuf</option></select></label>
          <label>Droit départemental<select data-sim-dep>{options_dep()}</select></label>
        </div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Frais de notaire estimés</span><strong class="sim-big" data-sim-notaire>—</strong><span class="muted small" data-sim-notaire-pct></span>
            <ul class="sim-liste"><li><span>Émoluments du notaire (TTC)</span><b data-sim-emol>—</b></li><li><span>Droits et taxes (État, département, commune)</span><b data-sim-droits>—</b></li><li><span>Sécurité immobilière et débours</span><b data-sim-autres>—</b></li></ul></div>
          <div class="sim-col"><span class="sim-tag">Votre crédit</span><strong class="sim-big" data-sim-mens>—</strong><span class="muted small">par mois, assurance comprise</span>
            <ul class="sim-liste"><li><span>Montant emprunté</span><b data-sim-emprunt>—</b></li><li><span>Intérêts</span><b data-sim-interets>—</b></li><li><span>Assurance</span><b data-sim-assurtot>—</b></li><li><span>Coût total du crédit</span><b data-sim-cout>—</b></li></ul></div>
        </div>
        <p class="sim-budget" data-sim-budget></p>
        <div class="sim-capa" data-capa>
          <h2 id="capa-h">Quel prix puis-je viser ?</h2>
          <p class="muted">Indiquez vos revenus : le calcul retient une mensualité d'au plus 35 % de vos revenus, assurance comprise, avec la durée, le taux et le type de bien choisis ci-dessus.</p>
          <div class="sim-champs">
            <label>Revenus mensuels nets du foyer (€)<input type="text" inputmode="numeric" data-capa-revenus value="3500" autocomplete="off"></label>
            <label>Crédits en cours, par mois (€)<input type="text" inputmode="numeric" data-capa-credits value="0" autocomplete="off"></label>
            <label>Apport personnel (€)<input type="text" inputmode="numeric" data-capa-apport value="30000" autocomplete="off"></label>
          </div>
          <div class="sim-res" aria-live="polite">
            <div class="sim-col"><span class="sim-tag">Prix maximal du bien</span><strong class="sim-big" data-capa-prix>—</strong><span class="muted small">frais de notaire déduits</span>
              <ul class="sim-liste"><li><span>Frais de notaire estimés</span><b data-capa-frais>—</b></li><li><span>Budget total (apport compris)</span><b data-capa-budget>—</b></li></ul></div>
            <div class="sim-col"><span class="sim-tag">Capacité d'emprunt</span><strong class="sim-big" data-capa-emprunt>—</strong><span class="muted small">montant du crédit</span>
              <ul class="sim-liste"><li><span>Mensualité maximale (35 %)</span><b data-capa-mens>—</b></li></ul></div>
          </div>
        </div>
        <p class="sim-mentions small muted">Estimation indicative et non contractuelle, calculée avec des valeurs par défaut ({taux} % sur {duree} ans, valeurs du {e(maj)}), que vous pouvez modifier : elle ne constitue ni une offre de prêt ni un conseil en financement. {e(DEP_NOTE)} Le notaire confirmera les frais. Un crédit immobilier vous engage et doit être remboursé. Vérifiez vos capacités de remboursement avant de vous engager. Pour une offre personnalisée, contactez votre banque ou un courtier.</p>
      </section>'''
    faq = '<h2 id="questions">Questions fréquentes</h2><div class="faq faq-simple">' + "".join(
        f'<details><summary><h3>{e(q)}</h3></summary><div class="answer"><p>{e(a)}</p></div></details>' for q, a in FAQ) + "</div>"
    body = f'''    <section class="page-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">Simulateur de prêt</span></nav>
        <h1 class="display page-title">{e(TITLE)}</h1>
        <p class="lead">{e(LEAD)} {e(EXEMPLE)}</p>
      </div>
    </section>

    <article class="container article">
      {sim}
      <div class="prose" style="margin-top:32px">
        <h2 id="comprendre">Comprendre le résultat</h2>
        <p>Pour acheter un logement, il faut financer le prix du bien, mais aussi les frais de notaire, qui s'ajoutent au prix. Le simulateur calcule les deux : le budget total à prévoir, puis la part à emprunter une fois votre apport déduit.</p>
        <ul>
          <li><strong>Frais de notaire.</strong> Dans l'ancien, ils représentent en général 7 à 8 % du prix. Une grande partie correspond à des taxes reversées à l'État et aux collectivités. Dans le neuf, ils sont nettement plus faibles.</li>
          <li><strong>Mensualité.</strong> Elle comprend le remboursement du capital, les intérêts et l'assurance emprunteur. Une durée plus longue baisse la mensualité mais augmente le coût total du crédit.</li>
          <li><strong>Capacité d'emprunt.</strong> Les banques regardent surtout le taux d'endettement : en principe 35 % des revenus au plus, assurance comprise. Le simulateur applique ce taux à vos revenus, après vos crédits en cours.</li>
        </ul>
        <h2 id="et-apres">Et ensuite ?</h2>
        <p>Une fois votre budget fixé, repérez les biens qui y correspondent. Nos conseillers vous accompagnent dans la recherche, les visites et la négociation, en s'appuyant sur les prix réellement pratiqués dans chaque commune.</p>
        <p>Pour aller plus loin, lisez notre article sur les <a class="text-link" href="{prefix}blog/frais-de-notaire-comprendre.html">frais de notaire</a>, notre point sur les <a class="text-link" href="{prefix}blog/taux-credit-immobilier-decembre-2026-environ-3-9-pour-cent.html">taux de crédit en décembre 2026</a>, ou consultez nos <a class="text-link" href="{prefix}nos-annonces/">annonces à vendre</a>.</p>
        <p><a class="btn btn-navy btn-lg" href="{prefix}contact/">Parler à un conseiller</a></p>
        {faq}
      </div>
    </article>'''
    ld = [breadcrumb_ld([("Accueil", SITE + "/"), ("Simulateur de prêt", f"{SITE}/{FOLDER}/")]),
          {"@context": "https://schema.org", "@type": "WebApplication", "@id": f"{SITE}/{FOLDER}/#outil", "name": TITLE, "url": f"{SITE}/{FOLDER}/",
           "applicationCategory": "FinanceApplication", "operatingSystem": "Tous", "inLanguage": "fr-FR", "browserRequirements": "Nécessite JavaScript",
           "description": DESC, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
           "publisher": {"@id": SITE + "/#agence"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "@id": f"{SITE}/{FOLDER}/#faq", "inLanguage": "fr-FR",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]
    os.makedirs(f"{ROOT}/{FOLDER}", exist_ok=True)
    open(f"{ROOT}/{FOLDER}/index.html", "w", encoding="utf-8").write(
        shell(prefix, SEO_TITLE, DESC, f"{FOLDER}/", body, ld, "assets/og-lotier.jpg"))

build()
print("simulateur OK")
