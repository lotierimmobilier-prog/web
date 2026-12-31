# -*- coding: utf-8 -*-
"""Blocs de présentation d'une fiche d'annonce (style « portail » : mosaïque, infos-clés, atouts, détail du prix, bilan énergie, partenaire).
Fonctions pures : elles reçoivent les données d'une annonce et rendent du HTML ; aucune écriture de fichier."""
import re as _re
from common import e, bien_neuf
import json as _json, os as _os
from common import ROOT as _ROOT

NB = " "
PAPERNEST = ("https://app.papernest.com/onboarding?anonymous&x=a45d02d5-18bf-4b8b-a028-baf31f1cb7b7"
             "&y=1bd41d4a-598b-4237-a49f-03d0eaaaaaaa&destination=intro-call-or-app__generic&user.campaign=app_link")


def _ico(path): return f'<svg class="fi" viewBox="0 0 24 24" aria-hidden="true">{path}</svg>'

ICO = {
    "surface": _ico('<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>'),
    "pieces": _ico('<path d="M4 20V5h10v15M14 9h6v11M2 20h20M8 10h2M8 14h2"/>'),
    "chambres": _ico('<path d="M3 18v-6a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v6M3 15h18M6 10V7a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v3"/>'),
    "sdb": _ico('<path d="M4 12h16v3a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4zM6 12V6a2 2 0 0 1 4 0M7 19l-1 2M17 19l1 2"/>'),
    "annee": _ico('<path d="M3 11l9-7 9 7M5 10v10h14V10M10 20v-6h4v6"/>'),
    "etage": _ico('<path d="M4 20h16M6 20V9h12v11M9 9V4h6v5"/>'),
    "terrain": _ico('<path d="M3 17l5-9 4 6 3-4 6 7zM3 21h18"/>'),
    "chauffage": _ico('<path d="M12 3s5 4 5 9a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3 0-5 1-8z"/>'),
    "type": _ico('<path d="M3 21V8l9-5 9 5v13M9 21v-7h6v7"/>'),
    "ok": _ico('<path d="M5 12l4.5 4.5L19 7"/>'),
    "phone": _ico('<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>'),
    "plug": _ico('<path d="M9 3v5M15 3v5M7 8h10v3a5 5 0 0 1-10 0zM12 16v5"/>'),
    "photos": _ico('<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M21 16l-5-5-8 8"/>'),
}


def valeurs(blocs):
    """{libellé: valeur} à plat, tous blocs confondus (le premier gagne)."""
    out = {}
    for b in blocs or []:
        for k, v in b["lignes"]:
            out.setdefault(k, v)
    return out


def _num(s):
    m = _re.search(r"\d+(?:[.,]\d+)?", s or "")
    return m.group(0).replace(".", ",") if m else None


# ---------- Informations-clés ----------
def cles_bloc(a, v):
    """Tuiles à icône : surface, pièces, chambres, salles d'eau, terrain, année, étage, chauffage."""
    t = []
    if a.get("surface"): t.append(("surface", f"{a['surface']:g}".replace(".", ",") + f"{NB}m²", "Surface"))
    if v.get("Pièces"): t.append(("pieces", v["Pièces"], "Pièce" + ("s" if _num(v["Pièces"]) not in (None, "1") else "")))
    if a.get("chambres"): t.append(("chambres", str(a["chambres"]), "Chambre" + ("s" if a["chambres"] > 1 else "")))
    sdb = a.get("sdb") or _num(v.get("Salles d'eau")) or _num(v.get("Salles de bain"))
    if sdb: t.append(("sdb", str(sdb), "Salle" + ("s" if str(sdb) != "1" else "") + " d'eau/bain"))
    if v.get("Terrain"): t.append(("terrain", v["Terrain"].replace(" m²", f"{NB}m²"), "Terrain"))
    if v.get("Année de construction"): t.append(("annee", v["Année de construction"], "Construction"))
    if v.get("Étage"): t.append(("etage", v["Étage"], "Étage"))
    if v.get("Chauffage"): t.append(("chauffage", v["Chauffage"], "Chauffage"))
    if not t: return ""
    items = "".join(f'<li>{ICO[i]}<strong>{e(val)}</strong><span>{e(lab)}</span></li>' for i, val, lab in t)
    return f'<section class="ann-card ann-keys" aria-labelledby="ann-h-cles"><h2 id="ann-h-cles">Informations clés</h2><ul class="ann-keys-grid">{items}</ul></section>'


