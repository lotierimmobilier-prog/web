# -*- coding: utf-8 -*-
"""Page « Boîte à outils » (/boite-a-outils/) : mensualité de crédit, frais de notaire, capacité d'emprunt, rentabilité locative.
Mêmes formules et mêmes paramètres par défaut (data/financement.json) que le simulateur. Calcul dans le navigateur (js/main.js) : aucune donnée envoyée."""
import os
from common import *
from fiche_ui import _fin, _fr

FOLDER = "boite-a-outils"
TITLE = "Boîte à outils : calculateurs immobiliers gratuits"
SEO_TITLE = "Calculateurs immobiliers gratuits | LOTIER"
DESC = "Calculateurs gratuits : mensualité, frais de notaire, capacité d'emprunt, rentabilité locative, amortissement et éligibilité GLI. Sans inscription ni envoi de données."
LEAD = "Mensualité de crédit, frais de notaire, capacité d'emprunt, rentabilité locative, amortissement, éligibilité GLI : six outils pour préparer votre projet. Gratuits, sans inscription, calculés dans votre navigateur."

f = _fin()
duree = int(f.get("duree_ans", 20)); taux = _fr(f.get("taux_credit", 3.31)); assur = _fr(f.get("taux_assurance", 0.30))
dep = f.get("droit_departemental", 0.045); maj = f.get("date_maj", "")

def champ(lab, nom, val, mode="numeric"):
    return f'<label>{lab}<input type="text" inputmode="{mode}" data-f="{nom}" value="{val}" autocomplete="off"></label>'
def duree_champ(val=duree):
    return f'<label><span>Durée du crédit : <output data-r="duree-out">{val}</output> ans</span><input type="range" min="5" max="30" step="1" value="{val}" data-f="duree"></label>'
def neuf_champ():
    return '<label>Type de bien<select data-f="neuf"><option value="0">Ancien</option><option value="1">Neuf</option></select></label>'
def dep_champ():
    return f'<label>Droit départemental<select data-f="dep"><option value="0.045"{" selected" if abs(dep - 0.045) < 1e-9 else ""}>4,5 %</option><option value="0.05"{" selected" if abs(dep - 0.05) < 1e-9 else ""}>5 %</option></select></label>'
def ligne(lab, nom): return f'<li><span>{lab}</span><b data-r="{nom}">—</b></li>'
def col(tag, big, sous, lignes):
    return f'<div class="sim-col"><span class="sim-tag">{tag}</span><strong class="sim-big" data-r="{big}">—</strong><span class="muted small">{sous}</span><ul class="sim-liste">{"".join(lignes)}</ul></div>'

TABS = [("mensualite", "Mensualité de crédit"), ("notaire", "Frais de notaire"), ("capacite", "Capacité d'emprunt"), ("rentabilite", "Rentabilité locative"), ("amortissement", "Tableau d'amortissement"), ("gli", "Éligibilité GLI")]

FAQ = [
 ("Comment calcule-t-on la rentabilité locative ?",
  "La rentabilité brute est le loyer annuel divisé par le prix d'achat. La rentabilité nette tient compte des dépenses (charges non récupérables, taxe foncière, assurance, gestion, vacance locative) et se rapporte à l'investissement total : prix, frais de notaire et travaux. Les deux sont calculées avant impôts."),
 ("Quelle rentabilité locative peut-on viser ?",
  "Elle varie beaucoup selon la ville, le type de bien et son état. Plus le prix au mètre carré est élevé, plus la rentabilité brute a tendance à baisser. Comparez toujours rentabilité nette, risque de vacance et potentiel de revalorisation, et pas seulement le chiffre brut."),
 ("Qu'est-ce qu'un tableau d'amortissement ?",
  "C'est l'échéancier de votre crédit : pour chaque période, il détaille la part de capital remboursé, les intérêts payés et le capital restant dû. Avec des mensualités constantes, les intérêts pèsent surtout au début et la part de capital grandit avec le temps."),
 ("Qu'est-ce que la garantie loyers impayés (GLI) ?",
  "C'est une assurance facultative que souscrit le propriétaire pour être indemnisé si le locataire ne paie plus son loyer, selon les conditions du contrat. L'assureur étudie le dossier du locataire avant d'accepter : l'outil d'éligibilité donne une première indication, sans valeur de décision."),
 ("Quels critères pour être éligible à la GLI ?",
  "Les assureurs regardent surtout les revenus du locataire, souvent au moins trois fois le loyer charges comprises, et la stabilité de sa situation professionnelle. Les critères exacts varient d'un assureur à l'autre : seule l'étude du dossier fait foi."),
 ("Que veut dire cash-flow ?",
  "C'est la différence, chaque mois, entre les loyers encaissés après dépenses et la mensualité du crédit. Positif, le bien se finance seul ; négatif, vous complétez de votre poche. Le calcul est fait avant impôts : votre situation fiscale peut changer le résultat."),
 ("Comment sont calculés les frais de notaire ?",
  "Ils comprennent les émoluments du notaire (barème réglementé, TVA comprise), les droits et taxes reversés à l'État et aux collectivités, la contribution de sécurité immobilière et des débours. Dans l'ancien, comptez en général 7 à 8 % du prix ; dans le neuf, environ 2 à 3 %."),
 ("Quelle capacité d'emprunt avec mes revenus ?",
  "Les banques retiennent en principe un taux d'endettement d'au plus 35 % des revenus, assurance comprise. L'outil applique ce taux à vos revenus, après déduction de vos crédits en cours, avec la durée et le taux que vous choisissez."),
 ("Ces outils remplacent-ils le conseil d'un professionnel ?",
  "Non. Ce sont des estimations indicatives et non contractuelles : elles ne constituent ni une offre de prêt, ni un conseil fiscal ou en investissement. Votre banque, votre notaire et votre conseiller restent les interlocuteurs pour un chiffrage personnalisé."),
 ("Mes données sont-elles enregistrées ?",
  "Non. Les calculs s'effectuent dans votre navigateur ; rien n'est envoyé ni conservé et aucune inscription n'est demandée."),
]

