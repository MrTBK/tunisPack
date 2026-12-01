#!/usr/bin/env python3
"""
Génère la présentation PowerPoint refondue de zéro (15 diapositives 16:9)
dans 02_Presentation/Presentation_TunisPack_Final.pptx & .pdf pour soutenance 15 min.
Design Exécutif Clair Modernisé (Navy #17365D, Blue #2878B5, Teal #168A83, Orange #D97706).
CAS FICTIF — DONNÉES SIMULÉES À DES FINS PÉDAGOGIQUES — EXERCICE 2025.
"""

import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(BASE, "04_Donnees", "Resume_metriques_reconciliees.json")
VIS_DIR = os.path.join(BASE, "05_Documentation", "Visuels_Light")
DASH_DIR = os.path.join(BASE, "03_Dashboard")
OUT_DIR = os.path.join(BASE, "02_Presentation")
OUT_PPTX = os.path.join(OUT_DIR, "Presentation_TunisPack_Final.pptx")
OUT_PDF = os.path.join(OUT_DIR, "Presentation_TunisPack_Final.pdf")

sys.path.insert(0, OUT_DIR)
from pptx_helper_light import PALETTE as P, PptxLightBuilder

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)


def fmt_int(v):
    return f"{int(round(v)):,}".replace(",", "\u00a0")


def fmt_dec(v, d=2):
    return f"{v:,.{d}f}".replace(",", "\u00a0").replace(".", ",")


def bullet(prefix, body, prefix_col=P["navy"], body_col=P["navy"]):
    return [(prefix, True, prefix_col), (body, False, body_col)]


def compile_pdf():
    subprocess.run(
        [
            "libreoffice",
            "-env:UserInstallation=file:///tmp/lo_profile",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            OUT_DIR,
            OUT_PPTX,
        ],
        check=True,
    )
    print(f"PDF Présentation généré -> {OUT_PDF}")