# ---------- Atouts ----------
_ATOUTS = ("Terrasse", "Balcon", "Garage", "Parking", "Boxe", "Cave", "Piscine", "Ascenseur", "Climatisation", "Gardien", "Meublé")

def atouts_bloc(v):
    """Pastilles pour les équipements présents (« Oui ») + cuisine et exposition quand elles sont renseignées."""
    chips = [k for k in _ATOUTS if str(v.get(k, "")).strip().lower() == "oui"]
    extra = []
    if v.get("Cuisine"): extra.append("Cuisine " + v["Cuisine"].lower())
    if v.get("Exposition"): extra.append("Exposition " + v["Exposition"].lower())
    if not chips and not extra: return ""
    items = "".join(f'<li>{ICO["ok"]}{e(c)}</li>' for c in chips + extra)
    return f'<section class="ann-card ann-atouts" aria-labelledby="ann-h-atouts"><h2 id="ann-h-atouts">Les atouts du bien</h2><ul class="ann-chips">{items}</ul></section>'


# ---------- Caractéristiques détaillées (hors prix, hors situation) ----------
def caracteristiques_bloc(blocs):
    sections = ""
    for b in blocs or []:
        if b["titre"] in ("Informations financières", "Situation"): continue
        lignes = [(k, val) for k, val in b["lignes"] if k != "Détails procédures"]
        if not lignes: continue
        dl = "".join(f"<div><dt>{e(k)}</dt><dd>{e(val)}</dd></div>" for k, val in lignes)
        sections += f'<div class="ann-carac-grp"><h3>{e(b["titre"])}</h3><dl>{dl}</dl></div>'
    return f'<section class="ann-card ann-carac" aria-labelledby="ann-h-carac"><h2 id="ann-h-carac">Caractéristiques</h2><div class="ann-carac-grid">{sections}</div></section>' if sections else ""


# ---------- Détail du prix ----------
def _euros(n):
    """360.25 -> « 360,25 € » ; 1078 -> « 1 078 € »."""
    n = float(n)
    t = f"{n:,.2f}".replace(",", "\u202f").replace(".", ",")
    return (t[:-3] if t.endswith(",00") else t) + f"{NB}€"

def _libelle_honoraires(k):
    """Libellé d'une ligne d'honoraires de location venue de la source, avec la mention TTC et la personne qui paie quand la source les donne."""
    b = k.lower()
    qui = "locataire" if "locataire" in b else "propriétaire" if ("propriétaire" in b or "bailleur" in b) else ""
    suffixe = " (" + ", ".join(x for x in (qui, "TTC" if "ttc" in b else "") if x) + ")" if (qui or "ttc" in b) else ""
    if "état des lieux" in b or "etat des lieux" in b: nom = "État des lieux"
    elif "visite" in b or "dossier" in b: nom = "Visite, dossier et rédaction du bail" if ("rédaction" in b or "redaction" in b or "bail" in b) else "Visite et constitution du dossier"
    elif "rédaction" in b or "redaction" in b or "bail" in b: nom = "Rédaction du bail"
    else: return k
    return nom + suffixe

def _montant(t):
    """« 9 017 € / mois » -> 9017.0 ; rien d'exploitable -> 0."""
    import re as _r
    m = _r.search(r"\d[\d\s\u202f\u00a0]*(?:[.,]\d+)?", str(t or ""))
    if not m: return 0.0
    try: return float(_r.sub(r"[\s\u202f\u00a0]", "", m.group(0)).replace(",", "."))
    except ValueError: return 0.0

