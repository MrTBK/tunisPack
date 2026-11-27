#!/usr/bin/env python3
"""
Génère la présentation de soutenance (05_Presentation/Soutenance_TunisPack.pptx)
pour une présentation orale de 15 minutes en français (3 membres : Med Aziz Tabakh,
Wissal Jaafer, Ikbel Matmati).
CAS FICTIF — DONNÉES SIMULÉES 2025.
"""

import json
import os
import sys

sys.path.insert(0, "/home/tbk/Projects/tunisPack/TunisPack_BI/05_Presentation")
from pptx_helper import PptxBuilder

BASE = "/home/tbk/Projects/tunisPack/TunisPack_BI"
JSON_PATH = os.path.join(BASE, "02_Preparation", "Resume_metriques_reconciliees.json")
CAP_DIR = os.path.join(BASE, "03_PowerBI", "Captures")
ANNEX_DIR = os.path.join(BASE, "06_Livrables_annexes")
OUT_PPTX = os.path.join(BASE, "05_Presentation", "Soutenance_TunisPack.pptx")

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)


def fmt_dec(v, d=2):
    return f"{v:,.{d}f}".replace(",", " ").replace(".", ",")


def main():
    ppt = PptxBuilder()
    k = D["kpi"]

    # Diapo 1 : Couverture
    ppt.add_slide(
        title="Pilotage Décisionnel Industriel — TunisPack Industries",
        subtitle="Audit du système d'information, qualité des données et reporting Power BI (Cas fictif — données simulées 2025)",
        blocks=[
            (0.8, 3.3, 11.7, 1.8, None, [
                ("ESEN Manouba — Information and Digital Systems Management (2026–2027)", 15, True, "E2E8F0", "l"),
                ("Sujet : Audit des systèmes de production, qualité, maintenance, stocks et fournisseurs + solution de reporting KPI", 13, False, "CBD5E1", "l"),
                ("Enseignante : Ibtihel Jlassi   |   Groupe TunisPack : Med Aziz Tabakh · Wissal Jaafer · Ikbel Matmati", 13.5, True, "FDE68A", "l"),
            ]),
            (0.8, 5.75, 11.7, 0.9, None, [
                ("MENTION OBLIGATOIRE : Entreprise fictive et données entièrement synthétiques (graine 20250101, TND). Soutenance : 15 min.", 12, True, "93C5FD", "ctr")
            ]),
        ],
        is_cover=True,
        notes="0:00-0:30 (Med Aziz) : Accueil, présentation du groupe TunisPack (3 membres), rappel du sujet industriel et du caractère fictif/simulé des données 2025."
    )

    # Diapo 2 : Plan & Répartition 15 min
    ppt.add_slide(
        title="Plan de présentation et répartition de la parole (15 minutes)",
        subtitle="Participation équilibrée des 3 membres (~4 min 30 s chacun + 1 min 30 s démonstration/transitions)",
        table=(0.6, 1.4, 12.1, 4.9,
               ["Créneau", "Séquence", "Orateur", "Points clés"],
               [
                   ["0:00 – 4:30", "1. Cadrage, SI & Flux", "Med Aziz Tabakh", "Contexte TunisPack, 5 services, schéma de flux et 4 dysfonctionnements"],
                   ["4:30 – 9:00", "2. Données, Modèle & 10 KPI", "Wissal Jaafer", "Simulation, Power Query (KPI 10), modèle en étoile, dénominateurs"],
                   ["9:00 – 13:30", "3. Résultats & Démo Dashboard", "Ikbel Matmati", "5 pages BI, piège des moyennes, M04, Pareto, OTIF & ruptures"],
                   ["13:30 – 15:00", "4. Recommandations & Conclusion", "Collectif (Wissal/Med Aziz)", "Actions P1/P2/P3, ROI hypothétique, limites et réponse finale"],
               ],
               12.5),
        notes="0:30-1:00 (Med Aziz) : Annonce rapide de la répartition du temps et de la maîtrise collective de l'ensemble du projet."
    )

    # Diapo 3 : Contexte & Problématique
    ppt.add_slide(
        title="1. Contexte fictif (TunisPack Industries) et problématique",
        subtitle="Hypothèses pédagogiques : PME tunisienne de plasturgie (Ben Arous fictif, ~80 salariés, 2025)",
        blocks=[
            (0.5, 1.35, 5.9, 2.7, "EFF6FF", [
                ("Périmètre industriel simulé", 14, True, "1E3A5F", "l"),
                ("• 3 lignes de production (L1 Extrusion, L2 Inj./Souffl., L3 Bouchons)", 11.5, False, "1E293B", "l"),
                ("• 8 machines (M01 à M08) · 31 744 h d'ouverture planifiées/an", 11.5, False, "1E293B", "l"),
                ("• 6 produits finis (en pièce) · 15 articles stockés · 10 fournisseurs fictifs", 11.5, False, "1E293B", "l"),
                ("• 5 services : Production, Qualité, Maintenance, Stocks, Achats", 11.5, False, "1E293B", "l"),
            ]),
            (6.7, 1.35, 6.1, 2.7, "FEF3C7", [
                ("Problématique étudiée", 14, True, "92400E", "l"),
                ("Comment un système de pilotage décisionnel fondé sur des données cohérentes peut-il aider TunisPack Industries à suivre sa production, qualité, disponibilité machines, stocks et fiabilité fournisseurs, à repérer les écarts et à prioriser ses actions ?", 12, False, "451A03", "l"),
            ]),
            (0.5, 4.3, 12.3, 2.4, "FFFFFF", [
                ("Questions de gestion à trancher par le tableau de bord", 13.5, True, "1E3A5F", "l"),
                ("1) Les volumes planifiés sont-ils tenus par ligne et mois ?   2) Quelle est la part des rebuts vs défauts au contrôle et leurs causes ?", 11.5, False, "1E293B", "l"),
                ("3) Quelles machines concentrent les arrêts et quel est le MTTR ?   4) Quels articles sont sous seuil / en rupture et quels fournisseurs dérivent sur l'OTIF ?", 11.5, False, "1E293B", "l"),
            ]),
        ],
        notes="1:00-2:30 (Med Aziz) : Expliquer le scénario fictif TunisPack et les 4 questions de gestion."
    )

    # Diapo 4 : Flux SI & Dysfonctionnements
    ppt.add_slide(
        title="2. Analyse du Système d'Information et dysfonctionnements",
        subtitle="Avant BI : 5 tableurs isolés, doubles saisies, shadow IT et absence de référentiel maître",
        image=(0.45, 1.25, 12.4, 3.4, os.path.join(ANNEX_DIR, "Schema_flux_SI.png")),
        blocks=[
            (0.45, 4.85, 3.0, 2.0, "FFFFFF", [("SI contournés", 12, True, "DC2626", "l"), ("Tableurs parallèles locaux ; écarts entre sorties magasin et conso atelier.", 10.5, False, "334155", "l")]),
            (3.58, 4.85, 3.0, 2.0, "FFFFFF", [("Mauvaise intégration", 12, True, "D97706", "l"), ("Aucun lien auto Achats → Stocks ; ressaisies, casses mixtes et doublons.", 10.5, False, "334155", "l")]),
            (6.71, 4.85, 3.0, 2.0, "FFFFFF", [("Complexité", 12, True, "2563EB", "l"), ("Consolidation manuelle multi-fichiers ; unités hétérogènes (kg, litre, pièce).", 10.5, False, "334155", "l")]),
            (9.84, 4.85, 3.0, 2.0, "FFFFFF", [("Appropriation", 12, True, "1E3A5F", "l"), ("Pas de data owner ni dictionnaire ; champs vides (Poste, Causes).", 10.5, False, "334155", "l")]),
        ],
        notes="2:30-4:30 (Med Aziz) : Décrire les 6 flux de l'image et relier aux 4 familles de dysfonctionnements du Chapitre 4."
    )

    # Diapo 5 : Données simulées & Qualité (KPI 10)
    ppt.add_slide(
        title="3. Données simulées et contrôles qualité Power Query (KPI 10)",
        subtitle="Génération reproductible (graine 20250101) : 4 195 lignes brutes → 28 erreurs bloquantes écartées → 4 167 valides",
        image=(0.5, 1.3, 6.9, 4.9, os.path.join(CAP_DIR, "chart5_qualite_donnees.png")),
        blocks=[
            (7.6, 1.35, 5.2, 5.3, "FFFFFF", [
                ("Règles appliquées (Power Query M)", 13.5, True, "1E3A5F", "l"),
                ("• Déduplication exacte sur clé primaire (8 doublons supprimés)", 11, False, "1E293B", "l"),
                ("• Normalisation trim/casse + dates jj/mm/aaaa → ISO (20 mineures)", 11, False, "1E293B", "l"),
                ("• Valeurs optionnelles vides → « Non renseigné »", 11, False, "1E293B", "l"),
                ("• Quarantaine des erreurs métier bloquantes :", 11, True, "DC2626", "l"),
                ("  – Rebut > fabriqué ou plan <= 0 (Production)", 10.5, False, "334155", "l"),
                ("  – Défectueuse > contrôlée ou ctrl <= 0 (Qualité)", 10.5, False, "334155", "l"),
                ("  – Durées < 0 ou clôture < ouverture (Maintenance)", 10.5, False, "334155", "l"),
                ("  – Clés étrangères orphelines (P99, M99, A99, OF-INCONNU)", 10.5, False, "334155", "l"),
                ("Résultat : KPI 10 passe de 0,67 % à 0,00 % dans le modèle.", 11.5, True, "0D9488", "l"),
            ]),
        ],
        notes="4:30-6:30 (Wissal) : Insister sur la transparence de simulation, la règle des doublons et le journal qualité."
    )

    # Diapo 6 : Modèle en étoile & 10 KPI
    ppt.add_slide(
        title="4. Modèle en étoile et méthodologie des 10 KPI",
        subtitle="6 dimensions partagées (filtre 1:*) vers 6 tables de faits à grains distincts — Zéro table plate",
        image=(0.45, 1.3, 7.3, 5.3, os.path.join(ANNEX_DIR, "Schema_modele_etoile.png")),
        blocks=[
            (7.95, 1.35, 4.9, 5.3, "EFF6FF", [
                ("Garde-fous DAX & Dénominateurs", 13.5, True, "1E3A5F", "l"),
                ("• DIVIDE() systématique → BLANK() si dénominateur nul", 11, False, "1E293B", "l"),
                ("• Rebut (ligne) ≠ Non-conformité (échantillon contrôlé)", 11, False, "1E293B", "l"),
                ("• Disponibilité calculée sur Calendrier_Ouverture (31 744 h) et arrêts correctifs uniquement", 11, False, "1E293B", "l"),
                ("• MTTR sur interventions clôturées (2 en cours exclues)", 11, False, "1E293B", "l"),
                ("• Rotation stock valorisée en TND (pas d'addition kg + litre + pièce)", 11, False, "1E293B", "l"),
                ("• OTIF : exclut annulées et 3 commandes non échues 2026", 11, False, "1E293B", "l"),
            ]),
        ],
        notes="6:30-8:00 (Wissal) : Expliquer pourquoi on ne fusionne pas les faits et comment chaque dénominateur est sécurisé."
    )

    # Diapo 7 : Synthèse des 10 KPI (Piège des moyennes)
    ppt.add_slide(
        title="5. Synthèse des 10 KPI 2025 — Le piège des moyennes globales",
        subtitle="Les chiffres consolidés paraissent proches des cibles, mais masquent de forts écarts locaux",
        table=(0.5, 1.3, 12.3, 5.5,
               ["KPI", "Indicateur", "Valeur 2025", "Cible", "Lecture analytique (désagrégation)"],
               [
                   ["KPI 1", "Atteinte du plan", f"{fmt_dec(k['KPI01_Taux_atteinte_plan_pct']['valeur'])} %", ">= 95 %", "Masque L2 à 92,75 % et le creux juin–sept (< 95 %)"],
                   ["KPI 2", "Taux de rebut", f"{fmt_dec(k['KPI02_Taux_rebut_pct']['valeur'])} %", "<= 3,0 %", "L2 atteint 3,79 % (44,3 % des rebuts usine)"],
                   ["KPI 3", "Non-conformité contrôle", f"{fmt_dec(k['KPI03_Taux_non_conformite_pct']['valeur'])} %", "<= 2,5 %", "P03 à 3,44 % et P01 à 3,05 % (79 % = 3 causes)"],
                   ["KPI 4", "Disponibilité machines", f"{fmt_dec(k['KPI04_Disponibilite_machines_pct']['valeur'])} %", ">= 90 %", "M04 chute à 86,81 % (523,4 h d'arrêt = 50,2 % du total)"],
                   ["KPI 5", "MTTR correctif", f"{fmt_dec(k['KPI05_MTTR_correctif_heures']['valeur'])} h", "<= 4,0 h", "M04 atteint 6,21 h (2 interventions en cours à part)"],
                   ["KPI 6", "Stocks sous seuil", f"{fmt_dec(k['KPI06_Couverture_sous_seuil_pct']['valeur'])} %", "<= 10 %", "2 / 15 articles en rupture au 31/12 : A02 et A15"],
                   ["KPI 7", "Rotation stock (TND)", f"{fmt_dec(k['KPI07_Rotation_stock_valeur']['valeur'])} /an", "4–10 /an", "Sur-rotation A15 (9,12) et A02 (6,72) vs sous-rotation A06"],
                   ["KPI 8/9", "Ponctualité / OTIF", f"{fmt_dec(k['KPI08_Ponctualite_commandes_pct']['valeur'])} / {fmt_dec(k['KPI09_OTIF_fournisseurs_pct']['valeur'])} %", ">= 95 / 90 %", "Écart majeur dû à F04 (44,7 %) et F07 (53,3 %)"],
                   ["KPI 10", "Erreurs données avant PQ", f"{fmt_dec(k['KPI10_Taux_erreurs_donnees_avant_pct']['valeur'])} %", "0,00 %", "28 bloquantes interceptées → 0,00 % après Power Query"],
               ],
               10.5),
        notes="8:00-9:00 (Wissal) : Faire le lien explicite avec le Chapitre 3 du cours : un dashboard global peut rassurer à tort."
    )

    # Diapo 8 : Production & Qualité
    ppt.add_slide(
        title="6. Résultats Production & Qualité : dérive estivale sur L2",
        subtitle="27,70 M pièces fabriquées sur 28,86 M planifiées | L1 & L3 > 97,4 % vs L2 à 92,75 %",
        image=(0.5, 1.3, 12.3, 4.1, os.path.join(CAP_DIR, "chart1_prod_mensuel.png")),
        blocks=[
            (0.5, 5.55, 12.3, 1.3, "FEF2F2", [
                ("Constat analytique clé (L2 : P01, P02, P03)", 12.5, True, "991B1B", "l"),
                ("De juin à septembre, l'atteinte du plan tombe sous 95 % (94,20 % en sept.) et le rebut monte à 2,99 %, tiré par la ligne L2 (3,79 % de rebut annuel).", 11, False, "1E293B", "l"),
            ]),
        ],
        notes="9:00-10:00 (Ikbel) : Commenter les deux courbes et expliquer l'impact sur les volumes livrés."
    )

    # Diapo 9 : Pareto Qualité
    ppt.add_slide(
        title="7. Qualité des lots : Pareto des causes et comparaison inter-lignes",
        subtitle="39 249 pièces défectueuses sur 1 908 238 contrôlées (2,06 %) — P03 (3,44 %) et P01 (3,05 %) hors cible",
        image=(0.5, 1.3, 12.3, 4.1, os.path.join(CAP_DIR, "chart2_lignes_qualite.png")),
        blocks=[
            (0.5, 5.55, 12.3, 1.3, "EFF6FF", [
                ("Priorisation Pareto (78,9 % des défauts sur 3 causes)", 12.5, True, "1E3A5F", "l"),
                ("Bavure moulage (37,4 %) + Épaisseur irrégulière (26,7 %) + Déformation thermique (14,8 %) appellent un réglage ciblé température/pression sur L2.", 11, False, "1E293B", "l"),
            ]),
        ],
        notes="10:00-10:45 (Ikbel) : Rappeler la distinction stricte entre taux de rebut en ligne et non-conformité sur échantillon."
    )

    # Diapo 10 : Maintenance & Machines
    ppt.add_slide(
        title="8. Maintenance & Machines : M04 concentre 50,2 % des arrêts",
        subtitle="196 pannes correctives (1 042,9 h d'arrêt) · Coût total simulé : 216 785 TND (hypothèse)",
        image=(0.5, 1.3, 12.3, 4.1, os.path.join(CAP_DIR, "chart3_maintenance_machines.png")),
        blocks=[
            (0.5, 5.55, 12.3, 1.3, "FEF3C7", [
                ("Diagnostic Maintenance (Corrélation été M04 ↔ L2)", 12.5, True, "92400E", "l"),
                ("M04 (Souffleuse S1, 2016) : 61 pannes, 523,4 h d'arrêt, dispo 86,81 %, MTTR 6,21 h, 105,8 kTND. Fuites hydrauliques et surchauffes pic en juil–août.", 11, False, "1E293B", "l"),
            ]),
        ],
        notes="10:45-11:30 (Ikbel) : Souligner la différence entre arrêt subi et révision préventive, et mentionner les 2 interventions en cours."
    )

    # Diapo 11 : Stocks & Fournisseurs
    ppt.add_slide(
        title="9. Stocks & Fournisseurs : ruptures A02/A15 et sous-performance OTIF",
        subtitle="2 articles en rupture au 31/12/2025 (13,33 % sous seuil) · OTIF global à 79,71 % (cible >= 90 %)",
        image=(0.5, 1.3, 12.3, 4.1, os.path.join(CAP_DIR, "chart4_stocks_fournisseurs.png")),
        blocks=[
            (0.5, 5.55, 12.3, 1.3, "FFFFFF", [
                ("Cause opérationnelle achats → stocks", 12.5, True, "1E3A5F", "l"),
                ("F04 (44,68 % OTIF) et F07 (53,33 % OTIF) cumulent retards et livraisons partielles sur les articles A02 (résine HDPE) et A15 (joints buse), provoquant la rupture.", 11, False, "1E293B", "l"),
            ]),
        ],
        notes="11:30-12:15 (Wissal) : Rappeler l'unité homogène TND pour la rotation globale (2,56 tours/an) et le dénominateur exact de l'OTIF."
    )

    # Diapo 12 : Démonstration du Tableau de Bord
    ppt.add_slide(
        title="10. Démonstration du Tableau de Bord Power BI (5 pages)",
        subtitle="Kit complet Power BI (M + DAX + guide PBIX) + Maquette HTML interactive opérationnelle",
        blocks=[
            (0.5, 1.35, 3.9, 2.5, "EFF6FF", [("Page 1 · Synthèse Direction", 13, True, "1E3A5F", "l"), ("5 cartes KPI, courbe planifié/fabriqué, tableau d'alertes et commentaire analytique.", 11, False, "1E293B", "l")]),
            (4.7, 1.35, 3.9, 2.5, "EFF6FF", [("Page 2 · Production & Qualité", 13, True, "1E3A5F", "l"), ("Comparaison L1/L2/L3, produits P01–P06, Pareto des causes de défauts.", 11, False, "1E293B", "l")]),
            (8.9, 1.35, 3.9, 2.5, "EFF6FF", [("Page 3 · Maintenance & Machines", 13, True, "1E3A5F", "l"), ("Classement M01–M08, MTTR, tendance mensuelle des arrêts et interventions ouvertes.", 11, False, "1E293B", "l")]),
            (0.5, 4.15, 5.9, 2.5, "F0FDFA", [("Page 4 · Stocks & Approvisionnement", 13, True, "0F766E", "l"), ("Alertes seuils/ruptures, rotation par article, OTIF par fournisseur avec info-bulles dénominateurs.", 11, False, "1E293B", "l")]),
            (6.7, 4.15, 6.1, 2.5, "FEF3C7", [("Page 5 · Qualité Données & Décisions", 13, True, "92400E", "l"), ("Audit avant/après Power Query (KPI 10), matrice d'actions et bandeau permanent « Cas fictif ».", 11, False, "1E293B", "l")]),
        ],
        notes="12:15-13:30 (Ikbel) : Basculer vers la maquette HTML interactive (Maquette_Tableau_de_Bord.html) pour montrer un filtrage sur L2 et sur F04/juillet."
    )

    # Diapo 13 : Plan d'action priorisé
    ppt.add_slide(
        title="11. Plan de recommandations priorisé (Valeur / Effort)",
        subtitle="Actions reliées aux constats 2025 · P1 (Quick wins) puis P2 (Structurants) et P3 (Gouvernance)",
        table=(0.5, 1.3, 12.3, 4.2,
               ["Priorité", "Action proposée", "Acteurs", "Délai", "KPI & cible"],
               [
                   ["P1 · Quick Win", "Listes contrôlées & champs obligatoires Excel + Power Query", "Analyste BI / Services", "1 mois", "KPI 10 = 0 % bloq."],
                   ["P1 · Urgent", "Stock sécurité A02/A15 + réallocation 40 % F04/F07 → F01/F03/F06", "Achats / Magasinier", "1–2 mois", "Ruptures 0 % ; OTIF >= 90 %"],
                   ["P2 · Structurant", "Préventif mensuel M04 (hydraulique/refroid.) + kit joints A15", "Maintenance", "3 mois", "Dispo M04 >= 92 % ; MTTR <= 4 h"],
                   ["P2 · Qualité", "5 Pourquoi + standardisation T°/pression moules L2 (P01/P03)", "Qualité / Chef L2", "2–4 mois", "Rebut L2 <= 2,8 %"],
                   ["P3 · Gouvernance", "Data owners par service, revue PDCA & loi 2004-63 (agrégats)", "Direction / Chefs", "3–6 mois", "Adoption >= 90 %"],
               ],
               10.5),
        blocks=[
            (0.5, 5.7, 12.3, 1.15, "EFF6FF", [
                ("Estimation financière pédagogique (Hypothèse à valider en réel) : Invest. 38,5 kTND + 6 kTND/an → Gain net estimé ~59,5 kTND/an (Délai ~8 mois).", 11.5, True, "1E3A5F", "l")
            ]),
        ],
        notes="13:30-14:15 (Wissal) : Présenter les 5 actions, le lien avec les constats et le caractère purement hypothétique du ROI."
    )

    # Diapo 14 : Limites, Éthique & Conclusion
    ppt.add_slide(
        title="12. Limites, conformité et conclusion générale",
        subtitle="Réponse à la problématique et perspectives de déploiement en contexte réel",
        blocks=[
            (0.5, 1.35, 5.9, 3.2, "FEF3C7", [
                ("Limites méthodologiques assumées", 13.5, True, "92400E", "l"),
                ("• Données 100 % synthétiques (graine 20250101), prix et coûts hypothétiques.", 11, False, "1E293B", "l"),
                ("• Corrélation ≠ causalité : audit mécanique requis pour confirmer M04 ↔ L2.", 11, False, "1E293B", "l"),
                ("• Réception unique simplifiée par ligne de commande fournisseur.", 11, False, "1E293B", "l"),
                ("• Loi 2004-63 (INPDP) : indicateurs agrégés par ligne/machine (sans suivi individuel).", 11, False, "1E293B", "l"),
            ]),
            (6.7, 1.35, 6.1, 3.2, "DCFCE7", [
                ("Réponse à la problématique", 13.5, True, "166534", "l"),
                ("• Un modèle en étoile alimenté par Power Query transforme des tableurs dispersés en pilotage fiable (0 % d'erreur résiduelle).", 11, False, "1E293B", "l"),
                ("• La désagrégation révèle les leviers exacts : M04 (50,2 % des arrêts), L2 (3,79 % rebut), F04/F07 (OTIF < 55 %) et ruptures A02/A15.", 11, False, "1E293B", "l"),
            ]),
            (0.5, 4.8, 12.3, 1.85, "1E3A5F", [
                ("Merci pour votre attention — Questions & Discussion", 18, True, "FFFFFF", "ctr"),
                ("Groupe TunisPack : Med Aziz Tabakh · Wissal Jaafer · Ikbel Matmati | ESEN Manouba 2026–2027", 12, False, "CBD5E1", "ctr"),
            ]),
        ],
        notes="14:15-15:00 (Med Aziz / Tous) : Rappeler les limites, la conformité INPDP, et conclure sur l'apport concret du SI décisionnel."
    )

    ppt.save(OUT_PPTX)


if __name__ == "__main__":
    main()