def main():
    ppt = PptxLightBuilder(total_slides=15)
    k = D["kpi"]
    k10 = k["KPI10_Taux_erreurs_donnees_avant_pct"]
    dt = k10["detail_types"]
    m04 = D["maintenance_par_machine"]["M04"]
    l1 = D["production_par_ligne"]["L1"]
    l2 = D["production_par_ligne"]["L2"]
    l3 = D["production_par_ligne"]["L3"]
    f04 = D["fournisseurs_perf"]["F04"]
    f07 = D["fournisseurs_perf"]["F07"]

    # =========================================================================
    # DIAPO 1 — PAGE DE GARDE ASYMÉTRIQUE
    # =========================================================================
    s1 = ppt.new_slide(
        is_cover=True,
        notes="Diapo 1 — Med Aziz Tabakh (0:45). Accueil du jury, présentation de l'équipe et rappel du caractère 100 % simulé."
    )
    s1.round_rect(0.55, 0.48, 5.25, 0.34, P["light_blue"], P["blue"], adj=50000)
    s1.textbox(0.55, 0.48, 5.25, 0.34, [([("ESEN MANOUBA · PROJET FINAL S5 · 2026–2027", True, P["navy"])], 9.0, "ctr")], valign="ctr", pad=(0.04, 0.04, 0, 0))

    s1.rect(0.55, 1.08, 0.08, 1.80, P["blue"])
    s1.textbox(
        0.78, 1.04, 7.25, 1.90,
        [
            ([("Système d'information pour le pilotage d'une entreprise industrielle", True, P["navy"])], 25.0, "l"),
            ([("Audit SI, qualité des données et reporting Power BI — Cas TunisPack Industries", False, P["teal"])], 13.0, "l"),
        ],
        pad=(0, 0.04, 0, 0), spc_aft_pt=7.0, line_spc=114
    )

    s1.card(
        0.55, 3.22, 7.45, 2.55,
        title="Équipe & périmètre académique",
        fill=P["white"], accent=P["navy"], accent_pos="left",
        paras=[
            (bullet("Cours : ", "Information and Digital Systems Management"), 10.2, "l"),
            (bullet("Encadrante : ", "Ibtihel Jlassi (ESEN Manouba)"), 10.2, "l"),
            (bullet("Groupe TunisPack : ", "Med Aziz Tabakh · Wissal Jaafer · Ikbel Matmati", P["blue"]), 10.2, "l"),
            (bullet("Chaîne technique : ", "CSV UTF-8 → Power Query (M) → Modèle étoile & DAX → Power BI"), 9.8, "l"),
            (bullet("Soutenance orale : ", "15 minutes · 3 orateurs × 5 diapositives"), 9.8, "l"),
        ],
        title_sz=11.5, spc_aft=4.5
    )

    s1.callout(
        0.55, 6.02, 7.45, 0.90,
        "CAS FICTIF — DONNÉES ENTIÈREMENT SIMULÉES (EXERCICE 2025)",
        "Jeu déterministe (graine 20250101 · devise TND) et seuils cibles pédagogiques.",
        bg=P["light_orange"], accent=P["orange"], title_col=P["amber_ink"]
    )

    s1.textbox(8.65, 0.44, 4.3, 0.34, [([("EXERCICE 2025 EN UN COUP D'ŒIL", True, P["navy"])], 10.5, "l")], pad=(0, 0, 0, 0))
    snap = [
        ("Production réalisée", f"{fmt_dec(k['KPI01_Taux_atteinte_plan_pct']['valeur'])}\u00a0%", f"{fmt_int(k['KPI01_Taux_atteinte_plan_pct']['num'])} pièces · L2 : 92,75\u00a0%", P["blue"]),
        ("Conformité qualité", f"{fmt_dec(k['KPI03b_Taux_conformite_pct']['valeur'])}\u00a0%", f"Défauts {fmt_dec(k['KPI03_Taux_non_conformite_pct']['valeur'])}\u00a0% · P03 : 3,44\u00a0%", P["teal"]),
        ("Disponibilité machines", f"{fmt_dec(k['KPI04_Disponibilite_machines_pct']['valeur'])}\u00a0%", f"M04 chute à {fmt_dec(m04['DisponibilitePct'])}\u00a0% (523,4\u00a0h)", P["orange"]),
        ("Stocks au 31/12/2025", f"{k['KPI06_Couverture_sous_seuil_pct']['nb_rupture']} ruptures", f"A02 & A15 = 0 · Rot. {fmt_dec(k['KPI07_Rotation_stock_valeur']['valeur'])}/an", P["red"]),
        ("Service OTIF achats", f"{fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])}\u00a0%", f"Cible >= 90\u00a0% · F04 : 44,7\u00a0% | F07 : 53,3\u00a0%", P["purple"]),
    ]
    for idx, (lbl, val, sub, acc) in enumerate(snap):
        sy = 0.90 + idx * 1.24
        s1.round_rect(8.65, sy, 4.25, 1.08, P["white"], P["border"], adj=3000)
        s1.rect(8.65, sy + 0.06, 0.075, 0.96, acc)
        s1.textbox(8.85, sy + 0.08, 3.85, 0.24, [([(lbl, True, P["gray"])], 9.0, "l")], pad=(0, 0, 0, 0))
        s1.textbox(8.85, sy + 0.34, 3.85, 0.36, [([(val, True, acc)], 18.0, "l")], pad=(0, 0, 0, 0), line_spc=100)
        s1.textbox(8.85, sy + 0.74, 3.95, 0.24, [([(sub, False, P["gray"])], 8.4, "l")], pad=(0, 0, 0, 0))

    # =========================================================================
    # DIAPO 2 — PRÉSENTATION DE TUNISPACK INDUSTRIES
    # =========================================================================
    s2 = ppt.new_slide(
        section="01 · CONTEXTE",
        title="Présentation de TunisPack Industries",
        subtitle="PME fictive de plasturgie (Ben Arous, ~80 salariés) structurée autour de 5 services opérationnels",
        speaker="Med Aziz Tabakh", active_phase="01",
        notes="Diapo 2 — Med Aziz Tabakh (1:00). Cadrage organisationnel et périmètre industriel fictif."
    )
    s2.image(0.45, 1.26, 12.43, 2.50, os.path.join(VIS_DIR, "01_Organigramme_TunisPack.png"), frame=True)

    bento2 = [
        ("Outil industriel", P["navy"], "3 lignes · 8 mach.", P["light_blue"], P["navy"], [
            (bullet("L1 Extrusion : ", "M01–M03 (barquettes, pots)"), 9.6, "l"),
            (bullet("L2 Inj./Souffl. : ", "M04–M06 (bouteilles, flacons)"), 9.6, "l"),
            (bullet("L3 Bouchonnerie : ", "M07–M08 (bouchons PEHD)"), 9.6, "l"),
            (bullet("Capacité : ", "31\u00a0744\u00a0h planifiées (250\u00a0j)"), 9.6, "l"),
        ]),
        ("Portefeuille & Unité", P["blue"], "6 produits finis", P["light_blue"], P["blue"], [
            (bullet("Références : ", "P01 à P06 (PET, HDPE, PP, PS)"), 9.6, "l"),
            (bullet("Unité homogène : ", "« pièce » en Prod. & Qualité"), 9.6, "l"),
            (bullet("Contrôles lots : ", "~50\u00a0% des OF échantillonnés"), 9.6, "l"),
            (bullet("Exercice : ", "01/01 au 31/12/2025 (TND)"), 9.6, "l"),
        ]),
        ("Chaîne amont", P["teal"], "15 art. · 10 fourn.", P["light_teal"], P["teal"], [
            (bullet("Articles stock : ", "6 résines, 4 additifs, 5 conso."), 9.6, "l"),
            (bullet("Unités mixtes : ", "kg, litre, pièce, rouleau"), 9.6, "l"),
            (bullet("Valorisation : ", "suivi comptable homogène en TND"), 9.6, "l"),
            (bullet("Fournisseurs : ", "F01–F10 (délais 5 à 10\u00a0j)"), 9.6, "l"),
        ]),
    ]
    bw3 = 4.00
    gap3 = 0.215
    for i, (t, acc, pill, pbg, pfg, ps) in enumerate(bento2):
        s2.card(0.45 + i * (bw3 + gap3), 3.94, bw3, 2.15, title=t, accent=acc, accent_pos="top", pill=pill, pill_bg=pbg, pill_fg=pfg, fill=P["white"], paras=ps, title_sz=11.0, spc_aft=3.5)

    # Bandeau 5 services en bas
    s2.round_rect(0.45, 6.24, 12.43, 0.64, P["surface"], P["border"], adj=2000)
    s2.textbox(0.60, 6.32, 2.05, 0.48, [([("5 SERVICES AUDITÉS", True, P["navy"])], 9.2, "l")], valign="ctr", pad=(0, 0, 0, 0))
    srv_pills = [("1. Production", P["navy"]), ("2. Qualité", P["blue"]), ("3. Maintenance", P["orange"]), ("4. Stocks", P["teal"]), ("5. Achats", P["purple"])]
    for idx_s, (slbl, scol) in enumerate(srv_pills):
        sx = 2.75 + idx_s * 2.00
        s2.round_rect(sx, 6.34, 1.88, 0.44, P["white"], scol, adj=50000, line_w_pt=1.0)
        s2.textbox(sx, 6.34, 1.88, 0.44, [([(slbl, True, scol)], 9.0, "ctr")], valign="ctr", pad=(0, 0, 0, 0))

    # =========================================================================
    # DIAPO 3 — CONTEXTE ET PROBLÉMATIQUE
    # =========================================================================
    s3 = ppt.new_slide(
        section="01 · PROBLÉMATIQUE",
        title="Contexte et problématique de pilotage",
        subtitle="Passer de cinq tableurs isolés à une lecture transversale reliant atelier, maintenance et achats",
        speaker="Med Aziz Tabakh", active_phase="01",
        notes="Diapo 3 — Med Aziz Tabakh (1:00). Enjeux du pilotage et formulation exacte de la problématique."
    )
    s3.card(
        0.45, 1.30, 5.75, 2.25,
        title="Constat initial : 5 silos bureautiques",
        accent=P["red"], accent_pos="left", fill=P["light_red"], title_col=P["red"],
        paras=[
            (bullet("• Fragmentation : ", "5 fichiers Excel/CSV indépendants consolidés à la main."), 10.0, "l"),
            (bullet("• Shadow IT & ressaisies : ", "tableurs locaux parallèles et formats incohérents."), 10.0, "l"),
            (bullet("• Angle mort décisionnel : ", "impossible de relier pannes, rebuts et ruptures."), 10.0, "l"),
        ],
        spc_aft=4.5
    )
    s3.card(
        6.45, 1.30, 6.43, 2.25,
        title="Problématique centrale du projet",
        accent=P["navy"], accent_pos="left", fill=P["light_blue"], title_col=P["navy"],
        paras=[
            ([("« Comment un système de pilotage décisionnel fondé sur des données cohérentes peut-il aider TunisPack Industries à suivre sa production, la qualité, la disponibilité des machines, les stocks et la fiabilité des fournisseurs, à repérer les écarts opérationnels et à prioriser des actions d'amélioration ? »", False, P["navy"])], 10.6, "l"),
        ],
        spc_aft=3.0, line_spc=120
    )

    s3.textbox(0.45, 3.74, 12.4, 0.30, [([("SIX DÉCISIONS MANAGÉRIALES CONCRÈTES À SOUTENIR", True, P["navy"])], 10.0, "l")], pad=(0, 0, 0, 0))
    decisions = [
        ("1", "Rééquilibrer la charge", "Comparer réalisation et productivité inter-lignes (L1, L2, L3).", P["navy"]),
        ("2", "Cibler le préventif", "Isoler les machines critiques concentrant arrêts et MTTR.", P["blue"]),
        ("3", "Réduire les rebuts", "Standardiser les réglages moules sur les causes Pareto.", P["teal"]),
        ("4", "Sécuriser les stocks", "Ajuster seuils de sécurité et réduire les surstocks BFR.", P["orange"]),
        ("5", "Piloter les fournisseurs", "Réallouer les volumes selon le taux OTIF réel.", P["purple"]),
        ("6", "Fiabiliser à la source", "Verrouiller les saisies Excel et règles Power Query.", P["navy"]),
    ]
    dw, dh = 4.00, 1.28
    for idx, (num, d_title, d_desc, col) in enumerate(decisions):
        col_i, row_i = idx % 3, idx // 3
        dx = 0.45 + col_i * (dw + 0.215)
        dy = 4.14 + row_i * (dh + 0.18)
        s3.round_rect(dx, dy, dw, dh, P["white"], P["border"], adj=2800)
        s3.circle_badge(dx + 0.15, dy + 0.18, 0.36, col, num, "FFFFFF", 10.5)
        s3.textbox(
            dx + 0.60, dy + 0.14, dw - 0.72, dh - 0.22,
            [([(d_title, True, P["navy"])], 10.8, "l"), ([(d_desc, False, P["gray"])], 9.2, "l")],
            pad=(0, 0, 0, 0), spc_aft_pt=2.5, line_spc=112
        )

    # =========================================================================
    # DIAPO 4 — OBJECTIFS ET ARCHITECTURE BI CIBLE
    # =========================================================================
    s4 = ppt.new_slide(
        section="01 · ARCHITECTURE",
        title="Objectifs du projet et architecture BI cible",
        subtitle="Une chaîne légère en 4 couches alignée sur le périmètre académique Power BI",
        speaker="Med Aziz Tabakh", active_phase="01",
        notes="Diapo 4 — Med Aziz Tabakh (0:50). Architecture en 4 couches et alignement méthodologique."
    )
    s4.image(0.45, 1.26, 12.43, 2.25, os.path.join(VIS_DIR, "04_Architecture_BI.png"), frame=True)

    cw4, gap4 = 2.95, 0.21
    layers = [
        ("1. Sources UTF-8", P["navy"], [
            (bullet("• 5 fichiers faits : ", "4\u00a0195 lignes brutes"), 9.4, "l"),
            (bullet("• 6 dimensions : ", "Date, Prod, Ligne, Mach, Art, Fourn."), 9.4, "l"),
            (bullet("• Calendrier : ", "31\u00a0744\u00a0h d'ouverture"), 9.4, "l"),
        ]),
        ("2. ETL Power Query (M)", P["blue"], [
            (bullet("• Standardisation : ", "trim, casse, dates ISO"), 9.4, "l"),
            (bullet("• Déduplication : ", "9 doublons supprimés"), 9.4, "l"),
            (bullet("• Quarantaine : ", "19 erreurs métier isolées"), 9.4, "l"),
        ]),
        ("3. Modèle Étoile & DAX", P["teal"], [
            (bullet("• Schéma 1:* : ", "grains distincts préservés"), 9.4, "l"),
            (bullet("• Divisions sûres : ", "DIVIDE(..., BLANK())"), 9.4, "l"),
            (bullet("• 12 KPI vérifiés : ", "unités homogènes"), 9.4, "l"),
        ]),
        ("4. Restitution 5 Pages", P["purple"], [
            (bullet("• Thème clair : ", "segments synchronisés"), 9.4, "l"),
            (bullet("• Lecture croisée : ", "alertes vs moyennes"), 9.4, "l"),
            (bullet("• Traçabilité : ", "kit M, DAX, HTML & captures"), 9.4, "l"),
        ]),
    ]
    for i, (lt, acc, lps) in enumerate(layers):
        s4.card(0.45 + i * (cw4 + gap4), 3.72, cw4, 2.18, title=lt, accent=acc, accent_pos="top", fill=P["white"], paras=lps, title_sz=10.8, spc_aft=3.5)

    s4.callout(
        0.45, 6.08, 12.43, 0.80,
        "Périmètre technique maîtrisé et reproductible",
        "Aucune infrastructure lourde ajoutée : jeu déterministe (graine 20250101), scripts Power Query M et DAX réconciliés à 100\u00a0% avec le tableau de bord.",
        bg=P["light_teal"], accent=P["teal"], title_col=P["teal"]
    )

    # =========================================================================
    # DIAPO 5 — AUDIT SI : 4 FAMILLES DE DYSFONCTIONNEMENTS (GRILLE 2×2 MODERNE)
    # =========================================================================
    s5 = ppt.new_slide(
        section="02 · AUDIT SI",
        title="Audit du SI : les 4 familles de dysfonctionnements",
        subtitle="Diagnostic selon le référentiel du cours (Chapitre 4) et conformité éthique INPDP",
        speaker="Med Aziz Tabakh", active_phase="02",
        notes="Diapo 5 — Med Aziz Tabakh (1:25). Quadrants des 4 familles de dysfonctionnements et conformité loi 2004-63."
    )
    quads = [
        ("1. SI contournés (Shadow IT)", P["orange"], P["light_orange"], "Risque élevé", P["amber_ink"], [
            (bullet("Symptôme : ", "tableurs locaux parallèles ; écarts sorties magasin vs conso."), 9.6, "l"),
            (bullet("Causes : ", "pas de formulaire unique ni source de vérité ; habitude Excel."), 9.6, "l"),
            (bullet("Impact : ", "chiffres divergents en réunion de direction."), 9.6, "l"),
        ]),
        ("2. Mauvaise intégration", P["red"], P["light_red"], "Critique", P["red"], [
            (bullet("Symptôme : ", "casses mixtes (« l2 », « p03 ») ; aucun lien Achats → Stocks."), 9.6, "l"),
            (bullet("Causes : ", "aucune clé maître partagée ; ressaisies manuelles répétées."), 9.6, "l"),
            (bullet("Impact : ", "doublons et détection tardive des ruptures A02/A15."), 9.6, "l"),
        ]),
        ("3. Complexité perçue", P["blue"], P["light_blue"], "Modéré", P["navy"], [
            (bullet("Symptôme : ", "consolidation multi-onglets lente en clôture mensuelle."), 9.6, "l"),
            (bullet("Causes : ", "formats de dates locaux et unités mixtes (kg / l / pcs / roul.)."), 9.6, "l"),
            (bullet("Impact : ", "risque d'agrégation invalide inter-articles."), 9.6, "l"),
        ]),
        ("4. Défaut d'appropriation", P["purple"], P["light_purple"], "Gouvernance", P["purple"], [
            (bullet("Symptôme : ", "champs vides (« Poste », « CauseDéfaut », « CausePanne »)."), 9.6, "l"),
            (bullet("Causes : ", "absence de contrôles de saisie et de data owner désigné."), 9.6, "l"),
            (bullet("Impact : ", "indicateurs incomplets et Pareto partiellement biaisé."), 9.6, "l"),
        ]),
    ]
    qw, qh = 6.10, 2.15
    for idx, (qt, acc, pbg, plbl, pfg, qps) in enumerate(quads):
        qx = 0.45 + (idx % 2) * (qw + 0.23)
        qy = 1.28 + (idx // 2) * (qh + 0.16)
        s5.card(qx, qy, qw, qh, title=qt, accent=acc, accent_pos="left", pill=plbl, pill_bg=pbg, pill_fg=pfg, fill=P["white"], paras=qps, title_sz=11.0, spc_aft=3.8)

    s5.callout(
        0.45, 5.88, 12.43, 0.96,
        "Conformité éthique & réglementaire — Loi organique tunisienne n° 2004-63 (INPDP)",
        "Toutes les mesures du tableau de bord restent strictement agrégées par ligne, machine ou poste (Matin / Après-midi), sans aucune notation ni surveillance nominative.",
        bg=P["light_blue"], accent=P["navy"], title_col=P["navy"]
    )

    # =========================================================================
    # DIAPO 6 — CARTOGRAPHIE DES FLUX D'INFORMATION
    # =========================================================================
    s6 = ppt.new_slide(
        section="02 · FLUX SI",
        title="Cartographie des flux d'information",
        subtitle="Six flux reliant la saisie terrain au pilotage décisionnel avec boucle corrective PDCA",
        speaker="Wissal Jaafer", active_phase="02",
        notes="Diapo 6 — Wissal Jaafer (1:00). Circulation de l'information et sas de contrôle Power Query."
    )
    s6.image(0.45, 1.28, 7.95, 5.52, os.path.join(VIS_DIR, "03_Flux_Information.png"), frame=True)

    flux_cards = [
        ("Flux F1–F2 · Saisie & Collecte", P["orange"], P["light_orange"], [
            (bullet("Terrain : ", "5 CSV quotidiens / par lot."), 9.6, "l"),
            (bullet("Risque brut : ", "doublons, casses mixtes, champs vides lors du dépôt hebdo."), 9.6, "l"),
        ]),
        ("Flux F3–F4 · Sas Power Query & Étoile", P["teal"], P["light_teal"], [
            (bullet("Contrôle M : ", "intercepte 100\u00a0% des erreurs bloquantes (28/4\u00a0195)."), 9.6, "l"),
            (bullet("Chargement : ", "4\u00a0167 faits propres vers 6 tables reliées aux 6 dimensions."), 9.6, "l"),
        ]),
        ("Flux F5–F6 · Restitution & Boucle PDCA", P["navy"], P["light_blue"], [
            (bullet("Décision : ", "5 pages thème clair avec segments synchronisés."), 9.6, "l"),
            (bullet("Rétroaction : ", "retour mensuel vers les services pour corriger à la source."), 9.6, "l"),
        ]),
    ]
    for i, (ft, acc, bg_c, fps) in enumerate(flux_cards):
        s6.card(8.62, 1.28 + i * 1.90, 4.26, 1.72, title=ft, accent=acc, accent_pos="left", fill=bg_c, paras=fps, title_sz=10.8, spc_aft=3.5)

    # =========================================================================
    # DIAPO 7 — AUDIT QUALITÉ DES DONNÉES (POWER QUERY)
    # =========================================================================
    s7 = ppt.new_slide(
        section="03 · QUALITÉ DATA",
        title="Sources de données et audit qualité (Power Query)",
        subtitle="Application de la règle 1-10-100 : zéro erreur bloquante chargée dans le modèle",
        speaker="Wissal Jaafer", active_phase="03",
        notes="Diapo 7 — Wissal Jaafer (1:15). Bilan chiffré de l'audit qualité et traçabilité."
    )
    k7_tiles = [
        ("Lignes brutes évaluées", fmt_int(k10["brutes"]), "5 tables de faits CSV", "100\u00a0% tracées", P["navy"], P["light_blue"], P["navy"]),
        ("Erreurs bloquantes", str(k10["bloquantes"]), f"{dt['doublons']} doublons · {dt['invalides_bloquantes']} métier", "Quarantaine PQ", P["red"], P["light_red"], P["red"]),
        ("Anomalies mineures", str(k10["mineures"]), f"{dt['manquantes']} vides · {dt['format_casse']} formats", "Corrigées auto", P["orange"], P["light_orange"], P["amber_ink"]),
        ("Qualité chargée", "100,00\u00a0%", f"{fmt_int(k10['nettoyees'])} lignes valides", f"Avant : {fmt_dec(k10['qualite_avant_pct'])}\u00a0%", P["teal"], P["light_teal"], P["teal"]),
    ]
    for i, (lbl, val, sub, bdg, acc, bbg, bfg) in enumerate(k7_tiles):
        s7.kpi_tile(0.45 + i * (cw4 + gap4), 1.26, cw4, 1.38, lbl, val, sub, bdg, acc, bbg, bfg, fill=P["white"])

    s7.image(0.45, 2.84, 8.15, 4.00, os.path.join(VIS_DIR, "09_Analyse_Qualite_Donnees.png"), frame=True)
    s7.card(
        8.82, 2.84, 4.06, 4.00,
        title="Règles de contrôle Power Query",
        accent=P["blue"], accent_pos="top", fill=P["white"],
        paras=[
            (bullet("1. Déduplication : ", f"{dt['doublons']} doublons exacts sur clé primaire."), 9.6, "l"),
            (bullet("2. Normalisation : ", f"{dt['format_casse']} casses/espaces et dates locales → ISO."), 9.6, "l"),
            (bullet("3. Complétude : ", f"{dt['manquantes']} champs optionnels → « Non renseigné »."), 9.6, "l"),
            (bullet("4. Quarantaine : ", f"{dt['invalides_bloquantes']} violations (rebut > fab., défaut > ctrl., durées < 0, clés orphelines).", P["red"]), 9.6, "l"),
            (bullet("Traçabilité : ", "aucune modification silencieuse de valeur métier."), 9.4, "l"),
        ],
        title_sz=11.0, spc_aft=4.5
    )

    # =========================================================================
    # DIAPO 8 — MODÈLE DIMENSIONNEL EN ÉTOILE
    # =========================================================================
    s8 = ppt.new_slide(
        section="03 · MODÉLISATION",
        title="Modèle dimensionnel en étoile",
        subtitle="6 dimensions partagées (filtre 1:*) vers 6 tables de faits à grains distincts — Zéro table plate",
        speaker="Wissal Jaafer", active_phase="03",
        notes="Diapo 8 — Wissal Jaafer (1:00). Justification du schéma en étoile et séparation des grains."
    )
    s8.image(0.45, 1.28, 8.05, 5.52, os.path.join(VIS_DIR, "06_Modele_Donnees.png"), frame=True)

    star_cards = [
        ("Grains distincts préservés", P["navy"], "Aucun produit cartésien entre OF (1\u00a0239), contrôles (615), pannes (227) et mouvements (1\u00a0657)."),
        ("DIM_DATE officielle", P["blue"], "457 jours calendaires servant d'axe temporel unique pour toutes les tendances mensuelles."),
        ("Relations 1:* unidirectionnelles", P["teal"], "Filtrage propre Dimension → Fait sans relation bidirectionnelle ni chemin ambigu."),
        ("Capacité dédiée (31\u00a0744\u00a0h)", P["orange"], "Table FAIT_OUVERTURE_MACHINE (96 lignes) assurant un dénominateur exact de disponibilité."),
    ]
    for i, (st, acc, sd) in enumerate(star_cards):
        s8.card(8.72, 1.28 + i * 1.42, 4.16, 1.24, title=st, accent=acc, accent_pos="left", fill=P["white"], paras=[([(sd, False, P["navy"])], 9.3, "l")], title_sz=10.5, spc_aft=2.0)

    # =========================================================================
    # DIAPO 9 — CATALOGUE ET VALIDATION DES KPI
    # =========================================================================
    s9 = ppt.new_slide(
        section="03 · MÉTHODOLOGIE KPI",
        title="Catalogue et validation des indicateurs (KPI)",
        subtitle="Formules DAX normalisées, divisions sécurisées via DIVIDE() et contrôle des dénominateurs",
        speaker="Wissal Jaafer", active_phase="03",
        notes="Diapo 9 — Wissal Jaafer (1:00). Rigueur des dénominateurs, exclusions et appariement anti-Goodhart."
    )
    s9.image(0.45, 1.28, 7.65, 4.38, os.path.join(VIS_DIR, "07_Catalogue_KPI.png"), frame=True)
    s9.callout(
        0.45, 5.84, 7.65, 0.96,
        "Principe d'équilibre (Chapitre 3, Partie 6)",
        "Chaque indicateur de volume/vitesse reste apparié à un indicateur qualité : Productivité ↔ Défauts ; MTTR ↔ Disponibilité.",
        bg=P["light_teal"], accent=P["teal"], title_col=P["teal"]
    )

    rules_kpi = [
        ("Production & Productivité", P["navy"], "Réal. 95,98\u00a0% · 3\u00a0029,6 pcs/h (Fabriqué ÷ Heures fonct., unité pièce)."),
        ("Qualité ≠ Rebut ligne", P["blue"], "Défauts ÷ Inspectée (2,06\u00a0% sur 615 lots) ≠ Rebut ÷ Fabriqué (2,62\u00a0%)."),
        ("MTTR correctif clôturé", P["orange"], "3,96\u00a0h sur 194 pannes clôturées (les 2 pannes en cours exclues)."),
        ("Stocks valorisés en TND", P["teal"], "Rotation 2,56 tours/an en TND — évite d'additionner kg, litres et pièces."),
        ("OTIF sur commandes échues", P["red"], "79,71\u00a0% (330/414) — exclut 12 annulées et 3 promises en janv. 2026."),
    ]
    for i, (rt, acc, rd) in enumerate(rules_kpi):
        s9.card(8.32, 1.28 + i * 1.13, 4.56, 0.99, title=rt, accent=acc, accent_pos="left", fill=P["white"], paras=[([(rd, False, P["navy"])], 9.0, "l")], title_sz=10.2, spc_aft=1.5)

    # =========================================================================
    # DIAPO 10 — TABLEAU DE BORD : SYNTHÈSE DIRECTION (PAGE 1)
    # =========================================================================
    s10 = ppt.new_slide(
        section="04 · REPORTING",
        title="Tableau de bord Power BI — Synthèse Direction",
        subtitle="Vue exécutive en thème clair : le piège des moyennes globales révélé par les alertes locales",
        speaker="Wissal Jaafer", active_phase="04",
        notes="Diapo 10 — Wissal Jaafer (0:45). Contraste entre KPI consolidés verts et alertes critiques locales."
    )
    s10.image(0.45, 1.28, 8.45, 5.52, os.path.join(DASH_DIR, "Dashboard_Page1_Synthese_Direction.png"), frame=True)
    s10.card(
        9.10, 1.28, 3.78, 5.52,
        title="Ce que révèle la Page 1",
        accent=P["navy"], accent_pos="top", fill=P["white"],
        pill="5 pages liées", pill_bg=P["light_blue"], pill_fg=P["navy"],
        paras=[
            (bullet("1. Consolidé trompeur : ", "Réal. 95,98\u00a0%, Conf. 97,94\u00a0% et Dispo 96,71\u00a0% tiennent les cibles usine."), 9.5, "l"),
            (bullet("2. Décrochage estival : ", "de juin à sept., la réalisation passe sous la cible des 95\u00a0%."), 9.5, "l"),
            (bullet("3. Alertes ciblées : ", "M04 (523,4\u00a0h) et L2 (92,75\u00a0%) ressortent immédiatement en rouge.", P["red"]), 9.5, "l"),
            (bullet("4. Chaîne amont : ", "OTIF 79,90\u00a0% / 79,71\u00a0% et 2 ruptures fin décembre (A02, A15).", P["orange"]), 9.5, "l"),
            (bullet("5. Navigation : ", "segments synchronisés (Ligne, Produit, Machine, Fournisseur)."), 9.5, "l"),
        ],
        title_sz=11.0, spc_aft=5.5
    )

    # =========================================================================
    # DIAPO 11 — RÉSULTATS PRODUCTION, QUALITÉ ET MAINTENANCE
    # =========================================================================
    s11 = ppt.new_slide(
        section="04 · RÉSULTATS ATELIER",
        title="Résultats — Production, qualité et maintenance",
        subtitle="La désagrégation isole L2 (92,75 % réal., 3,79 % rebut) et M04 (50,2 % des arrêts usine)",
        speaker="Ikbel Matmati", active_phase="04",
        notes="Diapo 11 — Ikbel Matmati (1:30). Analyse Production, Qualité (Pareto 78,9 %) et Maintenance (M04)."
    )
    s11.image(0.45, 1.26, 6.08, 3.55, os.path.join(VIS_DIR, "08a_Perf_Production.png"), frame=True)
    s11.image(6.80, 1.26, 6.08, 3.55, os.path.join(VIS_DIR, "08c_Perf_Maintenance.png"), frame=True)

    s11.card(
        0.45, 5.00, 4.00, 1.85,
        title="Production : Fracture sur L2",
        accent=P["blue"], accent_pos="left", fill=P["white"],
        paras=[
            (bullet("• L1 & L3 : ", f"{fmt_dec(l1['atteinte_pct'])}\u00a0% & {fmt_dec(l3['atteinte_pct'])}\u00a0% (> 95\u00a0%)."), 9.4, "l"),
            (bullet("• L2 : ", f"{fmt_dec(l2['atteinte_pct'])}\u00a0% et {fmt_dec(l2['productivite_pcs_h'], 0)}\u00a0pcs/h.", P["red"]), 9.4, "l"),
            (bullet("• Creux été : ", "septembre à 94,20\u00a0%."), 9.4, "l"),
        ],
        title_sz=10.5, spc_aft=3.0
    )
    s11.card(
        4.66, 5.00, 4.00, 1.85,
        title="Qualité : Pareto à 78,9 %",
        accent=P["teal"], accent_pos="left", fill=P["white"],
        paras=[
            (bullet("• Contrôle : ", "2,06\u00a0% NC (39\u00a0249 / 1,91\u00a0M\u00a0pcs)."), 9.4, "l"),
            (bullet("• Dépassements : ", "P03 (3,44\u00a0%) & P01 (3,05\u00a0%).", P["orange"]), 9.4, "l"),
            (bullet("• 3 causes : ", "bavures, épaisseur, déform. therm."), 9.4, "l"),
        ],
        title_sz=10.5, spc_aft=3.0
    )
    s11.card(
        8.87, 5.00, 4.01, 1.85,
        title="Maintenance : Goulot M04",
        accent=P["red"], accent_pos="left", fill=P["light_red"], title_col=P["red"],
        paras=[
            (bullet("• Souffleuse S1 : ", "61 pannes · 523,4\u00a0h (50,2\u00a0%)."), 9.4, "l"),
            (bullet("• Dispo & MTTR : ", f"{fmt_dec(m04['DisponibilitePct'])}\u00a0% · {fmt_dec(m04['MTTRCorrectifHeures'])}\u00a0h.", P["red"]), 9.4, "l"),
            (bullet("• Pic été & coût : ", "176,8\u00a0h juil. · 105,8\u00a0kTND."), 9.4, "l"),
        ],
        title_sz=10.5, spc_aft=3.0
    )

    # =========================================================================
    # DIAPO 12 — RÉSULTATS STOCKS ET FOURNISSEURS
    # =========================================================================
    s12 = ppt.new_slide(
        section="04 · RÉSULTATS AMONT",
        title="Résultats — Stocks et fournisseurs",
        subtitle="2 ruptures au 31/12/2025 (A02, A15) et OTIF dégradé à 79,71 % par F04 et F07",
        speaker="Ikbel Matmati", active_phase="04",
        notes="Diapo 12 — Ikbel Matmati (1:15). Retards F04/F07, ruptures A02/A15 et surstockage A04/A06."
    )
    s12.image(0.45, 1.28, 8.45, 5.52, os.path.join(DASH_DIR, "Dashboard_Page4_Stocks_Approvisionnement.png"), frame=True)

    stk_cards = [
        ("État des stocks (31/12/2025)", P["navy"], P["white"], [
            (bullet("Valeur clôture : ", "984\u00a0282\u00a0TND (moy. 629,8\u00a0kTND)."), 9.3, "l"),
            (bullet("Rotation : ", "2,56 tours/an (cible 6,0)."), 9.3, "l"),
            (bullet("Surstocks BFR : ", "A06 rPET (0,94) & A04 PS (1,36)."), 9.3, "l"),
        ]),
        ("2 Ruptures critiques (stock = 0)", P["red"], P["light_red"], [
            (bullet("A02 Résine HDPE : ", "matière directe L2 (rot. 6,72)."), 9.3, "l"),
            (bullet("A15 Joints buse : ", "pièce critique M04 (rot. 9,12)."), 9.3, "l"),
        ]),
        ("Performance fournisseurs (OTIF)", P["orange"], P["light_orange"], [
            (bullet("OTIF global : ", f"{fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])}\u00a0% sur 414 échues (cible 90\u00a0%)."), 9.3, "l"),
            (bullet("F04 Sfax Résines : ", f"{fmt_dec(f04['TauxOTIFPct'])}\u00a0% (appro. A02).", P["red"]), 9.3, "l"),
            (bullet("F07 Méd. Additifs : ", f"{fmt_dec(f07['TauxOTIFPct'])}\u00a0% (A07 & A15).", P["red"]), 9.3, "l"),
        ]),
    ]
    for i, (st, acc, bg_s, sps) in enumerate(stk_cards):
        s12.card(9.10, 1.28 + i * 1.90, 3.78, 1.72, title=st, accent=acc, accent_pos="left", fill=bg_s, paras=sps, title_sz=10.5, spc_aft=3.0)

    # =========================================================================
    # DIAPO 13 — DIAGNOSTIC CROISÉ (SANS COUPURE DE %)
    # =========================================================================
    s13 = ppt.new_slide(
        section="04 · DIAGNOSTIC CROISÉ",
        title="Synthèse des dysfonctionnements opérationnels et SI",
        subtitle="Relier fiabilité des données, disponibilité machines et continuité d'approvisionnement",
        speaker="Ikbel Matmati", active_phase="04",
        notes="Diapo 13 — Ikbel Matmati (1:00). Distinction stricte entre faits observés et hypothèses causales."
    )
    s13.card(
        0.45, 1.28, 6.05, 2.35,
        title="1. Vulnérabilité de la ligne L2 (M04 + P01/P03)",
        accent=P["red"], accent_pos="top", fill=P["white"],
        pill="Impact Atelier", pill_bg=P["light_red"], pill_fg=P["red"],
        paras=[
            (bullet("• Pic estival juin–août : ", "176,8\u00a0h d'arrêt en juillet, dispo usine à 93,31\u00a0% en août, réalisation L2 < 95\u00a0%."), 9.6, "l"),
            (bullet("• Rebuts & qualité : ", "44,3\u00a0% des rebuts viennent de L2 (3,79\u00a0%) ; P03 et P01 dépassent 2,5\u00a0%."), 9.6, "l"),
        ],
        title_sz=11.0, spc_aft=5.0
    )
    s13.card(
        6.83, 1.28, 6.05, 2.35,
        title="2. Fragilité achats → ruptures & surstocks",
        accent=P["orange"], accent_pos="top", fill=P["white"],
        pill="Impact Amont", pill_bg=P["light_orange"], pill_fg=P["amber_ink"],
        paras=[
            (bullet("• Dépendance fournisseurs : ", "F04 (44,7\u00a0% OTIF) et F07 (53,3\u00a0% OTIF) exposent A02 et A15 à la rupture."), 9.6, "l"),
            (bullet("• Déséquilibre financier : ", "pendant ces ruptures, A06 et A04 immobilisent le BFR (rot. < 1,4)."), 9.6, "l"),
        ],
        title_sz=11.0, spc_aft=5.0
    )
    s13.card(
        0.45, 3.84, 12.43, 1.65,
        title="3. Risque SI évité par Power Query & le modèle en étoile",
        accent=P["blue"], accent_pos="left", fill=P["light_blue"],
        paras=[
            (bullet("• 48 anomalies interceptées : ", "sans déduplication ni quarantaine, 28 erreurs bloquantes auraient faussé les taux de rebut, de défauts et le MTTR."), 9.8, "l"),
            (bullet("• Moyennes globales trompeuses : ", "un reporting non désagrégé aurait masqué M04, L2, F04/F07 et les ruptures A02/A15."), 9.8, "l"),
        ],
        title_sz=11.0, spc_aft=4.0
    )
    s13.callout(
        0.45, 5.72, 12.43, 1.05,
        "Prudence méthodologique : corrélation ≠ causalité",
        "La coïncidence entre l'âge de M04 (2016), la chaleur estivale et les défauts thermiques de L2 est une hypothèse forte à valider par audit mécanique terrain avant investissement.",
        bg=P["light_orange"], accent=P["orange"], title_col=P["amber_ink"]
    )

    # =========================================================================
    # DIAPO 14 — PLAN D'ACTION PRIORISÉ & ROI PÉDAGOGIQUE
    # =========================================================================
    s14 = ppt.new_slide(
        section="05 · PLAN D'ACTION",
        title="Recommandations et plan d'action priorisé",
        subtitle="Quick Wins (M1–M2) puis projets structurants (M2–M6) — Estimation financière pédagogique",
        speaker="Ikbel Matmati", active_phase="05",
        notes="Diapo 14 — Ikbel Matmati (0:45). Présentation des 5 actions, responsables et prudence sur le ROI simulé."
    )
    s14.image(0.45, 1.28, 5.20, 4.42, os.path.join(VIS_DIR, "10_Matrice_Priorisation.png"), frame=True)
    s14.table(
        5.82, 1.28, 7.06, 4.42,
        ["Prio.", "Action corrective", "Resp. / Délai", "KPI cible"],
        [
            ["P1", "Verrouiller Excel + règles PQ (R01–R08)", "BI / Services (1\u00a0m)", "Qualité = 100\u00a0%"],
            ["P1", "Stock sécu. A02/A15 + réalloc. 40\u00a0% F01/F03/F06", "Achats / Mag. (1–2\u00a0m)", "0 rupture ; OTIF >= 90\u00a0%"],
            ["P2", "Préventif mensuel M04 + kit joints A15", "Maintenance (3\u00a0m)", "Dispo >= 92\u00a0% ; MTTR <= 4\u00a0h"],
            ["P2", "Standards T°/pression moules L2 + 1ère pièce", "Qualité / L2 (2–4\u00a0m)", "Rebut <= 2,8\u00a0% ; NC <= 2,5\u00a0%"],
            ["P3", "Data owners, plafonds A04/A06 & comité PDCA", "Direction (3–6\u00a0m)", "Adoption >= 90\u00a0%"],
        ],
        col_widths=[0.62, 3.08, 1.65, 1.71],
        font_pt=8.9,
        row_highlights={0: (P["light_teal"], P["teal"]), 1: (P["light_orange"], P["amber_ink"])}
    )
    s14.callout(
        0.45, 5.90, 12.43, 0.92,
        "Estimation ROI indicative (hypothèses pédagogiques à valider par pilote réel)",
        "Investissement initial 38\u00a0500\u00a0TND + 6\u00a0000\u00a0TND/an → Gain brut estimé 65\u00a0500\u00a0TND/an (45\u00a0% arrêts M04 + rebuts L2) → Gain net 59\u00a0500\u00a0TND/an · Payback ~0,65\u00a0an · VAN 10\u00a0% +109,5\u00a0kTND.",
        bg=P["light_purple"], accent=P["purple"], title_col=P["purple"]
    )

    # =========================================================================
    # DIAPO 15 — CONCLUSION ET PERSPECTIVES
    # =========================================================================
    s15 = ppt.new_slide(
        section="05 · CONCLUSION",
        title="Conclusion et perspectives",
        subtitle="Réponse à la problématique, limites assumées et feuille de route PDCA",
        speaker="Ikbel Matmati", active_phase="05",
        notes="Diapo 15 — Ikbel Matmati (0:30). Clôture, limites transparentes et ouverture aux questions du jury."
    )
    s15.card(
        0.45, 1.28, 6.05, 2.48,
        title="Apports du système décisionnel",
        accent=P["teal"], accent_pos="left", fill=P["light_teal"], title_col=P["teal"],
        paras=[
            (bullet("• Fiabilisation : ", "4\u00a0167 faits nettoyés (100\u00a0% qualité) et dénominateurs vérifiés."), 9.8, "l"),
            (bullet("• Visibilité 5 pages : ", "lien direct Production, Qualité, Maintenance, Stocks et Achats."), 9.8, "l"),
            (bullet("• Aide à la décision : ", "ciblage précis de M04, L2, F04/F07 et A02/A15."), 9.8, "l"),
        ],
        title_sz=11.5, spc_aft=4.5
    )
    s15.card(
        6.83, 1.28, 6.05, 2.48,
        title="Limites assumées & transparence",
        accent=P["orange"], accent_pos="left", fill=P["light_orange"], title_col=P["amber_ink"],
        paras=[
            (bullet("• Simulation : ", "données, fournisseurs et coûts 100\u00a0% fictifs (graine 20250101)."), 9.8, "l"),
            (bullet("• Hypothèse achats : ", "réception unique simplifiée par ligne de commande."), 9.8, "l"),
            (bullet("• Environnement Linux : ", "scripts M, DAX, HTML et captures prêts ; .pbix à assembler sous Windows."), 9.8, "l"),
        ],
        title_sz=11.5, spc_aft=4.5
    )

    horizons = [
        ("1", "Mois 1 · Quick Wins", "Verrouiller Excel, règles PQ & stock sécurité A02/A15.", P["teal"]),
        ("2", "Mois 2–4 · Pilote M04/L2", "Préventif mensuel M04, réglages moules & réallocation OTIF.", P["blue"]),
        ("3", "Mois 3–6 · Pérennisation", "Comité mensuel PDCA conforme à la loi 2004-63 (INPDP).", P["navy"]),
    ]
    for i, (num, ht, hd, acc) in enumerate(horizons):
        hx = 0.45 + i * (bw3 + gap3)
        s15.round_rect(hx, 3.96, bw3, 1.15, P["white"], P["border"], adj=2500)
        s15.circle_badge(hx + 0.14, 4.14, 0.36, acc, num, "FFFFFF", 10.5)
        s15.textbox(
            hx + 0.58, 4.10, bw3 - 0.70, 0.92,
            [([(ht, True, P["navy"])], 10.5, "l"), ([(hd, False, P["gray"])], 9.0, "l")],
            pad=(0, 0, 0, 0), spc_aft_pt=2.5, line_spc=112
        )

    # Bannière finale Thème Clair encadrée Navy/Teal
    s15.round_rect(0.45, 5.32, 12.43, 1.48, P["light_blue"], P["navy"], adj=2500, line_w_pt=1.2)
    s15.rect(0.45, 5.32, 12.43, 0.07, P["navy"])
    s15.rect(8.50, 5.32, 4.38, 0.07, P["teal"])
    s15.textbox(
        0.65, 5.44, 12.03, 1.24,
        [
            ([("Merci pour votre attention — Questions & Discussion", True, P["navy"])], 18.0, "ctr"),
            ([("Groupe TunisPack : Med Aziz Tabakh · Wissal Jaafer · Ikbel Matmati   |   ESEN Manouba 2026–2027", False, P["teal"])], 10.8, "ctr"),
        ],
        valign="ctr", spc_aft_pt=5.0
    )

    ppt.save(OUT_PPTX)
    compile_pdf()


if __name__ == "__main__":
    main()