def prix_bloc(a, v, price, notes, honoraires_texte=None, honoraires_hektor=None):
    loc = a["type"] == "location"
    cartes = [("Loyer" if loc else "Prix", price, "Charges comprises" if loc and any("comprises" in n.lower() for n in notes) else "Frais d'agence inclus" if not loc else "")]
    ordre = ("Loyer charges comprises", "Provisions sur charges", "Forfait de charges", "Dépôt de garantie", "Charge honoraires", "Honoraires", "Montant honoraires",
             "Honoraires état des lieux (TTC, charge locataire)", "Charges annuelles", "Prix hors honoraires", "Charges récupérables", "Modalités de règlement des charges", "Caractère meublé")
    vus = set()
    cc_inclus = loc and cartes[0][2] == "Charges comprises"
    if loc: vus.add("Loyer charges comprises")          # déjà donné par la carte principale : pas de doublon
    for k in ordre:
        if v.get(k) and k not in vus:
            vus.add(k)
            val = v[k]
            lab = {"Charge honoraires": "Honoraires à la charge de", "Charges annuelles": "Charges de copropriété", "Honoraires état des lieux (TTC, charge locataire)": "État des lieux (locataire, TTC)"}.get(k, k)
            cartes.append((lab, val, ""))
    if cc_inclus:
        # Loyer hors charges = loyer charges comprises moins les charges (provisions, forfait ou charges récupérables) quand la fiche les indique ; affiché avant les charges.
        cc = _montant(v.get("Loyer charges comprises")) or _montant(price)
        cle_ch = next((k for k in ("Provisions sur charges", "Forfait de charges", "Charges récupérables") if _montant(v.get(k))), None)
        if cc and cle_ch:
            ch = _montant(v[cle_ch])
            if 0 < ch < cc:
                ch_cartes = [c for c in cartes if c[0] == cle_ch]
                cartes = [c for c in cartes if c[0] != cle_ch]
                cartes[1:1] = [("Loyer hors charges", _euros(cc - ch) + " / mois", "")] + [(("Charges" if cle_ch == "Charges récupérables" else cle_ch), ch_cartes[0][1], "")]
    # Honoraires de location : toute autre ligne d'honoraires fournie par la source (visite, dossier, rédaction du bail…) est affichée,
    # une ligne par poste. Aucun montant n'est calculé ici : le calcul appartient à l'agence.
    if loc:
        for k, val in v.items():
            if k in vus or "honoraire" not in k.lower() or not val: continue
            vus.add(k)
            cartes.append((_libelle_honoraires(k), val, ""))
        hk = honoraires_hektor or {}
        if hk.get("locataire"):
            # relevés dans l'export Hektor de l'agence (champ « honoraires » de l'annonce) : recopiés, jamais calculés
            sous = f"dont état des lieux {_euros(hk['etat_des_lieux'])}" if hk.get("etat_des_lieux") else ""
            if sous: cartes = [c for c in cartes if c[0] != "État des lieux (locataire, TTC)"]      # déjà détaillé dans la ligne ci-dessous
            cartes.append(("Honoraires à la charge du locataire (TTC)", _euros(hk["locataire"]), sous))
        elif honoraires_texte:
            cartes.append(("Honoraires de l'agence", honoraires_texte, "D'après le descriptif de l'annonce"))
    items = "".join(f'<li><span>{e(l)}</span><strong{" class=\"long\"" if len(val) > 22 else ""}>{e(val)}</strong>{f"<em>{e(sub)}</em>" if sub else ""}</li>' for l, val, sub in cartes)
    return f'<section class="ann-card ann-prix" aria-labelledby="ann-h-prix"><h2 id="ann-h-prix">Détail du prix</h2><ul class="ann-prix-grid">{items}</ul></section>'


# ---------- Bilan énergie compact ----------
_COULEURS = {"A": "#319834", "B": "#33cc31", "C": "#cbfc34", "D": "#fbfe06", "E": "#fbcc05", "F": "#fc9935", "G": "#fc0205"}

def _frise(titre, classe, valeur, unite):
    cases = "".join(f'<span class="{"is-on" if L == classe else ""}" style="--c:{_COULEURS[L]}">{L}</span>' for L in "ABCDEFG")
    val = f'<span class="ann-nrj-val"><b>{e(str(valeur))}</b> {unite}</span>' if valeur is not None else ""
    return f'<div class="ann-nrj-ligne"><div class="ann-nrj-tt"><span>{titre}</span>{val}</div><div class="ann-nrj-bar" role="img" aria-label="{e(titre)} : classe {classe}">{cases}</div></div>'

