#!/usr/bin/env python3
"""
Génère la présentation PowerPoint finale en THÈME CLAIR STRICT (15 diapositives)
dans 02_Presentation/Presentation_TunisPack_Final.pptx pour une soutenance de 15 minutes.
CAS FICTIF — DONNÉES SIMULÉES À DES FINS PÉDAGOGIQUES — EXERCICE 2025.
"""

import json
import os
import sys

BASE = "/home/tbk/Projects/tunisPack/TunisPack_BI"
JSON_PATH = os.path.join(BASE, "04_Donnees", "Resume_metriques_reconciliees.json")
VIS_DIR = os.path.join(BASE, "05_Documentation", "Visuels_Light")
DASH_DIR = os.path.join(BASE, "03_Dashboard")
OUT_PPTX = os.path.join(BASE, "02_Presentation", "Presentation_TunisPack_Final.pptx")

sys.path.insert(0, os.path.join(BASE, "02_Presentation"))
from pptx_helper_light import PptxLightBuilder

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)


def main():
    ppt = PptxLightBuilder()
    k = D["kpi"]

    # 1. Page de garde
    ppt.add_slide(
        title="Système d'information pour le pilotage d'une entreprise industrielle",
        subtitle="Audit des systèmes, qualité des données et reporting Power BI — Cas TunisPack Industries (Exercice 2025)",
        blocks=[
            (0.9, 2.45, 11.5, 1.35, "F8FAFC", [
                ("ESEN Manouba · Information and Digital Systems Management · Année universitaire 2026–2027", 13.5, True, "172B4D", "l"),
                ("Enseignante : Ibtihel Jlassi   |   Groupe TunisPack : Med Aziz Tabakh · Wissal Jaafer · Ikbel Matmati", 12.5, False, "2563EB", "l"),
                ("Soutenance orale : 15 minutes (réparties équitablement sur 15 diapositives)", 11.5, False, "64748B", "l"),
            ]),
            (0.9, 6.35, 11.5, 0.55, "FEF3C7", [
                ("CAS FICTIF — DONNÉES ENTIÈREMENT SIMULÉES À DES FINS PÉDAGOGIQUES (GRAINE 20250101 · DEVISE TND)", 11, True, "92400E", "ctr")
            ]),
        ],
        images=[(0.9, 4.0, 11.5, 2.2, os.path.join(VIS_DIR, "00_Illustration_Couverture.png"))],
        is_cover=True,
        notes="Diapo 1 — Med Aziz Tabakh (0:45). Accueil, présentation de l'équipe et rappel du caractère simulé."
    )

    # 2. Présentation de TunisPack Industries
    ppt.add_slide(
        title="Présentation de TunisPack Industries",
        subtitle="Entreprise fictive de plasturgie (Ben Arous, ~80 salariés) · 5 services opérationnels",
        images=[(0.5, 1.25, 12.3, 2.15, os.path.join(VIS_DIR, "01_Organigramme_TunisPack.png"))],
        blocks=[
            (0.5, 3.6, 3.9, 3.1, "F8FAFC", [
                ("Outil industriel simulé", 13, True, "2563EB", "l"),
                ("• 3 lignes : L1 Extrusion, L2 Inj./Souffl., L3 Bouchonnerie", 11, False, "172B4D", "l"),
                ("• 8 machines (M01–M08) · 31 744 h planifiées/an", 11, False, "172B4D", "l"),
                ("• 6 produits finis (unité homogène : pièce)", 11, False, "172B4D", "l"),
            ]),
            (4.7, 3.6, 4.0, 3.1, "F8FAFC", [
                ("Chaîne amont simulée", 13, True, "2563EB", "l"),
                ("• 15 articles en stock (résines, additifs, consommables)", 11, False, "172B4D", "l"),
                ("• 10 fournisseurs fictifs (délais 5 à 10 j)", 11, False, "172B4D", "l"),
                ("• Exercice 2025 complet (250 jours ouvrés)", 11, False, "172B4D", "l"),
            ]),
            (9.0, 3.6, 3.8, 3.1, "DBEAFE", [
                ("5 services audités", 13, True, "172B4D", "l"),
                ("1. Production (OF, rebuts)", 11, False, "172B4D", "l"),
                ("2. Qualité (contrôles lots)", 11, False, "172B4D", "l"),
                ("3. Maintenance (pannes, MTTR)", 11, False, "172B4D", "l"),
                ("4. Stocks & 5. Achats (OTIF)", 11, False, "172B4D", "l"),
            ]),
        ],
        notes="Diapo 2 — Med Aziz Tabakh (1:00). Cadrage organisationnel et périmètre industriel fictif."
    )

    # 3. Contexte et problématique
    ppt.add_slide(
        title="Contexte et problématique",
        subtitle="Des tableurs de services isolés vers un pilotage décisionnel unifié",
        blocks=[
            (0.5, 1.3, 5.9, 2.7, "F8FAFC", [
                ("Constat initial (scénario simulé)", 13.5, True, "DC2626", "l"),
                ("• 5 fichiers Excel/CSV indépendants par service", 11.5, False, "172B4D", "l"),
                ("• Doubles saisies, shadow IT et formats hétérogènes", 11.5, False, "172B4D", "l"),
                ("• Aucune vue transversale reliant pannes, rebuts et ruptures", 11.5, False, "172B4D", "l"),
            ]),
            (6.7, 1.3, 6.1, 2.7, "DBEAFE", [
                ("Problématique centrale", 13.5, True, "172B4D", "l"),
                ("Comment un système de pilotage décisionnel fondé sur des données cohérentes peut-il aider TunisPack Industries à suivre sa production, la qualité, la disponibilité des machines, les stocks et la fiabilité des fournisseurs, à repérer les écarts opérationnels et à prioriser ses actions ?", 11.5, False, "172B4D", "l"),
            ]),
            (0.5, 4.25, 12.3, 2.5, "FFFFFF", [
                ("Décisions managériales à soutenir", 13, True, "2563EB", "l"),
                ("1) Rééquilibrer la charge inter-lignes · 2) Cibler les réglages qualité · 3) Planifier le préventif machines", 11.5, False, "172B4D", "l"),
                ("4) Ajuster les seuils de stock · 5) Réévaluer les fournisseurs retardataires · 6) Verrouiller les saisies source", 11.5, False, "172B4D", "l"),
            ]),
        ],
        notes="Diapo 3 — Med Aziz Tabakh (1:00). Enjeux du pilotage et formulation exacte de la problématique."
    )

    # 4. Objectifs du projet
    ppt.add_slide(
        title="Objectifs du projet et architecture BI cible",
        subtitle="Transformer des données brutes multi-services en indicateurs fiables dans le périmètre Power BI",
        images=[(0.5, 1.3, 12.3, 2.35, os.path.join(VIS_DIR, "04_Architecture_BI.png"))],
        blocks=[
            (0.5, 3.9, 6.0, 2.8, "F8FAFC", [
                ("Objectifs méthodologiques", 13, True, "2563EB", "l"),
                ("• Cartographier processus, acteurs et flux d'information", 11, False, "172B4D", "l"),
                ("• Auditer la qualité des données et tracer chaque anomalie", 11, False, "172B4D", "l"),
                ("• Définir des KPI à dénominateurs et unités vérifiés", 11, False, "172B4D", "l"),
                ("• Formuler des recommandations priorisées et mesurables", 11, False, "172B4D", "l"),
            ]),
            (6.8, 3.9, 6.0, 2.8, "F8FAFC", [
                ("Périmètre technique maîtrisé", 13, True, "16A34A", "l"),
                ("• Sources : CSV UTF-8 & Excel (04_Donnees/)", 11, False, "172B4D", "l"),
                ("• Préparation : Power Query (Langage M)", 11, False, "172B4D", "l"),
                ("• Modèle & calculs : Étoile 1:* & mesures DAX", 11, False, "172B4D", "l"),
                ("• Restitution : 5 pages Power BI (Thème Clair)", 11, False, "172B4D", "l"),
            ]),
        ],
        notes="Diapo 4 — Med Aziz Tabakh (0:50). Architecture en 4 couches et périmètre académique."
    )

    # 5. Analyse du système d'information
    ppt.add_slide(
        title="Analyse du système d'information : les 4 dysfonctionnements",
        subtitle="Audit selon le référentiel du cours (Chapitre 4) : causes techniques, organisationnelles et humaines",
        table=(0.5, 1.3, 12.3, 4.3,
               ["Famille", "Indice observable", "Causes dominantes", "Impact décisionnel"],
               [
                   ["SI contournés (Shadow IT)", "Tableurs locaux parallèles", "Pas de formulaire unique ni règle source de vérité", "Écarts entre stock magasin et atelier"],
                   ["Mauvaise intégration", "Casses mixtes (« l2 », « p03 »), ressaisies", "Aucun lien auto Achats → Stocks ; pas de clé maître", "Doublons et retards d'alerte rupture"],
                   ["Complexité perçue", "Consolidation lente multi-onglets", "Formats dates locaux et unités hétérogènes (kg/l/pcs)", "Risque d'agrégation invalide"],
                   ["Appropriation", "Champs vides (« Poste », « Causes »)", "Absence de data owner et validation à la saisie", "Indicateurs incomplets ou biaisés"],
               ],
               11.0),
        blocks=[
            (0.5, 5.8, 12.3, 0.95, "DBEAFE", [
                ("Conformité éthique (Loi organique tunisienne n° 2004-63 · INPDP) : Toutes les mesures sont agrégées par ligne, machine ou poste sans notation nominative individuelle.", 11, True, "172B4D", "l")
            ]),
        ],
        notes="Diapo 5 — Med Aziz Tabakh (1:15). Synthèse des 4 familles de dysfonctionnements et mention éthique INPDP."
    )

    # 6. Cartographie des flux d'information
    ppt.add_slide(
        title="Cartographie des flux d'information",
        subtitle="De la saisie terrain aux décisions managériales avec boucle de rétroaction PDCA",
        images=[(0.5, 1.3, 12.3, 3.7, os.path.join(VIS_DIR, "03_Flux_Information.png"))],
        blocks=[
            (0.5, 5.2, 12.3, 1.55, "F8FAFC", [
                ("Points clés de contrôle des flux", 12.5, True, "2563EB", "l"),
                ("• Flux F1–F2 : collecte hebdomadaire des 5 CSV dans un dossier partagé (risque de doublons et shadow IT).", 11, False, "172B4D", "l"),
                ("• Flux F3–F4 : couche Power Query interceptant 100 % des erreurs bloquantes avant chargement du modèle en étoile.", 11, False, "172B4D", "l"),
                ("• Flux F5–F6 : restitution 5 pages et boucle de retour corrective vers les responsables de service.", 11, False, "172B4D", "l"),
            ]),
        ],
        notes="Diapo 6 — Wissal Jaafer (1:00). Circulation de l'information et rôle de filtre de Power Query."
    )

    # 7. Sources de données et qualité
    ppt.add_slide(
        title="Sources de données et audit qualité (Power Query)",
        subtitle="4 195 lignes brutes évaluées → 28 bloquantes écartées (9 doublons, 19 invalides) → 4 167 valides",
        images=[(0.5, 1.3, 8.1, 4.3, os.path.join(VIS_DIR, "09_Analyse_Qualite_Donnees.png"))],
        blocks=[
            (8.8, 1.3, 4.0, 5.4, "F8FAFC", [
                ("Règles appliquées", 13, True, "2563EB", "l"),
                ("• 9 doublons exacts supprimés sur clé primaire", 11, False, "172B4D", "l"),
                ("• 5 valeurs manquantes complétées (« Non renseigné »)", 11, False, "172B4D", "l"),
                ("• 15 corrections de casse, espaces et dates locales", 11, False, "172B4D", "l"),
                ("• 19 erreurs métier mises en quarantaine (rebut > fab., défaut > ctrl., durées < 0, clés orphelines)", 11, False, "DC2626", "l"),
                ("Qualité avant : 99,33 %\nQualité après : 100,00 %", 12, True, "16A34A", "l"),
            ]),
        ],
        notes="Diapo 7 — Wissal Jaafer (1:15). Bilan chiffré de l'audit qualité et traçabilité dans Audit_Qualite_Donnees.xlsx."
    )

    # 8. Modèle dimensionnel
    ppt.add_slide(
        title="Modèle dimensionnel en étoile",
        subtitle="6 dimensions partagées (filtre 1:*) vers 6 tables de faits à grains distincts — Zéro table plate",
        images=[(0.45, 1.25, 7.8, 5.5, os.path.join(VIS_DIR, "06_Modele_Donnees.png"))],
        blocks=[
            (8.45, 1.3, 4.4, 5.4, "DBEAFE", [
                ("Règles de modélisation", 13, True, "172B4D", "l"),
                ("• Grains distincts préservés (pas de jointure directe Production ↔ Qualité)", 11, False, "172B4D", "l"),
                ("• DIM_DATE marquée comme table de dates officielle", 11, False, "172B4D", "l"),
                ("• Filtre à sens unique Dimension → Fait (1 : *)", 11, False, "172B4D", "l"),
                ("• Table Calendrier_Ouverture dédiée à la disponibilité machines (31 744 h)", 11, False, "172B4D", "l"),
            ]),
        ],
        notes="Diapo 8 — Wissal Jaafer (1:00). Justification du schéma en étoile et prévention des chemins ambigus."
    )

    # 9. Catalogue des KPI
    ppt.add_slide(
        title="Catalogue et validation des KPI",
        subtitle="Formules normalisées, divisions sécurisées via DIVIDE() et unités homogènes",
        images=[(0.5, 1.25, 7.6, 3.8, os.path.join(VIS_DIR, "07_Catalogue_KPI.png"))],
        blocks=[
            (8.3, 1.3, 4.5, 5.4, "F8FAFC", [
                ("Règles de dénominateur clés", 13, True, "2563EB", "l"),
                ("• Productivité = Fabriqué ÷ Heures fonctionnement (3 029,6 pcs/h)", 10.5, False, "172B4D", "l"),
                ("• Qualité : Défauts ÷ Inspectée (2,06 %) ≠ Rebut ÷ Fabriqué (2,62 %)", 10.5, False, "172B4D", "l"),
                ("• MTTR : clôturées uniquement (2 en cours exclues)", 10.5, False, "172B4D", "l"),
                ("• Stocks : rotation valorisée en TND (2,56 /an) sans sommer kg/l/pcs", 10.5, False, "172B4D", "l"),
                ("• OTIF : exclut 12 annulées et 3 non échues (janv. 2026)", 10.5, False, "172B4D", "l"),
            ]),
        ],
        notes="Diapo 9 — Wissal Jaafer (1:00). Rigueur des dénominateurs et homogénéité des unités."
    )

    # 10. Tableau de bord — Synthèse direction
    ppt.add_slide(
        title="Tableau de bord Power BI — Synthèse Direction",
        subtitle="Vue consolidée en thème clair : 6 cartes KPI, tendance mensuelle et alertes prioritaires",
        images=[(0.6, 1.2, 12.1, 5.65, os.path.join(DASH_DIR, "Dashboard_Page1_Synthese_Direction.png"))],
        notes="Diapo 10 — Wissal Jaafer (0:45). Lecture de la Page 1 et mise en évidence du piège des moyennes globales."
    )

    # 11. Résultats — Production, qualité et maintenance
    ppt.add_slide(
        title="Résultats — Production, qualité et maintenance",
        subtitle="La désagrégation révèle L2 (92,75 % réal., 3,79 % rebut) et M04 (50,2 % des arrêts usine)",
        images=[
            (0.45, 1.25, 6.1, 3.6, os.path.join(VIS_DIR, "08a_Perf_Production.png")),
            (6.75, 1.25, 6.1, 3.6, os.path.join(VIS_DIR, "08c_Perf_Maintenance.png")),
        ],
        blocks=[
            (0.45, 5.05, 6.1, 1.7, "F8FAFC", [
                ("Production & Qualité", 12, True, "2563EB", "l"),
                ("• Réalisation 95,98 % mais L2 à 92,75 % (2 396 pcs/h vs 4 152 sur L3).", 10.5, False, "172B4D", "l"),
                ("• Défauts : 2,06 % (conformité 97,94 %) ; P03 (3,44 %) & P01 (3,05 %).", 10.5, False, "172B4D", "l"),
                ("• Pareto : bavures + épaisseur + déformation thermique = 78,9 %.", 10.5, False, "172B4D", "l"),
            ]),
            (6.75, 5.05, 6.1, 1.7, "FEE2E2", [
                ("Goulot Maintenance : M04", 12, True, "DC2626", "l"),
                ("• M04 (Souffleuse S1) : 61 pannes, 523,4 h d'arrêt sur 1 042,9 h.", 10.5, False, "172B4D", "l"),
                ("• Disponibilité M04 : 86,81 % (< 90 %) · MTTR : 6,21 h (vs 3,96 h).", 10.5, False, "172B4D", "l"),
                ("• Coût simulé M04 : 105 751 TND (48,8 % du total maintenance).", 10.5, False, "172B4D", "l"),
            ]),
        ],
        notes="Diapo 11 — Ikbel Matmati (1:30). Analyse chiffrée Production, Qualité et Maintenance."
    )

    # 12. Résultats — Stocks et fournisseurs
    ppt.add_slide(
        title="Résultats — Stocks et fournisseurs",
        subtitle="2 ruptures au 31/12/2025 (A02, A15) et OTIF dégradé à 79,71 % par F04 et F07",
        images=[(0.6, 1.2, 12.1, 5.65, os.path.join(DASH_DIR, "Dashboard_Page4_Stocks_Approvisionnement.png"))],
        notes="Diapo 12 — Ikbel Matmati (1:15). Lien entre retards F04/F07 et ruptures A02/A15 + surstockage A04/A06."
    )

    # 13. Principaux dysfonctionnements identifiés
    ppt.add_slide(
        title="Synthèse des dysfonctionnements opérationnels et SI",
        subtitle="Lecture croisée entre fiabilité des données, disponibilité technique et résultats métier",
        blocks=[
            (0.5, 1.35, 6.0, 2.5, "F8FAFC", [
                ("1. Vulnérabilité de la ligne L2 (M04 + P01/P03)", 12.5, True, "DC2626", "l"),
                ("• Pic estival juin–août : 176,8 h d'arrêt en juillet, disponibilité usine à 93,31 % en août, réalisation L2 < 95 %.", 11, False, "172B4D", "l"),
                ("• Prudence analytique : la coïncidence M04 ↔ L2 est une hypothèse forte à confirmer par audit mécanique.", 10.5, False, "64748B", "l"),
            ]),
            (6.8, 1.35, 6.0, 2.5, "F8FAFC", [
                ("2. Fragilité achats → ruptures stocks", 12.5, True, "D97706", "l"),
                ("• F04 (44,68 % OTIF) et F07 (53,33 % OTIF) pénalisent A02 (résine HDPE) et A15 (joints buse), en rupture au 31/12.", 11, False, "172B4D", "l"),
                ("• Parallèlement, A06 et A04 immobilisent du BFR (rotation < 1,4).", 10.5, False, "64748B", "l"),
            ]),
            (0.5, 4.1, 12.3, 2.55, "DBEAFE", [
                ("3. Dysfonctionnements du SI avant Power BI", 12.5, True, "172B4D", "l"),
                ("• 48 anomalies détectées sur 4 195 lignes (9 doublons, 19 invalides, 5 valeurs manquantes, 15 formats/casses).", 11, False, "172B4D", "l"),
                ("• Risque évité : sans Power Query et règles strictes de dénominateur, les moyennes globales auraient masqué ces goulots.", 11, False, "172B4D", "l"),
            ]),
        ],
        notes="Diapo 13 — Ikbel Matmati (1:00). Distinction stricte entre faits observés et hypothèses causales."
    )

    # 14. Recommandations et plan d'action
    ppt.add_slide(
        title="Recommandations et plan d'action priorisé",
        subtitle="Quick Wins (M1–M2) puis projets structurants (M2–M6) — Estimation ROI hypothétique",
        images=[(0.45, 1.25, 5.45, 4.45, os.path.join(VIS_DIR, "10_Matrice_Priorisation.png"))],
        table=(6.05, 1.3, 6.8, 4.45,
               ["Prio.", "Action", "Resp. / Délai", "KPI cible"],
               [
                   ["P1", "Verrouiller Excel + règles PQ", "BI / Services (1 mois)", "Qualité = 100 %"],
                   ["P1", "Stock sécu. A02/A15 + réalloc. F01/F03", "Achats / Mag. (1–2 m)", "0 rupture ; OTIF ≥ 90%"],
                   ["P2", "Préventif mensuel M04 + kit A15", "Maintenance (3 mois)", "Dispo ≥ 92% ; MTTR ≤ 4h"],
                   ["P2", "Standards T°/pression moules L2", "Qualité / L2 (2–4 m)", "Rebut ≤ 2,8% ; NC ≤ 2,5%"],
                   ["P3", "Data owners & comité PDCA", "Direction (3–6 mois)", "Adoption ≥ 90 %"],
               ],
               9.0),
        blocks=[
            (0.45, 5.95, 12.4, 0.85, "F8FAFC", [
                ("Estimation pédagogique (à valider en réel) : Invest. 38 500 TND + 6 000 TND/an → Gain net estimé 59 500 TND/an (Payback ~0,65 an · VAN 10 % +109,5 kTND).", 11, True, "2563EB", "ctr")
            ]),
        ],
        notes="Diapo 14 — Ikbel Matmati (1:00). Présentation des 5 actions, responsables et prudence sur le ROI simulé."
    )

    # 15. Conclusion et perspectives
    ppt.add_slide(
        title="Conclusion et perspectives",
        subtitle="Réponse à la problématique, limites assumées et suites opérationnelles",
        blocks=[
            (0.5, 1.35, 6.0, 3.3, "DCFCE7", [
                ("Apport du système décisionnel", 13.5, True, "16A34A", "l"),
                ("• Fiabilisation : 4 167 enregistrements nettoyés (100 % qualité).", 11, False, "172B4D", "l"),
                ("• Visibilité : 5 pages Power BI reliant Production, Qualité, Maintenance, Stocks et Fournisseurs.", 11, False, "172B4D", "l"),
                ("• Aide à la décision : ciblage précis de M04, L2, F04/F07 et A02/A15.", 11, False, "172B4D", "l"),
            ]),
            (6.8, 1.35, 6.0, 3.3, "FEF3C7", [
                ("Limites & transparence", 13.5, True, "92400E", "l"),
                ("• Données et coûts 100 % simulés (graine 20250101).", 11, False, "172B4D", "l"),
                ("• Réception unique simplifiée par ligne de commande.", 11, False, "172B4D", "l"),
                ("• Kit Power BI complet prêt ; fichier binaire .pbix à assembler sous Windows Power BI Desktop.", 11, False, "172B4D", "l"),
            ]),
            (0.5, 4.95, 12.3, 1.75, "DBEAFE", [
                ("Perspectives : Pilote PDCA de 3 mois sur M04/L2 & mesure d'adoption terrain", 13.5, True, "172B4D", "ctr"),
                ("Merci pour votre attention — Questions & Discussion", 15, True, "2563EB", "ctr"),
                ("Groupe TunisPack : Med Aziz Tabakh · Wissal Jaafer · Ikbel Matmati | ESEN Manouba 2026–2027", 11, False, "64748B", "ctr"),
            ]),
        ],
        notes="Diapo 15 — Collectif / Ikbel (0:45). Clôture, limites transparentes et ouverture aux questions du jury."
    )

    ppt.save(OUT_PPTX)


if __name__ == "__main__":
    main()
