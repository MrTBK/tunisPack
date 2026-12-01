#!/usr/bin/env python3
"""
Génère la présentation académique 16 diapositives (16:9) pour la soutenance (15 min)
dans output/presentation/presentation.pptx et output/presentation/presentation.pdf.
Palette strictement claire : fonds blancs/glace, accents bleu clair, texte navy.
"""

import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PPT_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(PPT_DIR, "assets")
JSON_PATH = os.path.join(BASE, "04_Donnees", "Resume_metriques_reconciliees.json")
OUT_PPTX = os.path.join(PPT_DIR, "presentation.pptx")
OUT_PDF = os.path.join(PPT_DIR, "presentation.pdf")

sys.path.insert(0, PPT_DIR)
from pptx_builder import PALETTE as P, PptxLightBuilder

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)


def fmt_int(v):
    return f"{int(round(v)):,}".replace(",", "\u00a0")


def fmt_dec(v, d=2):
    return f"{v:,.{d}f}".replace(",", "\u00a0").replace(".", ",")


def bullet(prefix, body, prefix_col=P["navy"], body_col=P["navy"]):
    return [(prefix, True, prefix_col), (body, False, body_col)]


def asset(name):
    return os.path.join(ASSET_DIR, name)


def main():
    ppt = PptxLightBuilder(total_slides=16)
    k = D["kpi"]
    k10 = k["KPI10_Taux_erreurs_donnees_avant_pct"]
    dt = k10["detail_types"]
    m04 = D["maintenance_par_machine"]["M04"]
    l1, l2, l3 = D["production_par_ligne"]["L1"], D["production_par_ligne"]["L2"], D["production_par_ligne"]["L3"]
    f04, f07 = D["fournisseurs_perf"]["F04"], D["fournisseurs_perf"]["F07"]

    # =========================================================================
    # SLIDE 1 — TITRE
    # =========================================================================
    s1 = ppt.new_slide(
        is_cover=True,
        notes="Diapo 1 (0:45) — Med Aziz Tabakh. Accueil du jury, présentation de l'équipe et du caractère 100 % synthétique des données 2025."
    )
    s1.round_rect(0.55, 0.44, 5.20, 0.34, P["pill_blue"], P["blue_mid"], adj=50000)
    s1.textbox(0.55, 0.44, 5.20, 0.34, [([("ESEN MANOUBA · PROJET ACADÉMIQUE · 2026–2027", True, P["navy"])], 9.0, "ctr")], valign="ctr", pad=(0.04, 0.04, 0, 0))

    s1.rect(0.55, 1.05, 0.08, 1.75, P["blue"])
    s1.textbox(
        0.78, 1.02, 7.25, 1.85,
        [
            ([("Système d'information pour le pilotage décisionnel d'une entreprise industrielle", True, P["navy"])], 23.5, "l"),
            ([("Cas TunisPack Industries : Audit SI, Qualité des Données et Reporting Power BI", False, P["blue"])], 12.5, "l"),
        ],
        pad=(0, 0.04, 0, 0), spc_aft_pt=7.0, line_spc=114
    )

    s1.card(
        0.55, 3.16, 7.45, 2.58,
        title="Identification académique",
        fill=P["white"], accent=P["navy"], accent_pos="left",
        paras=[
            (bullet("Module : ", "Information and Digital Systems Management"), 10.2, "l"),
            (bullet("Encadrante : ", "Mme Ibtihel Jlassi (ESEN Manouba)"), 10.2, "l"),
            (bullet("Équipe TunisPack : ", "Med Aziz Tabakh · Wissal Jaafer · Ikbel Matmati", P["blue"]), 10.2, "l"),
            (bullet("Chaîne technique : ", "CSV UTF-8 -> Power Query (M) -> Modèle Étoile & DAX -> Power BI"), 9.8, "l"),
            (bullet("Format soutenance : ", "15 minutes · 16 diapositives · 3 orateurs"), 9.8, "l"),
        ],
        title_sz=11.5, spc_aft=4.5
    )

    s1.callout(
        0.55, 5.98, 7.45, 0.92,
        "CAS FICTIF — DONNÉES SYNTHÉTIQUES DÉTERMINISTES (EXERCICE 2025)",
        "Toutes les données (01/01/2025–31/12/2025, graine 20250101, devise TND) et cibles sont pédagogiques.",
        bg=P["light_orange"], accent=P["orange"], title_col=P["amber_ink"]
    )

    s1.textbox(8.75, 0.44, 4.1, 0.34, [([("EXERCICE 2025 EN BREF", True, P["navy"])], 10.5, "l")], pad=(0, 0, 0, 0))
    snap = [
        ("Réalisation plan", f"{fmt_dec(k['KPI01_Taux_atteinte_plan_pct']['valeur'])}\u00a0%", f"{fmt_int(k['KPI01_Taux_atteinte_plan_pct']['num'])} pcs · L2 : 92,75\u00a0%", P["blue"]),
        ("Conformité lots", f"{fmt_dec(k['KPI03b_Taux_conformite_pct']['valeur'])}\u00a0%", f"Défauts {fmt_dec(k['KPI03_Taux_non_conformite_pct']['valeur'])}\u00a0% · P03 : 3,44\u00a0%", P["teal"]),
        ("Disponibilité parc", f"{fmt_dec(k['KPI04_Disponibilite_machines_pct']['valeur'])}\u00a0%", f"M04 chute à {fmt_dec(m04['DisponibilitePct'])}\u00a0% (523,4\u00a0h)", P["orange"]),
        ("Stocks au 31/12/2025", f"{k['KPI06_Couverture_sous_seuil_pct']['nb_rupture']} ruptures", f"A02 & A15 = 0 · Rot. {fmt_dec(k['KPI07_Rotation_stock_valeur']['valeur'])}/an", P["red"]),
        ("Service OTIF achats", f"{fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])}\u00a0%", f"Cible >= 90\u00a0% · F04 : 44,7\u00a0% | F07 : 53,3\u00a0%", P["navy"]),
    ]
    for idx, (lbl, val, sub, acc) in enumerate(snap):
        sy = 0.90 + idx * 1.24
        s1.round_rect(8.75, sy, 4.15, 1.08, P["white"], P["border"], adj=2400)
        s1.rect(8.75, sy + 0.06, 0.075, 0.96, acc)
        s1.textbox(8.95, sy + 0.08, 3.75, 0.24, [([(lbl, True, P["slate"])], 9.0, "l")], pad=(0, 0, 0, 0))
        s1.textbox(8.95, sy + 0.34, 3.75, 0.36, [([(val, True, acc)], 17.5, "l")], pad=(0, 0, 0, 0), line_spc=100)
        s1.textbox(8.95, sy + 0.74, 3.85, 0.24, [([(sub, False, P["slate"])], 8.3, "l")], pad=(0, 0, 0, 0))

    # =========================================================================
    # SLIDE 2 — CONTEXTE : TUNISPACK INDUSTRIES
    # =========================================================================
    s2 = ppt.new_slide(
        section="01 · CONTEXTE",
        title="Introduction et contexte : TunisPack Industries",
        subtitle="PME fictive de plasturgie (Ben Arous, ~80 salariés) structurée autour de 5 services opérationnels",
        speaker="Med Aziz Tabakh",
        notes="Diapo 2 (0:50) — Med Aziz Tabakh. Cadrage industriel et dimensionnement du parc."
    )
    s2.image(0.45, 1.26, 12.43, 2.58, asset("fig01_organigramme.png"), frame=True)

    bw3, gap3 = 4.00, 0.215
    bento2 = [
        ("Outil industriel", P["navy"], "3 lignes · 8 mach.", [
            (bullet("L1 Extrusion : ", "M01–M03 (barquettes, pots)"), 9.6, "l"),
            (bullet("L2 Inj./Souffl. : ", "M04–M06 (bouteilles, flacons)"), 9.6, "l"),
            (bullet("L3 Bouchonnerie : ", "M07–M08 (bouchons PEHD)"), 9.6, "l"),
            (bullet("Capacité : ", "31\u00a0744\u00a0h planifiées (250\u00a0j)"), 9.6, "l"),
        ]),
        ("Portefeuille produits", P["blue"], "6 produits finis", [
            (bullet("Références : ", "P01 à P06 (PET, HDPE, PP, PS)"), 9.6, "l"),
            (bullet("Unité homogène : ", "« pièce » (Prod. & Qualité)"), 9.6, "l"),
            (bullet("Contrôles lots : ", "~50\u00a0% des OF échantillonnés"), 9.6, "l"),
            (bullet("Exercice : ", "01/01 au 31/12/2025 (TND)"), 9.6, "l"),
        ]),
        ("Chaîne amont", P["teal"], "15 art. · 10 fourn.", [
            (bullet("Articles stock : ", "6 résines, 4 additifs, 5 conso."), 9.6, "l"),
            (bullet("Unités mixtes : ", "kg, litre, pièce, rouleau"), 9.6, "l"),
            (bullet("Valorisation : ", "suivi comptable homogène en TND"), 9.6, "l"),
            (bullet("Fournisseurs : ", "F01–F10 (délais 5 à 10\u00a0j)"), 9.6, "l"),
        ]),
    ]
    for i, (t, acc, pill, ps) in enumerate(bento2):
        s2.card(0.45 + i * (bw3 + gap3), 4.02, bw3, 2.15, title=t, accent=acc, accent_pos="top", pill=pill, pill_bg=P["pill_blue"], pill_fg=P["navy"], fill=P["white"], paras=ps, title_sz=11.0, spc_aft=3.5)

    s2.round_rect(0.45, 6.32, 12.43, 0.58, P["light_blue"], P["border"], adj=2000)
    s2.textbox(0.62, 6.38, 2.20, 0.46, [([("5 SERVICES AUDITÉS", True, P["navy"])], 9.2, "l")], valign="ctr", pad=(0, 0, 0, 0))
    for idx_s, slbl in enumerate(["1. Production", "2. Qualité", "3. Maintenance", "4. Stocks", "5. Achats"]):
        sx = 2.90 + idx_s * 1.98
        s2.round_rect(sx, 6.40, 1.84, 0.42, P["white"], P["blue"], adj=50000, line_w_pt=0.9)
        s2.textbox(sx, 6.40, 1.84, 0.42, [([(slbl, True, P["navy"])], 9.0, "ctr")], valign="ctr", pad=(0, 0, 0, 0))

    # =========================================================================
    # SLIDE 3 — PROBLÉMATIQUE
    # =========================================================================
    s3 = ppt.new_slide(
        section="01 · PROBLÉMATIQUE",
        title="Problématique : sortir des silos bureautiques",
        subtitle="Les tableurs isolés empêchent de relier pannes machines, dérives qualité et ruptures de stock",
        speaker="Med Aziz Tabakh",
        notes="Diapo 3 (0:55) — Med Aziz Tabakh. Formulation exacte de la problématique et des 6 décisions à éclairer."
    )
    s3.card(
        0.45, 1.28, 5.75, 2.24,
        title="Constat initial : 5 fichiers isolés",
        accent=P["red"], accent_pos="left", fill=P["light_red"], title_col=P["red"],
        paras=[
            (bullet("• Shadow IT : ", "classeurs locaux parallèles sans source de vérité."), 10.0, "l"),
            (bullet("• Mauvaise intégration : ", "casses mixtes (« l2 », « p03 ») et doublons."), 10.0, "l"),
            (bullet("• Angle mort : ", "aucun lien entre pannes M04, rebuts L2 et ruptures."), 10.0, "l"),
        ],
        spc_aft=4.5
    )
    s3.card(
        6.45, 1.28, 6.43, 2.24,
        title="Problématique centrale du projet",
        accent=P["blue"], accent_pos="left", fill=P["light_blue"], title_col=P["navy"],
        paras=[
            ([("« Comment un système de pilotage décisionnel fondé sur des données cohérentes peut-il aider TunisPack Industries à suivre sa production, la qualité, la disponibilité des machines, les stocks et la fiabilité des fournisseurs, à repérer les écarts opérationnels et à prioriser des actions d'amélioration ? »", False, P["navy"])], 10.4, "l"),
        ],
        spc_aft=3.0, line_spc=120
    )

    s3.textbox(0.45, 3.72, 12.4, 0.30, [([("SIX DÉCISIONS MANAGÉRIALES À ÉCLAIRER", True, P["navy"])], 10.0, "l")], pad=(0, 0, 0, 0))
    decisions = [
        ("1", "Rééquilibrer la charge", "Comparer réalisation et productivité inter-lignes (L1, L2, L3).", P["navy"]),
        ("2", "Cibler le préventif", "Isoler les machines critiques concentrant arrêts et MTTR.", P["blue"]),
        ("3", "Réduire les rebuts", "Standardiser les réglages moules sur les causes Pareto.", P["teal"]),
        ("4", "Sécuriser les stocks", "Ajuster seuils de sécurité et réduire les surstocks BFR.", P["orange"]),
        ("5", "Piloter les fournisseurs", "Réallouer les volumes selon le taux OTIF réel.", P["blue_mid"]),
        ("6", "Fiabiliser à la source", "Verrouiller les saisies Excel et règles Power Query.", P["navy"]),
    ]
    dw, dh = 4.00, 1.28
    for idx, (num, d_title, d_desc, col) in enumerate(decisions):
        col_i, row_i = idx % 3, idx // 3
        dx = 0.45 + col_i * (dw + 0.215)
        dy = 4.12 + row_i * (dh + 0.18)
        s3.round_rect(dx, dy, dw, dh, P["white"], P["border"], adj=2400)
        s3.circle_badge(dx + 0.15, dy + 0.18, 0.36, col, num, "FFFFFF", 10.5)
        s3.textbox(dx + 0.60, dy + 0.14, dw - 0.72, dh - 0.22, [([(d_title, True, P["navy"])], 10.6, "l"), ([(d_desc, False, P["slate"])], 9.2, "l")], pad=(0, 0, 0, 0), spc_aft_pt=2.5, line_spc=112)

    # =========================================================================
    # SLIDE 4 — OBJECTIFS
    # =========================================================================
    s4 = ppt.new_slide(
        section="01 · OBJECTIFS",
        title="Objectif général et objectifs spécifiques",
        subtitle="Une démarche académique complète de Business Intelligence industrielle sans sur-ingénierie",
        speaker="Med Aziz Tabakh",
        notes="Diapo 4 (0:45) — Med Aziz Tabakh. Alignement entre objectif général, 4 objectifs spécifiques et périmètre Power BI."
    )
    s4.callout(
        0.45, 1.28, 12.43, 1.05,
        "Objectif général du projet",
        "Concevoir, documenter et démontrer une chaîne BI reproductible transformant des journaux multi-services simulés en 12 KPI normalisés et en un tableau de bord à 5 pages orienté action PDCA.",
        bg=P["light_blue"], accent=P["blue"], title_col=P["navy"]
    )
    objs = [
        ("O1 · Audit SI & Conformité", P["navy"], "Cartographier les 7 acteurs, les 6 flux F1–F6 et les 4 familles de dysfonctionnements en respectant la loi organique 2004-63 (INPDP)."),
        ("O2 · Qualité Data (ETL)", P["blue"], "Construire un jeu déterministe (graine 20250101) et automatiser le nettoyage + quarantaine sous Power Query (M)."),
        ("O3 · Modèle Étoile & DAX", P["teal"], "Séparer les 6 grains de faits autour de 6 dimensions partagées et coder 12 KPI équilibrés protégés par DIVIDE()."),
        ("O4 · Restitution & PDCA", P["orange"], "Concevoir 5 pages en thème clair dépassant le biais des moyennes globales pour prioriser un plan d'action mesurable."),
    ]
    cw2, ch2 = 6.10, 2.02
    for idx, (ot, acc, od) in enumerate(objs):
        ox = 0.45 + (idx % 2) * (cw2 + 0.23)
        oy = 2.54 + (idx // 2) * (ch2 + 0.20)
        s4.card(ox, oy, cw2, ch2, title=ot, accent=acc, accent_pos="left", fill=P["white"], paras=[([(od, False, P["navy"])], 10.2, "l")], title_sz=12.0, spc_aft=3.0, line_spc=118)

    # =========================================================================
    # SLIDE 5 — SOLUTION PROPOSÉE : ARCHITECTURE 4 COUCHES
    # =========================================================================
    s5 = ppt.new_slide(
        section="02 · SOLUTION",
        title="Solution proposée : architecture BI en 4 couches",
        subtitle="Découplage strict entre extraction CSV UTF-8, staging Power Query (M), modèle étoile et restitution",
        speaker="Med Aziz Tabakh",
        notes="Diapo 5 (0:45) — Med Aziz Tabakh. Architecture légère 4 couches conforme au périmètre Power BI."
    )
    s5.image(0.45, 1.28, 12.43, 2.30, asset("fig05_architecture_bi.png"), frame=True)

    cw4, gap4 = 2.95, 0.21
    layers = [
        ("1. Sources UTF-8", P["navy"], [
            (bullet("• 5 faits : ", "4\u00a0195 lignes brutes"), 9.3, "l"),
            (bullet("• 6 dimensions : ", "Date, Prod, Ligne, Mach, Art, Fourn."), 9.3, "l"),
            (bullet("• Calendrier : ", "31\u00a0744\u00a0h d'ouverture"), 9.3, "l"),
        ]),
        ("2. Staging & ETL (M)", P["blue"], [
            (bullet("• Load off : ", "5 requêtes stg_*"), 9.3, "l"),
            (bullet("• Déduplication : ", "9 doublons exclus"), 9.3, "l"),
            (bullet("• Quarantaine : ", "19 erreurs métier isolées"), 9.3, "l"),
        ]),
        ("3. Modèle Étoile & DAX", P["teal"], [
            (bullet("• Relations 1:* : ", "6 grains séparés"), 9.3, "l"),
            (bullet("• Divisions sûres : ", "DIVIDE(..., BLANK())"), 9.3, "l"),
            (bullet("• 12 KPI : ", "unités homogènes"), 9.3, "l"),
        ]),
        ("4. Restitution 5 Pages", P["blue_mid"], [
            (bullet("• Thème clair : ", "segments synchronisés"), 9.3, "l"),
            (bullet("• Diagnostic : ", "alertes locales vs moyennes"), 9.3, "l"),
            (bullet("• Livrables : ", "M, DAX, HTML & captures"), 9.3, "l"),
        ]),
    ]
    for i, (lt, acc, lps) in enumerate(layers):
        s5.card(0.45 + i * (cw4 + gap4), 3.76, cw4, 2.15, title=lt, accent=acc, accent_pos="top", fill=P["white"], paras=lps, title_sz=10.8, spc_aft=3.5)

    s5.callout(
        0.45, 6.08, 12.43, 0.80,
        "Périmètre maîtrisé : aucun serveur SQL externe ni sur-architecture",
        "Chaîne 100 % native Power BI prête à assembler sous Windows Desktop (Guide_Installation.pdf) et validée par scripts Python / maquette HTML sous Linux.",
        bg=P["light_blue"], accent=P["blue"], title_col=P["navy"]
    )

    # =========================================================================
    # SLIDE 6 — BESOINS, AUDIT SI ET CAS D'UTILISATION UML
    # =========================================================================
    s6 = ppt.new_slide(
        section="02 · ANALYSE & UML",
        title="Besoins, audit SI et cas d'utilisation UML",
        subtitle="7 acteurs, 4 familles de dysfonctionnements corrigées et respect de la loi organique 2004-63",
        speaker="Med Aziz Tabakh",
        notes="Diapo 6 (1:00) — Med Aziz Tabakh. Passage aux exigences et cas d'utilisation UML puis transition vers Wissal."
    )
    s6.image(0.45, 1.28, 7.95, 4.45, asset("fig03_use_cases.png"), frame=True)
    s6.card(
        8.60, 1.28, 4.28, 4.45,
        title="4 Dysfonctionnements & Exigences",
        accent=P["navy"], accent_pos="top", fill=P["white"],
        paras=[
            (bullet("1. Shadow IT : ", "tableurs parallèles -> source CSV unique."), 9.4, "l"),
            (bullet("2. Intégration : ", "casses mixtes -> clés trim/upper."), 9.4, "l"),
            (bullet("3. Complexité : ", "unités kg/l/pcs -> rotation en TND."), 9.4, "l"),
            (bullet("4. Appropriation : ", "champs vides -> data owners."), 9.4, "l"),
            (bullet("Exigences : ", "EF1–EF5 (ingestion, PQ, DAX, 5 pages) & ENF1–ENF4 (reproductibilité, thème clair)."), 9.3, "l"),
        ],
        title_sz=10.8, spc_aft=4.2
    )
    s6.callout(
        0.45, 5.90, 12.43, 0.94,
        "Conformité éthique & réglementaire — Loi organique tunisienne n° 2004-63 (INPDP)",
        "Aucune donnée nominative d'opérateur, contrôleur ou technicien n'est collectée : tous les KPI restent agrégés par ligne (L1–L3), machine (M01–M08) ou poste.",
        bg=P["light_blue"], accent=P["navy"], title_col=P["navy"]
    )

    # =========================================================================
    # SLIDE 7 — FLUX D'INFORMATION (F1–F6)
    # =========================================================================
    s7 = ppt.new_slide(
        section="03 · FLUX SI",
        title="Cartographie des 6 flux d'information et boucle PDCA",
        subtitle="De la saisie terrain hebdomadaire au sas Power Query puis au comité de rétroaction corrective",
        speaker="Wissal Jaafer",
        notes="Diapo 7 (1:00) — Wissal Jaafer. Explication des flux F1 à F6 et du rôle de verrouillage du sas F3."
    )
    s7.image(0.45, 1.28, 12.43, 3.60, asset("fig04_flux_information.png"), frame=True)

    flux3 = [
        ("F1–F2 · Saisie & Collecte", P["orange"], P["light_orange"], "5 CSV quotidiens déposés en dossier partagé (risque : doublons, casses mixtes, champs vides)."),
        ("F3–F4 · Sas PQ & Modèle Étoile", P["blue"], P["light_blue"], "Power Query intercepte 28 bloquantes (0 % résiduel) et charge 4 167 lignes dans 6 tables de faits."),
        ("F5–F6 · Restitution & Boucle PDCA", P["teal"], P["light_teal"], "Le tableau de bord 5 pages alimente le comité mensuel qui verrouille les saisies à la source."),
    ]
    for i, (ft, acc, bg_c, fd) in enumerate(flux3):
        s7.card(0.45 + i * (bw3 + gap3), 5.06, bw3, 1.80, title=ft, accent=acc, accent_pos="left", fill=bg_c, paras=[([(fd, False, P["navy"])], 9.6, "l")], title_sz=10.8, spc_aft=2.5)

    # =========================================================================
    # SLIDE 8 — AUDIT QUALITÉ DES DONNÉES & PIPELINE POWER QUERY
    # =========================================================================
    s8 = ppt.new_slide(
        section="03 · QUALITÉ DATA",
        title="Audit qualité des données et pipeline Power Query (M)",
        subtitle="Règle 1-10-100 : zéro erreur bloquante chargée dans le modèle grâce à la mise en quarantaine",
        speaker="Wissal Jaafer",
        notes="Diapo 8 (1:05) — Wissal Jaafer. Bilan chiffré de l'audit qualité (4 195 -> 4 167) et traçabilité."
    )
    k8_tiles = [
        ("Lignes brutes évaluées", fmt_int(k10["brutes"]), "5 tables de faits CSV", "100\u00a0% tracées", P["navy"], P["pill_blue"], P["navy"]),
        ("Erreurs bloquantes", str(k10["bloquantes"]), f"{dt['doublons']} doublons · {dt['invalides_bloquantes']} métier", "Quarantaine PQ", P["red"], P["light_red"], P["red"]),
        ("Anomalies mineures", str(k10["mineures"]), f"{dt['manquantes']} vides · {dt['format_casse']} formats", "Corrigées auto", P["orange"], P["light_orange"], P["amber_ink"]),
        ("Qualité chargée", "100,00\u00a0%", f"{fmt_int(k10['nettoyees'])} lignes valides", f"Avant : {fmt_dec(k10['qualite_avant_pct'])}\u00a0%", P["teal"], P["light_teal"], P["teal"]),
    ]
    for i, (lbl, val, sub, bdg, acc, bbg, bfg) in enumerate(k8_tiles):
        s8.kpi_tile(0.45 + i * (cw4 + gap4), 1.26, cw4, 1.35, lbl, val, sub, bdg, acc, bbg, bfg, fill=P["white"])

    s8.image(0.45, 2.78, 12.43, 1.28, asset("fig08_etl_pipeline.png"), frame=True)
    s8.image(0.45, 4.18, 8.20, 2.75, asset("fig09_qualite_donnees.png"), frame=True)
    s8.card(
        8.85, 4.18, 4.03, 2.75,
        title="Règles vérifiées sans altération métier",
        accent=P["blue"], accent_pos="top", fill=P["white"],
        paras=[
            (bullet("• Déduplication : ", "Table.Distinct sur PK (9 doublons)."), 9.3, "l"),
            (bullet("• Normalisation : ", "trim, upper, dates ISO (15)."), 9.3, "l"),
            (bullet("• Complétude : ", "5 vides -> « Non renseigné »."), 9.3, "l"),
            (bullet("• Quarantaine : ", "19 violations (rebut > fab., durées < 0, orphelins)."), 9.3, "l"),
        ],
        title_sz=10.6, spc_aft=3.8
    )

    # =========================================================================
    # SLIDE 9 — MODÈLE DIMENSIONNEL EN ÉTOILE
    # =========================================================================
    s9 = ppt.new_slide(
        section="03 · CONCEPTION",
        title="Modèle dimensionnel en étoile / flocon maîtrisé",
        subtitle="6 dimensions partagées (filtre 1:*) vers 6 tables de faits à grains distincts — Zéro table plate",
        speaker="Wissal Jaafer",
        notes="Diapo 9 (1:00) — Wissal Jaafer. Séparation stricte des grains et relations 1:* unidirectionnelles."
    )
    s9.image(0.45, 1.28, 8.15, 5.56, asset("fig06_modele_etoile.png"), frame=True)
    star_cards = [
        ("6 grains atomiques préservés", P["navy"], "Aucun produit cartésien entre OF (1\u00a0239), contrôles (615), pannes (227) et mouvements (1\u00a0657)."),
        ("DIM_DATE table officielle", P["blue"], "457 jours calendaires (01/11/2024–31/01/2026) servant d'axe temporel unique."),
        ("Filtres 1:* unidirectionnels", P["teal"], "Filtrage Dimension -> Fait sans ambiguïté ; DIM_LIGNE -> DIM_MACHINE filtre uniquement Maintenance & Ouverture."),
        ("Capacité machine dédiée", P["orange"], "FAIT_OUVERTURE_MACHINE (96 lignes = 31\u00a0744\u00a0h) garantit un dénominateur exact de disponibilité."),
    ]
    for i, (st, acc, sd) in enumerate(star_cards):
        s9.card(8.80, 1.28 + i * 1.43, 4.08, 1.26, title=st, accent=acc, accent_pos="left", fill=P["white"], paras=[([(sd, False, P["navy"])], 9.2, "l")], title_sz=10.4, spc_aft=2.0)

    # =========================================================================
    # SLIDE 10 — TECHNOLOGIES & CATALOGUE KPI DAX
    # =========================================================================
    s10 = ppt.new_slide(
        section="03 · TECHNOLOGIES",
        title="Technologies retenues et normalisation DAX des KPI",
        subtitle="Choix techniques justifiés, divisions protégées via DIVIDE() et principe d'équilibre anti-Goodhart",
        speaker="Wissal Jaafer",
        notes="Diapo 10 (0:55) — Wissal Jaafer. Justification de la pile technique et rigueur des formules DAX."
    )
    s10.table(
        0.45, 1.26, 7.55, 2.86,
        ["Couche", "Technologie", "Justification & règle clé"],
        [
            ["Sources", "CSV UTF-8", "Universel, code page 65001, versionnable sous Git"],
            ["ETL", "Power Query (M)", "Staging Load off, étapes traçables, zéro serveur tiers"],
            ["Modèle", "Étoile / Flocon 1:*", "6 grains séparés, zéro filtre bidirectionnel"],
            ["Calculs", "DAX (DIVIDE)", "Renvoie BLANK() si dénominateur nul ; unités homogènes"],
            ["Validation", "Python 3 & HTML", "Graine 20250101, JSON réconcilié et aperçu Linux"],
        ],
        col_widths=[1.35, 1.95, 4.25], font_pt=8.7
    )
    s10.card(
        8.20, 1.26, 4.68, 2.86,
        title="Équilibre (anti-Goodhart) & Exclusions",
        accent=P["blue"], accent_pos="left", fill=P["light_blue"],
        paras=[
            (bullet("• Appariement : ", "Productivité <-> Défauts ; MTTR <-> Disponibilité ; Rotation TND <-> Ruptures."), 9.2, "l"),
            (bullet("• MTTR (3,96 h) : ", "194 clôturées (2 en cours exclues)."), 9.2, "l"),
            (bullet("• OTIF (79,71 %) : ", "414 échues (12 annulées et 3 prom. janv. 2026 exclues)."), 9.2, "l"),
        ],
        title_sz=10.6, spc_aft=3.8
    )
    s10.image(0.45, 4.28, 12.43, 2.64, asset("fig10_catalogue_kpi.png"), frame=True)

    # =========================================================================
    # SLIDE 11 — IMPLÉMENTATION : TABLEAU DE BORD (PAGE 1)
    # =========================================================================
    s11 = ppt.new_slide(
        section="04 · IMPLÉMENTATION",
        title="Implémentation : Page 1 — Synthèse Direction",
        subtitle="Une vue exécutive en thème clair qui oppose les moyennes globales aux alertes locales critiques",
        speaker="Wissal Jaafer",
        notes="Diapo 11 (1:00) — Wissal Jaafer. Démonstration du piège des moyennes globales puis passage à Ikbel."
    )
    s11.image(0.45, 1.28, 8.45, 5.56, asset("Dashboard_Page1_Synthese_Direction.png"), frame=True)
    s11.card(
        9.10, 1.28, 3.78, 5.56,
        title="Apports de la Page 1",
        accent=P["blue"], accent_pos="top", fill=P["white"],
        pill="5 pages liées", pill_bg=P["pill_blue"], pill_fg=P["navy"],
        paras=[
            (bullet("1. Moyennes trompeuses : ", "Réal. 95,98\u00a0%, Conf. 97,94\u00a0% et Dispo 96,71\u00a0% semblent conformes."), 9.4, "l"),
            (bullet("2. Décrochage estival : ", "de juin à sept., la réalisation passe sous les 95\u00a0%."), 9.4, "l"),
            (bullet("3. Alertes immédiates : ", "M04 (523,4\u00a0h) et L2 (92,75\u00a0%) isolées à droite.", P["red"]), 9.4, "l"),
            (bullet("4. Chaîne amont : ", "OTIF 79,71\u00a0% et 2 ruptures fin décembre (A02, A15).", P["orange"]), 9.4, "l"),
            (bullet("5. Filtrage croisé : ", "5 segments synchronisés (Ligne, Produit, Machine, Fourn.)."), 9.4, "l"),
        ],
        title_sz=11.0, spc_aft=5.0
    )

    # =========================================================================
    # SLIDE 12 — RÉSULTATS PRODUCTION & QUALITÉ (PAGE 2)
    # =========================================================================
    s12 = ppt.new_slide(
        section="05 · RÉSULTATS",
        title="Résultats — Production et Qualité (Page 2)",
        subtitle="La désagrégation révèle la fracture de L2 (92,75 % réal., 3,79 % rebut) et 3 causes à 78,9 % des défauts",
        speaker="Ikbel Matmati",
        notes="Diapo 12 (1:05) — Ikbel Matmati. Analyse Production (L1/L3 vs L2) et Pareto Qualité (78,9 %)."
    )
    s12.image(0.45, 1.28, 8.45, 5.56, asset("Dashboard_Page2_Production_Qualite.png"), frame=True)
    pq_cards = [
        ("Production : 27,70 M pièces", P["blue"], P["white"], [
            (bullet("• L1 & L3 : ", f"{fmt_dec(l1['atteinte_pct'])}\u00a0% & {fmt_dec(l3['atteinte_pct'])}\u00a0% (> 95\u00a0%)."), 9.3, "l"),
            (bullet("• L2 décroche : ", f"{fmt_dec(l2['atteinte_pct'])}\u00a0% · {fmt_dec(l2['productivite_pcs_h'], 0)}\u00a0pcs/h.", P["red"]), 9.3, "l"),
            (bullet("• Creux été : ", "4 mois < 95\u00a0% (94,20\u00a0% sept.)."), 9.3, "l"),
        ]),
        ("Rebuts vs Contrôle lots", P["teal"], P["white"], [
            (bullet("• Rebut atelier : ", "726\u00a0040 pcs (2,62\u00a0% ; L2 3,79\u00a0%)."), 9.3, "l"),
            (bullet("• Contrôle : ", "2,06\u00a0% NC (39\u00a0249 / 1,91\u00a0M pcs)."), 9.3, "l"),
            (bullet("• Dépassements : ", "P03 (3,44\u00a0%) & P01 (3,05\u00a0%).", P["orange"]), 9.3, "l"),
        ]),
        ("Pareto : 78,9 % sur 3 causes", P["navy"], P["light_blue"], [
            (bullet("1. Bavure moulage : ", "37,4 % (14 690 pcs)."), 9.3, "l"),
            (bullet("2. Épaisseur irrég. : ", "26,7 % (10 464 pcs)."), 9.3, "l"),
            (bullet("3. Déform. therm. : ", "14,8 % (5 819 pcs)."), 9.3, "l"),
        ]),
    ]
    for i, (ct, acc, bg_c, cps) in enumerate(pq_cards):
        s12.card(9.10, 1.28 + i * 1.90, 3.78, 1.74, title=ct, accent=acc, accent_pos="left", fill=bg_c, paras=cps, title_sz=10.5, spc_aft=3.0)

    # =========================================================================
    # SLIDE 13 — RÉSULTATS MAINTENANCE & MACHINES (PAGE 3)
    # =========================================================================
    s13 = ppt.new_slide(
        section="05 · RÉSULTATS",
        title="Résultats — Maintenance et Machines (Page 3)",
        subtitle="La souffleuse M04 (2016) concentre 50,2 % des arrêts du parc avec un pic estival critique",
        speaker="Ikbel Matmati",
        notes="Diapo 13 (1:00) — Ikbel Matmati. Analyse M04 vs reste du parc, MTTR et saisonnalité estivale."
    )
    s13.image(0.45, 1.28, 8.45, 5.56, asset("Dashboard_Page3_Maintenance_Machines.png"), frame=True)
    m_cards = [
        ("Bilan parc (8 machines)", P["navy"], P["white"], [
            (bullet("Interventions : ", "227 (196 corr., 31 prév.)."), 9.3, "l"),
            (bullet("Disponibilité : ", "96,71\u00a0% (1\u00a0042,9\u00a0h / 31\u00a0744\u00a0h)."), 9.3, "l"),
            (bullet("MTTR & Coût : ", "3,96\u00a0h (194 clôt.) · 216,8\u00a0kTND."), 9.3, "l"),
        ]),
        ("Hyper-goulot : Souffleuse M04", P["red"], P["light_red"], [
            (bullet("Arrêts : ", "523,38\u00a0h (50,2\u00a0% usine · 61 pannes).", P["red"]), 9.3, "l"),
            (bullet("Dispo & MTTR : ", f"{fmt_dec(m04['DisponibilitePct'])}\u00a0% (< 90\u00a0%) · {fmt_dec(m04['MTTRCorrectifHeures'])}\u00a0h.", P["red"]), 9.3, "l"),
            (bullet("Coût simulé : ", "105\u00a0751\u00a0TND (48,8\u00a0% total)."), 9.3, "l"),
        ]),
        ("Saisonnalité & Causes dominantes", P["orange"], P["light_orange"], [
            (bullet("Pic estival : ", "176,8\u00a0h juil. · 162,7\u00a0h août."), 9.3, "l"),
            (bullet("Causes : ", "surchauffe (302\u00a0h), capteurs (253\u00a0h), usure moule (201\u00a0h), fuites (192\u00a0h)."), 9.3, "l"),
        ]),
    ]
    for i, (ct, acc, bg_c, cps) in enumerate(m_cards):
        s13.card(9.10, 1.28 + i * 1.90, 3.78, 1.74, title=ct, accent=acc, accent_pos="left", fill=bg_c, paras=cps, title_sz=10.5, spc_aft=3.0)

    # =========================================================================
    # SLIDE 14 — RÉSULTATS STOCKS & FOURNISSEURS (PAGE 4)
    # =========================================================================
    s14 = ppt.new_slide(
        section="05 · RÉSULTATS",
        title="Résultats — Stocks et Fournisseurs (Page 4)",
        subtitle="2 ruptures au 31/12/2025 (A02, A15) et OTIF à 79,71 % tiré vers le bas par F04 et F07",
        speaker="Ikbel Matmati",
        notes="Diapo 14 (1:00) — Ikbel Matmati. Paradoxe ruptures A02/A15 vs surstockage A04/A06 et retards F04/F07."
    )
    s14.image(0.45, 1.28, 8.45, 5.56, asset("Dashboard_Page4_Stocks_Approvisionnement.png"), frame=True)
    stk_cards = [
        ("Paradoxe stock (31/12/2025)", P["navy"], P["white"], [
            (bullet("Clôture : ", "984\u00a0282\u00a0TND (rot. 2,56/an vs 6,0)."), 9.3, "l"),
            (bullet("Surstocks BFR : ", "10/15 art. dont A06 (0,94) & A04 (1,36)."), 9.3, "l"),
        ]),
        ("2 Ruptures critiques (stock = 0)", P["red"], P["light_red"], [
            (bullet("A02 Résine HDPE : ", "matière directe L2 (rot. 6,72)."), 9.3, "l"),
            (bullet("A15 Joints buse : ", "pièce critique M04 (rot. 9,12)."), 9.3, "l"),
        ]),
        ("Performance fournisseurs (OTIF)", P["orange"], P["light_orange"], [
            (bullet("OTIF global : ", "79,71\u00a0% sur 414 échues (cible 90\u00a0%)."), 9.3, "l"),
            (bullet("F04 Sfax Résines : ", f"{fmt_dec(f04['TauxOTIFPct'])}\u00a0% (appro. A02).", P["red"]), 9.3, "l"),
            (bullet("F07 Méd. Additifs : ", f"{fmt_dec(f07['TauxOTIFPct'])}\u00a0% (A07 & A15).", P["red"]), 9.3, "l"),
        ]),
    ]
    for i, (st, acc, bg_s, sps) in enumerate(stk_cards):
        s14.card(9.10, 1.28 + i * 1.90, 3.78, 1.74, title=st, accent=acc, accent_pos="left", fill=bg_s, paras=sps, title_sz=10.5, spc_aft=3.0)

    # =========================================================================
    # SLIDE 15 — DÉFIS, LIMITES & PLAN D'ACTION PDCA
    # =========================================================================
    s15 = ppt.new_slide(
        section="06 · PLAN D'ACTION",
        title="Limites méthodologiques et plan d'action priorisé",
        subtitle="Distinction stricte corrélation/causalité, Quick Wins (M1–M2) et chantiers structurants (M2–M6)",
        speaker="Ikbel Matmati",
        notes="Diapo 15 (1:10) — Ikbel Matmati. Prudence sur corrélation vs causalité, limites et 5 actions PDCA + ROI indicatif."
    )
    s15.image(0.45, 1.28, 5.20, 4.25, asset("fig15_matrice_priorisation.png"), frame=True)
    s15.table(
        5.82, 1.28, 7.06, 4.25,
        ["Prio.", "Action corrective", "Resp. / Délai", "KPI cible"],
        [
            ["P1", "Verrouiller Excel + règles PQ (R01–R08)", "BI / Services (M1)", "Qualité = 100\u00a0%"],
            ["P1", "Stock sécu. A02/A15 + réalloc. 40\u00a0% F01/F03/F06", "Achats / Mag. (M1–M2)", "0 rupture ; OTIF >= 90\u00a0%"],
            ["P2", "Préventif mensuel M04 + kit joints A15", "Maintenance (M3)", "Dispo >= 92\u00a0% ; MTTR <= 4\u00a0h"],
            ["P2", "Standards T°/pression moules L2 + 1re pièce", "Qualité / L2 (M2–M4)", "Rebut <= 2,8\u00a0% ; NC <= 2,5\u00a0%"],
            ["P3", "Data owners, plafonds A04/A06 & comité PDCA", "Direction (M3–M6)", "Adoption >= 90\u00a0%"],
        ],
        col_widths=[0.62, 3.08, 1.65, 1.71],
        font_pt=8.8,
        row_highlights={0: (P["light_teal"], P["teal"]), 1: (P["light_orange"], P["amber_ink"])}
    )
    s15.callout(
        0.45, 5.72, 12.43, 1.15,
        "Limites assumées & ROI pédagogique indicatif (à valider par pilote terrain)",
        "• Prudence : la concomitance estivale M04/L2 est une corrélation forte, non une preuve causale ; données 100 % synthétiques ; réception unique par ligne de commande ; .pbix à assembler sous Windows.\n• Estimation indicative : 38 500 TND CAPEX + 6 000 TND/an -> gain brut 65 500 TND/an -> Payback ~0,65 an, ROI 3 ans 363,6 % (VAN 10 % : +109,5 kTND).",
        bg=P["light_orange"], accent=P["orange"], title_col=P["amber_ink"]
    )

    # =========================================================================
    # SLIDE 16 — CONCLUSION & QUESTIONS
    # =========================================================================
    s16 = ppt.new_slide(
        section="06 · CONCLUSION",
        title="Conclusion, perspectives et discussion",
        subtitle="Bilan des apports décisionnels, feuille de route PDCA et ouverture aux questions du jury",
        speaker="Ikbel Matmati",
        notes="Diapo 16 (0:45) — Ikbel Matmati. Synthèse finale et ouverture aux questions du jury."
    )
    s16.card(
        0.45, 1.28, 6.05, 2.38,
        title="Apports clés du projet",
        accent=P["teal"], accent_pos="left", fill=P["light_teal"], title_col=P["teal"],
        paras=[
            (bullet("• Fiabilisation : ", "4\u00a0167 faits validés (28 bloquantes écartées, 100\u00a0% qualité)."), 9.8, "l"),
            (bullet("• Cohérence BI : ", "6 grains séparés, DIVIDE() et paires anti-Goodhart."), 9.8, "l"),
            (bullet("• Ciblage précis : ", "moyennes lissées dépassées (M04, L2, F04/F07, A02/A15)."), 9.8, "l"),
        ],
        title_sz=11.5, spc_aft=4.2
    )
    s16.card(
        6.83, 1.28, 6.05, 2.38,
        title="Perspectives réalistes",
        accent=P["blue"], accent_pos="left", fill=P["light_blue"], title_col=P["navy"],
        paras=[
            (bullet("• Assemblage Windows : ", "déployer le .pbix via Guide_Installation.pdf."), 9.8, "l"),
            (bullet("• Pilote terrain 3 mois : ", "valider le préventif M04 et les moules L2 sur données réelles."), 9.8, "l"),
            (bullet("• Granularité achats : ", "modéliser les livraisons partielles multiples."), 9.8, "l"),
        ],
        title_sz=11.5, spc_aft=4.2
    )

    horizons = [
        ("1", "Mois 1 · Quick Wins", "Verrouiller Excel, règles PQ & stock sécurité A02/A15.", P["teal"]),
        ("2", "Mois 2–4 · Pilote M04/L2", "Préventif mensuel M04, réglages moules & réallocation OTIF.", P["blue"]),
        ("3", "Mois 3–6 · Pérennisation", "Comité mensuel PDCA conforme à la loi 2004-63 (INPDP).", P["navy"]),
    ]
    for i, (num, ht, hd, acc) in enumerate(horizons):
        hx = 0.45 + i * (bw3 + gap3)
        s16.round_rect(hx, 3.86, bw3, 1.18, P["white"], P["border"], adj=2400)
        s16.circle_badge(hx + 0.14, 4.04, 0.36, acc, num, "FFFFFF", 10.5)
        s16.textbox(hx + 0.58, 4.00, bw3 - 0.70, 0.94, [([(ht, True, P["navy"])], 10.5, "l"), ([(hd, False, P["slate"])], 9.0, "l")], pad=(0, 0, 0, 0), spc_aft_pt=2.5, line_spc=112)

    s16.round_rect(0.45, 5.26, 12.43, 1.54, P["light_blue"], P["blue"], adj=2400, line_w_pt=1.2)
    s16.rect(0.45, 5.26, 12.43, 0.08, P["blue"])
    s16.textbox(
        0.65, 5.40, 12.03, 1.28,
        [
            ([("Merci pour votre attention — Questions ?", True, P["navy"])], 20.0, "ctr"),
            ([("Groupe TunisPack : Med Aziz Tabakh · Wissal Jaafer · Ikbel Matmati   |   Encadrante : Mme Ibtihel Jlassi   |   ESEN Manouba 2026–2027", False, P["blue"])], 10.5, "ctr"),
        ],
        valign="ctr", spc_aft_pt=6.0
    )

    ppt.save(OUT_PPTX)
    subprocess.run(
        [
            "libreoffice",
            "-env:UserInstallation=file:///tmp/lo_profile",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            PPT_DIR,
            OUT_PPTX,
        ],
        check=True,
    )
    print(f"PDF Présentation généré -> {OUT_PDF}")


if __name__ == "__main__":
    main()