def bilan_energie(a, detail_html, mention=""):
    en = a.get("energie") or {}
    dpe, ges = en.get("dpe"), en.get("ges")
    if not dpe and not ges: return ""
    lignes = ""
    if dpe: lignes += _frise("DPE · Consommation d'énergie", dpe["classe"], dpe.get("valeur"), "kWh/m².an")
    if ges: lignes += _frise("GES · Émissions de gaz à effet de serre", ges["classe"], ges.get("valeur"), "kg CO₂/m².an")
    note = f'<p class="ann-nrj-note"><strong>{e(mention)}</strong></p>' if mention else ""
    if en.get("depenses_min") is not None and en.get("depenses_max") is not None:
        note += f'<p class="ann-nrj-note">Dépenses annuelles d’énergie estimées : <strong>entre {_fmt(en["depenses_min"])}{NB}€ et {_fmt(en["depenses_max"])}{NB}€</strong> par an.</p>'
    return (f'<section class="ann-card ann-nrj" aria-labelledby="ann-h-nrj"><h2 id="ann-h-nrj">Bilan énergétique</h2>{lignes}{note}'
            f'<details class="ann-det"><summary>Voir le diagnostic complet</summary>{detail_html}</details></section>')

def _fmt(n): return f"{n:,.0f}".replace(",", NB)


# ---------- Partenaire : abonnements du logement ----------
def partenaire_bloc():
    return (f'<aside class="ann-card ann-part" aria-labelledby="ann-h-part">'
            f'<span class="ann-part-ico">{ICO["plug"]}</span>'
            f'<div class="ann-part-txt"><span class="ann-part-tag">Lien partenaire</span><h2 id="ann-h-part">Un nouveau logement, de nouveaux abonnements ?</h2>'
            f'<p>Comparez et souscrivez en quelques minutes les meilleurs prix pour l’énergie, internet ou l’assurance habitation, avec notre partenaire Papernest. Service gratuit, sans engagement de votre part envers LOTIER Immobilier.</p></div>'
            f'<a class="btn btn-navy btn-lg ann-part-btn" href="{e(PAPERNEST)}" target="_blank" rel="sponsored noopener noreferrer">Comparer les offres <span class="sr-only"> (nouvelle fenêtre, site partenaire Papernest)</span></a>'
            f'</aside>')


# ---------- Mosaïque : vignettes latérales ----------
TXT_GAL = {"fr": dict(photo="photo {i} sur {n}", voir="Voir les {n} photos", voir1="Voir la photo {i} sur {n}", prec="Photo précédente", suiv="Photo suivante", grand="Agrandir la photo", agr="photo agrandie", biens="Photos du bien", fermer="Fermer", loc="LOCATION", vente="VENTE"),
           "en": dict(photo="photo {i} of {n}", voir="View all {n} photos", voir1="View photo {i} of {n}", prec="Previous photo", suiv="Next photo", grand="Enlarge the photo", agr="enlarged photo", biens="Photos of the property", fermer="Close", loc="TO RENT", vente="FOR SALE"),
           "es": dict(photo="foto {i} de {n}", voir="Ver las {n} fotos", voir1="Ver la foto {i} de {n}", prec="Foto anterior", suiv="Foto siguiente", grand="Ampliar la foto", agr="foto ampliada", biens="Fotos del inmueble", fermer="Cerrar", loc="EN ALQUILER", vente="EN VENTA")}
def vignettes(photos, title, p2, max_n=2, lang="fr"):
    """Deux vignettes à droite de la photo principale (photos 2 et 3) ; la dernière porte « Voir les N photos »."""
    n = len(photos)
    if n < 3: return ""
    T = TXT_GAL[lang]
    out = ""
    for k in range(1, 1 + max_n):
        dernier = k == max_n
        plus = f'<span class="ann-tile-more">{ICO["photos"]}{T["voir"].format(n=n)}</span>' if dernier and n > 3 else ""
        out += (f'<button type="button" class="ann-tile" data-gal-goto="{k}" aria-label="{T["voir1"].format(i=k + 1, n=n)}">'
                f'<img src="{p2}{photos[k]}" alt="{e(title)}, {T["photo"].format(i=k + 1, n=n)}" width="480" height="360" loading="lazy" decoding="async">{plus}</button>')
    return f'<div class="ann-tiles">{out}</div>'


