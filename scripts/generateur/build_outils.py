# -*- coding: utf-8 -*-
"""Page « Boîte à outils » (/boite-a-outils/) : mensualité de crédit, frais de notaire, capacité d'emprunt, rentabilité locative.
Mêmes formules et mêmes paramètres par défaut (data/financement.json) que le simulateur. Calcul dans le navigateur (js/main.js) : aucune donnée envoyée."""
import os, json
from common import *
from fiche_ui import _fin, _fr, champ, duree_champ, neuf_champ, dep_champ, ligne, col, renta_panel

FOLDER = "boite-a-outils"
TITLE = "Boîte à outils : calculateurs immobiliers gratuits"
SEO_TITLE = "Calculateurs immobiliers gratuits | LOTIER"
DESC = "Calculateurs gratuits : loyer, mensualité, frais de notaire, capacité d'emprunt, rentabilité, amortissement, plus-value et GLI. Sans inscription ni envoi de données."
LEAD = "Mensualité de crédit, frais de notaire, capacité d'emprunt, estimation de loyer, rentabilité locative, amortissement, plus-value, éligibilité GLI : huit outils pour préparer votre projet. Gratuits, sans inscription, calculés dans votre navigateur."

f = _fin()
try: LC = json.load(open(f"{ROOT}/data/loyers-communes.json", encoding="utf-8"))
except (OSError, ValueError): LC = {"communes": []}
try: PV = json.load(open(f"{ROOT}/data/plus-value.json", encoding="utf-8"))
except (OSError, ValueError): PV = {}
duree = int(f.get("duree_ans", 20)); taux = _fr(f.get("taux_credit", 3.31)); assur = _fr(f.get("taux_assurance", 0.30))
dep = f.get("droit_departemental", 0.045); maj = f.get("date_maj", "")

TABS = [("loyer", "Estimer un loyer"), ("mensualite", "Mensualité de crédit"), ("notaire", "Frais de notaire"), ("capacite", "Capacité d'emprunt"), ("rentabilite", "Rentabilité locative"), ("amortissement", "Tableau d'amortissement"), ("plusvalue", "Plus-value immobilière"), ("gli", "Éligibilité GLI")]