def build():
    prefix = "../"
    p_mens = f'''<h2>Mensualité de crédit</h2>
        <p class="muted">Indiquez le montant à emprunter, la durée et le taux : vous obtenez la mensualité (assurance comprise) et le coût total du crédit.</p>
        <div class="sim-champs">{champ("Montant emprunté (€)", "montant", "200000")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}</div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Votre mensualité</span><strong class="sim-big" data-r="mens">—</strong><span class="muted small">par mois, assurance comprise</span></div>
          <div class="sim-col"><span class="sim-tag">Coût du crédit</span><strong class="sim-big" data-r="cout">—</strong><span class="muted small">intérêts et assurance</span>
            <ul class="sim-liste">{ligne("Intérêts", "interets")}{ligne("Assurance", "assurance")}{ligne("Total remboursé", "rembourse")}</ul></div>
        </div>'''
    p_not = f'''<h2>Frais de notaire</h2>
        <p class="muted">Estimez les frais à prévoir en plus du prix, dans l'ancien ou dans le neuf.</p>
        <div class="sim-champs">{champ("Prix du bien (€)", "prix", "250000")}{neuf_champ()}{dep_champ()}</div>
        <div class="sim-res" aria-live="polite">
          {col("Frais de notaire estimés", "total", '<span data-r="pct"></span>', [ligne("Émoluments du notaire (TTC)", "em"), ligne("Droits et taxes (État, département, commune)", "droits"), ligne("Sécurité immobilière et débours", "autres")])}
          <div class="sim-col"><span class="sim-tag">Budget à prévoir</span><strong class="sim-big" data-r="budget">—</strong><span class="muted small">prix du bien et frais de notaire</span></div>
        </div>'''
    p_cap = f'''<h2>Capacité d'emprunt</h2>
        <p class="muted">Le calcul retient une mensualité d'au plus 35 % de vos revenus, assurance comprise, après vos crédits en cours.</p>
        <div class="sim-champs">{champ("Revenus mensuels nets du foyer (€)", "revenus", "3500")}{champ("Crédits en cours, par mois (€)", "credits", "0")}{champ("Apport personnel (€)", "apport", "30000")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}{neuf_champ()}{dep_champ()}</div>
        <div class="sim-res" aria-live="polite">
          {col("Prix maximal du bien", "prix", "frais de notaire déduits", [ligne("Frais de notaire estimés", "frais"), ligne("Budget total (apport compris)", "budget")])}
          {col("Capacité d'emprunt", "emprunt", "montant du crédit", [ligne("Mensualité maximale (35 %)", "mens")])}
        </div>'''
    p_ren = f'''<h2>Rentabilité locative</h2>
        <p class="muted">Pour un investissement locatif : rentabilité brute et nette avant impôts, puis effort d'épargne mensuel si vous empruntez.</p>
        <div class="sim-champs">{champ("Prix d'achat (€)", "prix", "150000")}{champ("Travaux (€)", "travaux", "0")}{champ("Loyer mensuel hors charges (€)", "loyer", "750")}{champ("Mois sans locataire par an", "vacance", "1")}{champ("Charges non récupérables par an (€)", "charges", "400")}{champ("Taxe foncière par an (€)", "tf", "900")}{champ("Assurance propriétaire non occupant par an (€)", "pno", "150")}{champ("Frais de gestion LOTIER (% des loyers, TTC)", "gestion", "8,4", "decimal")}{neuf_champ()}{dep_champ()}</div>
        <p class="outils-note">Par défaut, le calcul retient nos frais de gestion complète : 7 % HT des loyers, soit 8,4 % TTC. LOTIER vous propose la gestion de votre bien (gestion administrative, quotidienne et financière, contentieux et travaux) : voir nos <a class="text-link" href="{prefix}nos-honoraires/">honoraires de gestion</a> ou <a class="text-link" href="{prefix}contact/">contactez-nous</a>. Mettez 0 si vous gérez vous-même.</p>
        <h3>Financement (facultatif)</h3>
        <div class="sim-champs">{champ("Apport personnel (€)", "apport", "30000")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}</div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Rentabilité nette</span><strong class="sim-big" data-r="net">—</strong><span class="muted small">avant impôts, sur l'investissement total</span>
            <ul class="sim-liste">{ligne("Rentabilité brute", "brut")}{ligne("Investissement total", "invest")}{ligne("dont frais de notaire", "frais")}{ligne("Loyers encaissés par an", "annuel")}{ligne("Dépenses par an", "depenses")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Cash-flow mensuel</span><strong class="sim-big" data-r="cfmens">—</strong><span class="muted small" data-r="cf"></span>
            <ul class="sim-liste">{ligne("Mensualité du crédit", "mens")}</ul></div>
        </div>'''
    p_amo = f'''<h2>Tableau d'amortissement du crédit</h2>
        <p class="muted">Voyez, année après année, ce que vous remboursez en capital, en intérêts et en assurance, et le capital qu'il vous reste à rembourser. Taux fixe, mensualités constantes.</p>
        <div class="sim-champs">{champ("Montant emprunté (€)", "montant", "200000")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}</div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Votre mensualité</span><strong class="sim-big" data-r="mens">—</strong><span class="muted small">par mois, assurance comprise</span></div>
          <div class="sim-col"><span class="sim-tag">Coût total du crédit</span><strong class="sim-big" data-r="cout">—</strong><span class="muted small">intérêts et assurance</span>
            <ul class="sim-liste">{ligne("Intérêts du premier mois", "interets1")}<li><span>Part des intérêts au début</span><b data-r="part1">—</b></li></ul></div>
        </div>
        <div class="art-table" tabindex="0" role="region" aria-label="Tableau d'amortissement, année par année"><table data-r-table>
          <thead><tr><th scope="col">Année</th><th scope="col">Capital remboursé</th><th scope="col">Intérêts</th><th scope="col">Assurance</th><th scope="col">Capital restant dû</th></tr></thead><tbody></tbody></table></div>
        <p class="outils-note">Au début, la plus grande part de la mensualité sert à payer les intérêts ; la part de capital remboursé augmente ensuite. En cas de remboursement anticipé ou de renégociation, le tableau change : demandez le tableau d'amortissement officiel à votre banque.</p>'''
    p_gli = f'''<h2>Éligibilité à la garantie loyers impayés (GLI)</h2>
        <p class="muted">Pour un propriétaire ou un locataire : testez si le dossier a de bonnes chances d'être accepté par un assureur de loyers impayés. Résultat indicatif : chaque assureur fixe ses propres critères et décide après étude du dossier.</p>
        <div class="sim-champs">{champ("Loyer mensuel hors charges (€)", "loyer", "700")}{champ("Charges mensuelles (€)", "charges", "50")}{champ("Revenus mensuels nets du locataire (€)", "revenus", "2300")}<label>Situation du locataire<select data-f="situation"><option value="cdi">CDI (période d'essai terminée)</option><option value="fonction">Fonctionnaire ou titulaire</option><option value="retraite">Retraité</option><option value="essai">CDI en période d'essai</option><option value="cdd">CDD ou intérim</option><option value="indep">Indépendant ou chef d'entreprise</option><option value="etudiant">Étudiant ou sans emploi</option></select></label></div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Résultat indicatif</span><strong class="sim-big" data-r="verdict">—</strong><span class="muted small" data-r="detail"></span>
            <ul class="sim-liste">{ligne("Loyer charges comprises", "cc")}{ligne("Revenus rapportés au loyer", "ratio")}{ligne("Part du loyer dans les revenus", "effort")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Coût de la garantie</span><strong class="sim-big" data-r="prime1">—</strong><span class="muted small">Assurances Chevalier : 4 % du loyer charges comprises</span>
            <ul class="sim-liste">{ligne("Mila / Zelok (3,5 % TTC)", "prime2")}</ul></div>
        </div>
        <p class="outils-note">La garantie est facultative. LOTIER vous la propose avec la gestion locative : voir nos <a class="text-link" href="{prefix}nos-honoraires/">honoraires</a> ou <a class="text-link" href="{prefix}contact/">contactez-nous</a>.</p>'''
    panels = "".join(f'<div class="outils-panneau" data-o-panel="{k}" id="panneau-{k}" role="tabpanel" aria-labelledby="onglet-{k}"{"" if i == 0 else " hidden"}>{c}</div>'
                     for i, (k, c) in enumerate(zip([t[0] for t in TABS], [p_mens, p_not, p_cap, p_ren, p_amo, p_gli])))
    tabs = "".join(f'<button type="button" class="chip-link{" is-on" if i == 0 else ""}" role="tab" id="onglet-{k}" data-o-tab="{k}" aria-controls="panneau-{k}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{e(t)}</button>' for i, (k, t) in enumerate(TABS))
    outils = f'''<section class="ann-card ann-sim" id="outils" aria-label="Calculateurs" data-outils data-debours="{int(f.get("debours", 1200))}">
        <div class="outils-onglets" role="tablist" aria-label="Choisir un calculateur">{tabs}</div>
        {panels}
        <p class="sim-mentions small muted">Estimations indicatives et non contractuelles, calculées avec des valeurs par défaut ({taux} % sur {duree} ans, valeurs du {e(maj)}) que vous pouvez modifier : elles ne constituent ni une offre de prêt, ni un conseil financier, fiscal ou en investissement. Les frais de notaire dépendent du dossier ; le notaire les confirmera. La rentabilité est calculée avant impôts et ne tient pas compte des gros travaux futurs ni de la revente. Un crédit immobilier vous engage et doit être remboursé : vérifiez vos capacités de remboursement avant de vous engager.</p>
      </section>'''
    faq = '<h2 id="questions">Questions fréquentes</h2><div class="faq faq-simple">' + "".join(
        f'<details><summary><h3>{e(q)}</h3></summary><div class="answer"><p>{e(a)}</p></div></details>' for q, a in FAQ) + "</div>"
    body = f'''    <section class="page-hero">
      <span class="orb o1" aria-hidden="true"></span><span class="orb o2" aria-hidden="true"></span>
      <div class="container">
        <nav class="breadcrumb" aria-label="Fil d'Ariane"><a href="{prefix}index.html">Accueil</a><span aria-hidden="true">/</span><span aria-current="page">Boîte à outils</span></nav>
        <h1 class="display page-title">{e(TITLE)}</h1>
        <p class="lead">{e(LEAD)}</p>
      </div>
    </section>

    <article class="container article">
      {outils}
      <noscript><p class="muted">Les calculateurs ont besoin de JavaScript pour fonctionner.</p></noscript>
      <div class="prose" style="margin-top:32px">
        <h2 id="aller-plus-loin">Aller plus loin</h2>
        <p>Chaque outil répond à une étape du projet : définir son budget, estimer les frais, calculer l'échéance, puis, pour un investisseur, vérifier que le loyer couvre le crédit et les charges.</p>
        <ul class="outils-cartes">
          <li><a href="{prefix}simulateur-pret-immobilier/"><strong>Simulateur de prêt complet</strong>Frais de notaire, mensualité et prix visé sur une seule page.</a></li>
          <li><a href="{prefix}guides/"><strong>Guides pratiques</strong>Vendre, acheter, louer, gérer : dix guides à lire ou à imprimer.</a></li>
          <li><a href="{prefix}prix-immobilier/"><strong>Prix de l'immobilier</strong>Les prix au mètre carré réellement pratiqués dans chaque commune.</a></li>
          <li><a href="{prefix}nos-annonces/"><strong>Nos annonces</strong>Biens à vendre et à louer près de chez vous.</a></li>
        </ul>
        <p><a class="btn btn-navy btn-lg" href="{prefix}contact/">Parler à un conseiller</a></p>
        {faq}
      </div>
    </article>'''
    ld = [breadcrumb_ld([("Accueil", SITE + "/"), ("Boîte à outils", f"{SITE}/{FOLDER}/")]),
          {"@context": "https://schema.org", "@type": "WebApplication", "@id": f"{SITE}/{FOLDER}/#outil", "name": TITLE, "url": f"{SITE}/{FOLDER}/",
           "applicationCategory": "FinanceApplication", "operatingSystem": "Tous", "inLanguage": "fr-FR", "browserRequirements": "Nécessite JavaScript",
           "featureList": [t for _, t in TABS], "description": DESC, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
           "publisher": {"@id": SITE + "/#organization"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "@id": f"{SITE}/{FOLDER}/#faq", "inLanguage": "fr-FR",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]
    os.makedirs(f"{ROOT}/{FOLDER}", exist_ok=True)
    open(f"{ROOT}/{FOLDER}/index.html", "w", encoding="utf-8").write(
        shell(prefix, SEO_TITLE, DESC, f"{FOLDER}/", body, ld, "assets/og-lotier.jpg"))

build()
print("outils OK")