# ---------- Simulation : frais de notaire + crédit (mêmes formules que la boîte à outils de Collab) ----------
def _fin():
    try: return _json.load(open(_os.path.join(_ROOT, "data", "financement.json"), encoding="utf-8"))
    except (OSError, ValueError): return {}

def options_dep():
    """Droit départemental : taux majoré voté par l'Aude, le Gard et l'Hérault en 2025, et taux des primo-accédants (la majoration ne s'applique pas à une première propriété achetée comme résidence principale)."""
    dep = _fin().get("droit_departemental", 0.05)
    return "".join(f'<option value="{v}"{" selected" if abs(dep - float(v)) < 1e-9 else ""}>{t}</option>' for v, t in (("0.05", "5 % (cas général)"), ("0.045", "4,5 % (premier achat)")))
DEP_NOTE = "Droit départemental : 5 % dans l'Aude, le Gard et l'Hérault, 4,5 % pour une première propriété achetée comme résidence principale."

def _fr(x, d=2):
    s = f"{x:.{d}f}".rstrip("0").rstrip(".") if d else f"{x:.0f}"
    return s.replace(".", ",")

def simulation_bloc(a):
    """Bloc « Estimer mon financement » d'une fiche de VENTE : frais de notaire et crédit, calculés dans la page (aucun envoi de données)."""
    prix = a.get("prix") or 0
    if a.get("type") != "vente" or prix < 1000: return ""
    f = _fin()
    apport = int(round(prix * (f.get("apport_pct", 20) / 100) / 1000.0) * 1000)
    neuf = bien_neuf(a)
    return (f'<section class="ann-card ann-sim" id="simulation" aria-labelledby="ann-h-sim" data-sim data-prix="{int(prix)}" data-debours="{int(f.get("debours", 1200))}">'
            f'<h2 id="ann-h-sim">Estimer mon financement</h2>'
            f'<p class="muted">Frais de notaire et crédit : une estimation indicative pour ce bien, modifiable à votre mesure. Rien n’est envoyé : le calcul se fait dans votre navigateur.</p>'
            f'<div class="sim-champs">'
            f'<label>Apport personnel (€)<input type="text" inputmode="numeric" data-sim-apport value="{apport}" autocomplete="off"></label>'
            f'<label><span>Durée du crédit : <output data-sim-duree-out>{int(f.get("duree_ans", 20))}</output> ans</span><input type="range" min="7" max="30" step="1" value="{int(f.get("duree_ans", 20))}" data-sim-duree></label>'
            f'<label>Taux du crédit (% par an)<input type="text" inputmode="decimal" data-sim-taux value="{_fr(f.get("taux_credit", 3.31))}" autocomplete="off"></label>'
            f'<label>Assurance emprunteur (% par an)<input type="text" inputmode="decimal" data-sim-assur value="{_fr(f.get("taux_assurance", 0.30))}" autocomplete="off"></label>'
            f'<label>Type de bien<select data-sim-neuf><option value="0">Ancien</option><option value="1"{" selected" if neuf else ""}>Neuf</option></select></label>'
            f'<label>Droit départemental<select data-sim-dep>{options_dep()}</select></label>'
            f'</div>'
            f'<div class="sim-res" aria-live="polite">'
            f'<div class="sim-col"><span class="sim-tag">Frais de notaire estimés</span><strong class="sim-big" data-sim-notaire>—</strong><span class="muted small" data-sim-notaire-pct></span>'
            f'<ul class="sim-liste"><li><span>Émoluments du notaire (TTC)</span><b data-sim-emol>—</b></li><li><span>Droits et taxes (État, département, commune)</span><b data-sim-droits>—</b></li><li><span>Sécurité immobilière et débours</span><b data-sim-autres>—</b></li></ul></div>'
            f'<div class="sim-col"><span class="sim-tag">Votre crédit</span><strong class="sim-big" data-sim-mens>—</strong><span class="muted small">par mois, assurance comprise</span>'
            f'<ul class="sim-liste"><li><span>Montant emprunté</span><b data-sim-emprunt>—</b></li><li><span>Intérêts</span><b data-sim-interets>—</b></li><li><span>Assurance</span><b data-sim-assurtot>—</b></li><li><span>Coût total du crédit</span><b data-sim-cout>—</b></li></ul></div>'
            f'</div>'
            f'<p class="sim-budget" data-sim-budget></p>'
            f'<p class="sim-mentions small muted">Estimation indicative et non contractuelle, calculée avec des paramètres par défaut ({_fr(f.get("taux_credit", 3.31))} % sur {int(f.get("duree_ans", 20))} ans, valeurs du {e(f.get("date_maj", ""))}) : elle ne constitue ni une offre de prêt ni un conseil en financement. '
            f'{e(DEP_NOTE)} Le notaire confirmera les frais. Un crédit immobilier vous engage et doit être remboursé. Vérifiez vos capacités de remboursement avant de vous engager. '
            f'Pour une offre personnalisée, contactez votre banque ou un courtier.</p>'
            f'</section>')