FAQ = [
 ("Comment estimer le loyer de mon logement ?",
  "L'outil applique à votre surface le loyer d'annonce au mètre carré de votre commune pour le type de logement choisi, d'après la Carte des loyers de l'ANIL et du ministère du Logement, avec une fourchette à 95 %. C'est une première indication : l'état, l'étage, le quartier et les équipements font varier le loyer réel. Une estimation sur place reste plus précise."),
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
 ("Comment est calculée la plus-value immobilière ?",
  "C'est la différence entre le prix de vente (moins les frais de vente) et le prix d'achat majoré des frais d'achat et des travaux. Elle est imposée à 19 % pour l'impôt sur le revenu et à 17,2 % pour les prélèvements sociaux, après des abattements qui augmentent avec la durée de détention. Au-delà de 22 ans de détention, l'impôt sur le revenu disparaît ; au-delà de 30 ans, les prélèvements sociaux aussi."),
 ("Qui est exonéré de plus-value immobilière ?",
  "La vente de la résidence principale est exonérée, tout comme une vente dont le prix ne dépasse pas 15 000 €. D'autres exonérations existent sous conditions : première cession d'un autre logement avec remploi dans une résidence principale, âge et ressources du vendeur, notamment. Le calculateur ne les traite pas : demandez conseil à votre notaire."),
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
          <div class="sim-col"><span class="sim-tag">Votre mensualité</span><strong class="sim-big" data-o="mens">—</strong><span class="muted small">par mois, assurance comprise</span></div>
          <div class="sim-col"><span class="sim-tag">Coût du crédit</span><strong class="sim-big" data-o="cout">—</strong><span class="muted small">intérêts et assurance</span>
            <ul class="sim-liste">{ligne("Intérêts", "interets")}{ligne("Assurance", "assurance")}{ligne("Total remboursé", "rembourse")}</ul></div>
        </div>'''
    p_not = f'''<h2>Frais de notaire</h2>
        <p class="muted">Estimez les frais à prévoir en plus du prix, dans l'ancien ou dans le neuf.</p>
        <div class="sim-champs">{champ("Prix du bien (€)", "prix", "250000")}{neuf_champ()}{dep_champ()}</div>
        <div class="sim-res" aria-live="polite">
          {col("Frais de notaire estimés", "total", '<span data-o="pct"></span>', [ligne("Émoluments du notaire (TTC)", "em"), ligne("Droits et taxes (État, département, commune)", "droits"), ligne("Sécurité immobilière et débours", "autres")])}
          <div class="sim-col"><span class="sim-tag">Budget à prévoir</span><strong class="sim-big" data-o="budget">—</strong><span class="muted small">prix du bien et frais de notaire</span></div>
        </div>'''
    p_cap = f'''<h2>Capacité d'emprunt</h2>
        <p class="muted">Le calcul retient une mensualité d'au plus 35 % de vos revenus, assurance comprise, après vos crédits en cours.</p>
        <div class="sim-champs">{champ("Revenus mensuels nets du foyer (€)", "revenus", "3500")}{champ("Crédits en cours, par mois (€)", "credits", "0")}{champ("Apport personnel (€)", "apport", "30000")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}{neuf_champ()}{dep_champ()}</div>
        <div class="sim-res" aria-live="polite">
          {col("Prix maximal du bien", "prix", "frais de notaire déduits", [ligne("Frais de notaire estimés", "frais"), ligne("Budget total (apport compris)", "budget")])}
          {col("Capacité d'emprunt", "emprunt", "montant du crédit", [ligne("Mensualité maximale (35 %)", "mens")])}
        </div>'''
    p_ren = renta_panel(prefix)
    p_amo = f'''<h2>Tableau d'amortissement du crédit</h2>
        <p class="muted">Voyez, année après année, ce que vous remboursez en capital, en intérêts et en assurance, et le capital qu'il vous reste à rembourser. Taux fixe, mensualités constantes.</p>
        <div class="sim-champs">{champ("Montant emprunté (€)", "montant", "200000")}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}</div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Votre mensualité</span><strong class="sim-big" data-o="mens">—</strong><span class="muted small">par mois, assurance comprise</span></div>
          <div class="sim-col"><span class="sim-tag">Coût total du crédit</span><strong class="sim-big" data-o="cout">—</strong><span class="muted small">intérêts et assurance</span>
            <ul class="sim-liste">{ligne("Intérêts du premier mois", "interets1")}<li><span>Part des intérêts au début</span><b data-o="part1">—</b></li></ul></div>
        </div>
        <div class="art-table" tabindex="0" role="region" aria-label="Tableau d'amortissement, année par année"><table data-o-table>
          <thead><tr><th scope="col">Année</th><th scope="col">Capital remboursé</th><th scope="col">Intérêts</th><th scope="col">Assurance</th><th scope="col">Capital restant dû</th></tr></thead><tbody></tbody></table></div>
        <p class="outils-note">Au début, la plus grande part de la mensualité sert à payer les intérêts ; la part de capital remboursé augmente ensuite. En cas de remboursement anticipé ou de renégociation, le tableau change : demandez le tableau d'amortissement officiel à votre banque.</p>'''
    communes = sorted(LC.get("communes", []), key=lambda c: c["nom"])
    opts = "".join(f'<option value="{c["insee"]}">{e(c["nom"])}</option>' for c in communes)
    donnees = json.dumps({c["insee"]: {k: c[k] for k in ("nom", "zone", "t12", "t3", "maison")} for c in communes}, ensure_ascii=False, separators=(",", ":"))
    p_loy = f'''<h2>Estimer un loyer</h2>
        <p class="muted">Propriétaire bailleur ? Estimez le loyer mensuel hors charges que vous pouvez viser, selon la commune, le type de logement et la surface.</p>
        <div class="sim-champs"><label>Commune<select data-f="commune">{opts}</select></label><label>Type de logement<select data-f="segment"><option value="t12">Appartement T1 ou T2</option><option value="t3">Appartement T3 et plus</option><option value="maison">Maison</option></select></label>{champ("Surface habitable (m²)", "surface", "60")}{champ("Prix d'achat du bien (€, facultatif)", "prix", "")}</div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Loyer estimé</span><strong class="sim-big" data-o="loyer">—</strong><span class="muted small">par mois, hors charges</span>
            <ul class="sim-liste">{ligne("Fourchette probable (95 %)", "fourchette")}{ligne("Loyer au mètre carré", "m2")}{ligne("Loyer sur un an", "annuel")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Pour un propriétaire</span><strong class="sim-big" data-o="rendement">—</strong><span class="muted small" data-o="rendement-txt">Indiquez le prix d'achat pour obtenir le rendement brut.</span>
            <ul class="sim-liste">{ligne("Gestion complète LOTIER (8,4 % TTC)", "gestion")}{ligne("Tension locative de la commune", "zone")}</ul></div>
        </div>
        <script type="application/json" data-o-loyers>{donnees}</script>
        <p class="outils-note">Source : {e(LC.get("source", ""))}, consultée le {e(LC.get("consultee", ""))}. Il s'agit d'un loyer d'annonce modélisé pour la commune entière, pas d'un loyer constaté sur un bien : il ne tient pas compte de l'état, de l'étage, du quartier ni des équipements. Pour une estimation précise de votre bien, <a class="text-link" href="{prefix}contact/">contactez-nous</a> ; nous proposons aussi la <a class="text-link" href="{prefix}nos-honoraires/">gestion locative</a>.</p>'''
    p_pv = f'''<h2>Plus-value immobilière</h2>
        <p class="muted">Vous vendez un bien qui n'est pas votre résidence principale ? Estimez l'impôt sur la plus-value et ce qu'il vous reste après la vente, selon la durée de détention.</p>
        <div class="sim-champs">{champ("Prix de vente (€)", "pvvente", "250000")}{champ("Frais de vente déductibles (€) : agence, diagnostics", "pvcession", "0")}{champ("Prix d'achat (€)", "pvachat", "150000")}<label><span>Années de détention : <output data-o="ans-out">12</output> ans</span><input type="range" min="0" max="35" step="1" value="12" data-f="pvannees"></label>
          <label>Frais d'achat<select data-f="acqmode"><option value="forfait">Forfait de 7,5 % du prix</option><option value="reels">Frais réels (justificatifs)</option></select></label>{champ("Frais d'achat réels (€)", "acqreel", "0")}
          <label>Travaux<select data-f="travmode"><option value="forfait">Forfait de 15 % (plus de 5 ans)</option><option value="reels">Travaux réels (factures)</option><option value="aucun">Aucun travaux</option></select></label>{champ("Travaux réels (€)", "travreel", "0")}
          <label>Nature du bien<select data-f="nature"><option value="autre">Autre que la résidence principale</option><option value="rp">Résidence principale</option></select></label></div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Impôt sur la plus-value</span><strong class="sim-big" data-o="total">—</strong><span class="muted small" data-o="verdict"></span>
            <ul class="sim-liste">{ligne("Plus-value brute", "pvbrute")}{ligne("Impôt sur le revenu (" + _fr(PV.get("taux_ir", 0.19) * 100, 1) + " %)", "impir")}{ligne("Prélèvements sociaux (" + _fr(PV.get("taux_ps", 0.172) * 100, 1) + " %)", "impps")}{ligne("Surtaxe (plus-value nette au-delà de 50 000 €)", "surtaxe")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Ce qu'il vous reste</span><strong class="sim-big" data-o="net">—</strong><span class="muted small">prix de vente moins frais de vente et impôt, avant remboursement d'un éventuel crédit</span>
            <ul class="sim-liste">{ligne("Abattement impôt sur le revenu", "abir")}{ligne("Abattement prélèvements sociaux", "abps")}{ligne("Plus-value imposable (impôt sur le revenu)", "pvir")}{ligne("Plus-value imposable (prélèvements sociaux)", "pvps")}</ul></div>
        </div>
        <p class="outils-note">Calcul d'après les règles de droit commun publiées sur impots.gouv.fr et service-public.gouv.fr (vérifiées le {e(PV.get("date_verification", ""))}). Ne sont pas pris en compte : le remploi dans une résidence principale, les exonérations liées à l'âge, aux ressources ou à la résidence à l'étranger, les abattements exceptionnels, les amortissements d'une location meublée et les terrains à bâtir. Un notaire calcule l'impôt exact au moment de la vente.</p>'''
    p_gli = f'''<h2>Éligibilité à la garantie loyers impayés (GLI)</h2>
        <p class="muted">Pour un propriétaire ou un locataire : testez si le dossier a de bonnes chances d'être accepté par un assureur de loyers impayés. Résultat indicatif : chaque assureur fixe ses propres critères et décide après étude du dossier.</p>
        <div class="sim-champs">{champ("Loyer mensuel hors charges (€)", "loyer", "700")}{champ("Charges mensuelles (€)", "charges", "50")}{champ("Revenus mensuels nets du locataire (€)", "revenus", "2300")}<label>Situation du locataire<select data-f="situation"><option value="cdi">CDI (période d'essai terminée)</option><option value="fonction">Fonctionnaire ou titulaire</option><option value="retraite">Retraité</option><option value="essai">CDI en période d'essai</option><option value="cdd">CDD ou intérim</option><option value="indep">Indépendant ou chef d'entreprise</option><option value="etudiant">Étudiant ou sans emploi</option></select></label></div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Résultat indicatif</span><strong class="sim-big" data-o="verdict">—</strong><span class="muted small" data-o="detail"></span>
            <ul class="sim-liste">{ligne("Loyer charges comprises", "cc")}{ligne("Revenus rapportés au loyer", "ratio")}{ligne("Part du loyer dans les revenus", "effort")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Coût de la garantie</span><strong class="sim-big" data-o="prime1">—</strong><span class="muted small">Assurances Chevalier : 4 % du loyer charges comprises</span>
            <ul class="sim-liste">{ligne("Mila / Zelok (3,5 % TTC)", "prime2")}</ul></div>
        </div>
        <p class="outils-note">La garantie est facultative. LOTIER vous la propose avec la gestion locative : voir nos <a class="text-link" href="{prefix}nos-honoraires/">honoraires</a> ou <a class="text-link" href="{prefix}contact/">contactez-nous</a>.</p>'''
    panels = "".join(f'<div class="outils-panneau" data-o-panel="{k}" id="panneau-{k}" role="tabpanel" aria-labelledby="onglet-{k}"{"" if i == 0 else " hidden"}>{c}</div>'
                     for i, (k, c) in enumerate(zip([t[0] for t in TABS], [p_loy, p_mens, p_not, p_cap, p_ren, p_amo, p_pv, p_gli])))
    tabs = "".join(f'<button type="button" class="chip-link{" is-on" if i == 0 else ""}" role="tab" id="onglet-{k}" data-o-tab="{k}" aria-controls="panneau-{k}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{e(t)}</button>' for i, (k, t) in enumerate(TABS))
    outils = f'''<section class="ann-card ann-sim" id="outils" aria-label="Calculateurs" data-outils data-debours="{int(f.get("debours", 1200))}" data-pv-ir="{PV.get("taux_ir", 0.19)}" data-pv-ps="{PV.get("taux_ps", 0.172)}">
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