# ---------- Rentabilité locative : champs partagés par la boîte à outils et les fiches de vente ----------
def _params():
    f = _fin()
    return (int(f.get("duree_ans", 20)), _fr(f.get("taux_credit", 3.31)), _fr(f.get("taux_assurance", 0.30)), f.get("droit_departemental", 0.05))

def champ(lab, nom, val, mode="numeric"):
    return f'<label>{lab}<input type="text" inputmode="{mode}" data-f="{nom}" value="{val}" autocomplete="off"></label>'
def duree_champ(val=None):
    val = _params()[0] if val is None else val
    return f'<label><span>Durée du crédit : <output data-o="duree-out">{val}</output> ans</span><input type="range" min="5" max="30" step="1" value="{val}" data-f="duree"></label>'
def neuf_champ(neuf=False):
    return f'<label>Type de bien<select data-f="neuf"><option value="0">Ancien</option><option value="1"{" selected" if neuf else ""}>Neuf</option></select></label>'
def dep_champ():
    return f'<label>Droit départemental<select data-f="dep">{options_dep()}</select></label>'
def ligne(lab, nom): return f'<li><span>{lab}</span><b data-o="{nom}">—</b></li>'
def col(tag, big, sous, lignes):
    return f'<div class="sim-col"><span class="sim-tag">{tag}</span><strong class="sim-big" data-o="{big}">—</strong><span class="muted small">{sous}</span><ul class="sim-liste">{"".join(lignes)}</ul></div>'

def renta_panel(prefix, prix=150000, loyer=750, tf=900, charges=400, apport=30000, entete=True, intro=None, lab_loyer="Loyer mensuel hors charges (€)", neuf=False):
    """Champs et résultats du calculateur de rentabilité locative (calculés par js/main.js, bloc [data-o-panel="rentabilite"])."""
    _, taux, assur, _d = _params()
    intro = intro or "Pour un investissement locatif : rentabilité brute et nette avant impôts, puis effort d'épargne mensuel si vous empruntez."
    tete = f'<h2>Rentabilité locative</h2>\n        <p class="muted">{intro}</p>' if entete else ""
    return f'''{tete}
        <div class="sim-champs">{champ("Prix d'achat (€)", "prix", prix)}{champ("Travaux (€)", "travaux", "0")}{champ(lab_loyer, "loyer", loyer)}{champ("Mois sans locataire par an", "vacance", "1")}{champ("Charges non récupérables par an (€)", "charges", charges)}{champ("Taxe foncière par an (€)", "tf", tf)}{champ("Assurance propriétaire non occupant par an (€)", "pno", "150")}{champ("Frais de gestion LOTIER (% des loyers, TTC)", "gestion", "8,4", "decimal")}{neuf_champ(neuf)}{dep_champ()}</div>
        <p class="outils-note">Par défaut, le calcul retient nos frais de gestion complète : 7 % HT des loyers, soit 8,4 % TTC. LOTIER vous propose la gestion de votre bien (gestion administrative, quotidienne et financière, contentieux et travaux) : voir nos <a class="text-link" href="{prefix}nos-honoraires/">honoraires de gestion</a> ou <a class="text-link" href="{prefix}contact/">contactez-nous</a>. Mettez 0 si vous gérez vous-même.</p>
        <h3>Financement (facultatif)</h3>
        <div class="sim-champs">{champ("Apport personnel (€)", "apport", apport)}{duree_champ()}{champ("Taux du crédit (% par an)", "taux", taux, "decimal")}{champ("Assurance emprunteur (% par an)", "assur", assur, "decimal")}</div>
        <div class="sim-res" aria-live="polite">
          <div class="sim-col"><span class="sim-tag">Rentabilité nette</span><strong class="sim-big" data-o="net">—</strong><span class="muted small">avant impôts, sur l'investissement total</span>
            <ul class="sim-liste">{ligne("Rentabilité brute", "brut")}{ligne("Investissement total", "invest")}{ligne("dont frais de notaire", "frais")}{ligne("Loyers encaissés par an", "annuel")}{ligne("Dépenses par an", "depenses")}</ul></div>
          <div class="sim-col"><span class="sim-tag">Cash-flow mensuel</span><strong class="sim-big" data-o="cfmens">—</strong><span class="muted small" data-o="cf"></span>
            <ul class="sim-liste">{ligne("Mensualité du crédit", "mens")}</ul></div>
        </div>'''

def _loyers():
    try: return _json.load(open(_os.path.join(_ROOT, "data", "loyers-annonces.json"), encoding="utf-8")).get("annonces", {})
    except (OSError, ValueError): return {}

def rentabilite_bloc(a):
    """Simulateur de rentabilité en bas d'une fiche de VENTE dont le loyer est connu (data/loyers-annonces.json) : prix et loyer préremplis, modifiables."""
    prix = a.get("prix") or 0
    d = _loyers().get(a.get("id"))
    if a.get("type") != "vente" or prix < 1000 or not d: return ""
    f = _fin()
    apport = int(round(prix * (f.get("apport_pct", 20) / 100) / 1000.0) * 1000)
    nature = d.get("nature", "en place")
    phrase = {"potentiel": "Le loyer est un loyer potentiel estimé, qui n'est pas perçu aujourd'hui",
              "estimé": "Le loyer est une estimation LOTIER d'après nos locations du secteur, pas un loyer perçu",
              "carte": "Le loyer est une estimation, charges comprises, d'après la carte des loyers de l'ANIL et du ministère du Logement, pas un loyer perçu"}.get(nature, "Le loyer est celui du bail en cours")
    loyer = d["loyer_mensuel"]; loyer = int(loyer) if float(loyer).is_integer() else str(loyer).replace(".", ",")
    panneau = renta_panel("../../", prix=int(prix), loyer=loyer, tf=int(d.get("taxe_fonciere", 0)), charges=int(d.get("charges", 0)), apport=apport, entete=False, lab_loyer="Loyer mensuel (€)", neuf=bien_neuf(a))
    return (f'<section class="ann-card ann-sim" id="rentabilite" aria-labelledby="ann-h-renta" data-outils data-debours="{int(f.get("debours", 1200))}">'
            f'<h2 id="ann-h-renta">Simuler la rentabilité de ce bien</h2>'
            f'<p class="muted">Le prix de vente est celui de l’annonce. {phrase}. Modifiez ces valeurs, ainsi que les charges et le financement, pour tester votre scénario. Rien n’est envoyé : le calcul se fait dans votre navigateur.</p>'
            f'<p class="outils-note">{e(d.get("note", ""))}</p>'
            f'<div class="outils-panneau" data-o-panel="rentabilite">{panneau}</div>'
            f'<p class="sim-mentions small muted">Estimation indicative et non contractuelle, avant impôts : elle ne constitue ni un conseil en investissement ni un conseil fiscal, et ne tient pas compte des gros travaux, de la revente ni de la fiscalité. Les montants préremplis viennent de l’annonce et peuvent évoluer ; vérifiez-les avec nous avant de vous engager.</p>'
            f'</section>')
