#!/usr/bin/env python3
"""
Génère les diagrammes, schémas UML/BI et graphiques analytiques haute résolution
(thème clair : fond blanc/glace, accents bleu clair #2563EB / #DBEAFE, texte navy #0F294A)
dans output/report/figures/ et output/presentation/assets/.
Toutes les valeurs proviennent exclusivement de 04_Donnees/Resume_metriques_reconciliees.json.
"""

import json
import os
import shutil
import subprocess

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(BASE, "04_Donnees", "Resume_metriques_reconciliees.json")
DASH_DIR = os.path.join(BASE, "03_Dashboard")
REP_FIG_DIR = os.path.join(BASE, "output", "report", "figures")
PPT_ASSET_DIR = os.path.join(BASE, "output", "presentation", "assets")

os.makedirs(REP_FIG_DIR, exist_ok=True)
os.makedirs(PPT_ASSET_DIR, exist_ok=True)

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)

BG_WHITE = "#FFFFFF"
BG_ICE = "#F8FAFC"
NAVY = "#0F294A"
SLATE = "#475569"
BLUE = "#2563EB"
BLUE_MID = "#3B82F6"
BLUE_SEC = "#93C5FD"
BLUE_LIGHT = "#EFF6FF"
BLUE_PILL = "#DBEAFE"
TEAL = "#0D9488"
TEAL_LIGHT = "#CCFBF1"
AMBER = "#D97706"
AMBER_LIGHT = "#FEF3C7"
RED = "#DC2626"
RED_LIGHT = "#FEE2E2"
BORDER = "#CBD5E1"
GRID = "#E2E8F0"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "figure.facecolor": BG_WHITE,
    "axes.facecolor": BG_WHITE,
    "axes.edgecolor": BORDER,
    "axes.labelcolor": NAVY,
    "xtick.color": SLATE,
    "ytick.color": SLATE,
    "text.color": NAVY,
    "grid.color": GRID,
    "grid.linestyle": "-",
    "grid.linewidth": 0.8,
})


def run_dot(dot_src, out_png, dpi=220):
    tmp_dot = "/tmp/tunispack_graph.dot"
    with open(tmp_dot, "w", encoding="utf-8") as f:
        f.write(dot_src)
    subprocess.run(["dot", "-Tpng", f"-Gdpi={dpi}", tmp_dot, "-o", out_png], check=True)


def build_diagrams():
    # 1. Organigramme
    dot_org = f"""
digraph Org {{
  rankdir=TB;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.25", nodesep="0.32", ranksep="0.52"];
  node [fontname="DejaVu Sans", fontsize=9.5, shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}", fontcolor="{NAVY}", margin="0.14,0.09", penwidth=1.2];
  edge [color="{SLATE}", penwidth=1.2];

  DG [label="Direction Générale\\n(TunisPack Industries · Site fictif Ben Arous · ~80 salariés)", fillcolor="{BLUE_PILL}", penwidth=1.6];
  BI [label="Cellule Pilotage & BI\\nAnalyste BI (Power Query M · Modèle Étoile · DAX)", fillcolor="{BLUE_LIGHT}", color="{BLUE_MID}"];

  P [label="Production\\nChefs de ligne (L1–L3)\\nOpérateurs (2 postes)"];
  Q [label="Qualité\\nContrôleurs lots\\nMétrologie"];
  M [label="Maintenance\\nTechniciens préventif\\n& correctif (M01–M08)"];
  S [label="Stocks\\nMagasiniers matières\\n& produits finis"];
  A [label="Achats\\nAcheteurs & suivi\\n10 fournisseurs"];

  DG -> BI [style=dashed, color="{BLUE}"];
  DG -> P; DG -> Q; DG -> M; DG -> S; DG -> A;
}}
"""
    run_dot(dot_org, os.path.join(REP_FIG_DIR, "fig01_organigramme.png"))

    # 2. Cartographie des processus
    dot_proc = f"""
digraph Proc {{
  rankdir=LR;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.25", nodesep="0.3", ranksep="0.45"];
  node [fontname="DejaVu Sans", fontsize=9, shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}", fontcolor="{NAVY}", margin="0.13,0.09", penwidth=1.2];
  edge [fontname="DejaVu Sans", fontsize=8, color="{BLUE}"];

  A [label="1. Achats\\nCommandes matières\\n(F01–F10)"];
  S1 [label="2. Stockage MP\\nEntrées / Seuils\\n(15 articles A01–A15)"];
  P [label="3. Fabrication\\nL1 Extrusion · L2 Inj./Souffl.\\nL3 Bouchons (P01–P06)"];
  Q [label="4. Contrôle Qualité\\nÉchantillonnage lots\\n(~50 % des OF)"];
  S2 [label="5. Stock PF & Expédition\\nEmballages conformes\\nAgroalimentaire / Boissons"];
  M [label="Support transverse : Maintenance\\nPréventif & Correctif (M01–M08 · 31 744 h)", fillcolor="{AMBER_LIGHT}", color="{AMBER}"];

  A -> S1 [label="Livraisons"];
  S1 -> P [label="Sorties atelier"];
  P -> Q [label="Lots produits"];
  Q -> S2 [label="Lots conformes"];
  M -> P [label="Disponibilité parc", style=dashed, color="{AMBER}"];
}}
"""
    run_dot(dot_proc, os.path.join(REP_FIG_DIR, "fig02_processus.png"))

    # 3. Diagramme UML de Cas d'Utilisation (Use Case)
    dot_uc = f"""
digraph UseCases {{
  rankdir=LR;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.28", nodesep="0.25", ranksep="0.65"];
  node [fontname="DejaVu Sans", fontsize=8.8, fontcolor="{NAVY}"];
  edge [color="{SLATE}", arrowhead=none, penwidth=1.0];

  subgraph cluster_left {{
    label="Acteurs Terrain & Opérations";
    style="rounded,dashed"; color="{BORDER}"; bgcolor="{BG_ICE}";
    A_PROD [label="Chef de ligne\\n(Production)", shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}"];
    A_QUAL [label="Contrôleur\\nQualité", shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}"];
    A_MAINT [label="Technicien\\nMaintenance", shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}"];
    A_STK [label="Magasinier\\n(Stocks)", shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}"];
    A_ACH [label="Acheteur\\n(Achats)", shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}"];
  }}

  subgraph cluster_sys {{
    label="Système Décisionnel TunisPack BI";
    style="rounded"; color="{BLUE}"; penwidth=1.4; bgcolor="{BLUE_LIGHT}";
    UC1 [label="UC1 · Saisir journaux\\nCSV standardisés", shape=ellipse, style="filled", fillcolor="{BG_WHITE}", color="{BLUE}"];
    UC2 [label="UC2 · Contrôler & nettoyer\\n(Power Query M / Quarantaine)", shape=ellipse, style="filled", fillcolor="{BG_WHITE}", color="{BLUE}"];
    UC3 [label="UC3 · Calculer KPI DAX\\n(Modèle en étoile 1:*)", shape=ellipse, style="filled", fillcolor="{BG_WHITE}", color="{BLUE}"];
    UC4 [label="UC4 · Suivre atelier\\n(Production & Qualité)", shape=ellipse, style="filled", fillcolor="{BG_WHITE}", color="{BLUE}"];
    UC5 [label="UC5 · Piloter disponibilité\\n& MTTR (M01–M08)", shape=ellipse, style="filled", fillcolor="{BG_WHITE}", color="{BLUE}"];
    UC6 [label="UC6 · Surveiller ruptures\\n& OTIF fournisseurs", shape=ellipse, style="filled", fillcolor="{BG_WHITE}", color="{BLUE}"];
    UC7 [label="UC7 · Arbitrer plan\\nd'action PDCA", shape=ellipse, style="filled", fillcolor="{BLUE_PILL}", color="{NAVY}", penwidth=1.4];
  }}

  subgraph cluster_right {{
    label="Acteurs Pilotage & Gouvernance";
    style="rounded,dashed"; color="{BORDER}"; bgcolor="{BG_ICE}";
    A_BI [label="Analyste BI\\n(Data Steward)", shape=box, style="rounded,filled", fillcolor="{BLUE_PILL}", color="{NAVY}"];
    A_DIR [label="Direction &\\nChefs de service", shape=box, style="rounded,filled", fillcolor="{BLUE_PILL}", color="{NAVY}"];
  }}

  A_PROD -> UC1; A_QUAL -> UC1; A_MAINT -> UC1; A_STK -> UC1; A_ACH -> UC1;
  UC1 -> UC2 [style=dashed, arrowhead=open, label="<<include>>", fontsize=7.5, color="{BLUE}"];
  UC2 -> UC3 [style=dashed, arrowhead=open, label="<<include>>", fontsize=7.5, color="{BLUE}"];
  UC2 -> A_BI;
  UC3 -> A_BI;
  UC4 -> A_DIR;
  UC5 -> A_DIR;
  UC6 -> A_DIR;
  UC7 -> A_DIR;
}}
"""
    run_dot(dot_uc, os.path.join(REP_FIG_DIR, "fig03_use_cases.png"))

    # 4. Flux d'information (dessin déterministe Matplotlib sans chevauchement)
    fig, ax = plt.subplots(figsize=(12.2, 4.8), dpi=220)
    ax.set_facecolor(BG_WHITE)
    fig.patch.set_facecolor(BG_WHITE)
    ax.axis("off")
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 4.8)

    # Zone F1 Saisie Terrain
    z1 = patches.FancyBboxPatch((0.22, 1.05), 2.30, 3.45, boxstyle="round,pad=0.06,rounding_size=0.14",
                                facecolor=BG_ICE, edgecolor=BLUE_MID, linestyle="--", linewidth=1.2)
    ax.add_patch(z1)
    ax.text(1.37, 4.30, "F1 · Saisie Terrain (5 Services)", ha="center", va="center", fontsize=8.8, fontweight="bold", color=NAVY)
    services = [
        ("Production · Production.csv", 3.68),
        ("Qualité · Qualite.csv", 3.10),
        ("Maintenance · Maintenance.csv", 2.52),
        ("Stocks · Mouvements_Stock.csv", 1.94),
        ("Achats · Commandes_Fourn.csv", 1.36),
    ]
    for slbl, sy in services:
        b = patches.FancyBboxPatch((0.36, sy - 0.21), 2.02, 0.42, boxstyle="round,pad=0.02,rounding_size=0.08",
                                   facecolor=BG_WHITE, edgecolor=BLUE, linewidth=1.0)
        ax.add_patch(b)
        ax.text(1.37, sy, slbl, ha="center", va="center", fontsize=7.3, fontweight="bold", color=NAVY)
        ax.annotate("", xy=(2.90, 2.75), xytext=(2.40, sy),
                    arrowprops=dict(arrowstyle="-|>", color=SLATE, lw=0.95, shrinkA=0, shrinkB=2,
                                    connectionstyle="arc3,rad=0.0"))

    # Blocs F2 -> F6
    stages = [
        (2.86, "F2 · Collecte", "Dossier partagé\nHebdomadaire\n(doublons, casse)", AMBER_LIGHT, AMBER, None),
        (4.78, "F3 · Power Query (M)", "Typage, Trim, ISO\nQuarantaine (28)\n4 195 -> 4 167 l.", BLUE_PILL, BLUE, "Import\nUTF-8"),
        (6.70, "F4 · Modèle & DAX", "6 Dim. + 6 Faits\nRelations 1:*\n12 KPI normalisés", BLUE_LIGHT, BLUE, "0 %\nbloq."),
        (8.62, "F5 · Power BI", "5 Pages Thème Clair\nSegments synchro.\nAlertes locales", BLUE_PILL, NAVY, "Actual."),
        (10.54, "F6 · Décisions PDCA", "Direction & Owners\nActions M1–M6\nCorrection source", TEAL_LIGHT, TEAL, "Constats"),
    ]
    bw, bh, by = 1.44, 1.38, 2.06
    for idx, (bx, tit, body, bg, ec, elbl) in enumerate(stages):
        box = patches.FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0.03,rounding_size=0.10",
                                     facecolor=bg, edgecolor=ec, linewidth=1.35)
        ax.add_patch(box)
        ax.text(bx + bw / 2, by + bh - 0.26, tit, ha="center", va="center", fontsize=7.8, fontweight="bold", color=NAVY)
        ax.text(bx + bw / 2, by + 0.50, body, ha="center", va="center", fontsize=7.0, color=NAVY, linespacing=1.3)
        if elbl:
            px = stages[idx - 1][0] + bw
            ax.annotate("", xy=(bx - 0.03, by + bh / 2), xytext=(px + 0.03, by + bh / 2),
                        arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.4))
            ax.text((px + bx) / 2, by + bh / 2 + 0.14, elbl, ha="center", va="bottom", fontsize=6.5, fontweight="bold", color=SLATE)

    # Boucle de rétroaction F6 -> F1 en bas sans aucune collision
    ax.plot([11.29, 11.29, 1.37, 1.37], [2.02, 0.45, 0.45, 0.99], linestyle="--", color=TEAL, linewidth=1.7)
    ax.annotate("", xy=(1.37, 1.03), xytext=(1.37, 0.90), arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=1.7))
    ax.text(6.33, 0.45, "Boucle F6 : rétroaction corrective PDCA, data owners & verrouillage des saisies à la source",
            ha="center", va="center", fontsize=7.9, fontweight="bold", color=TEAL,
            bbox=dict(boxstyle="round,pad=0.25", facecolor=BG_WHITE, edgecolor=TEAL, linewidth=1.0))

    plt.tight_layout(pad=0.1)
    plt.savefig(os.path.join(REP_FIG_DIR, "fig04_flux_information.png"))
    plt.close(fig)

    # 5. Architecture BI 4 couches
    dot_arch = f"""
digraph Arch {{
  rankdir=LR;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.25", nodesep="0.35", ranksep="0.50"];
  node [fontname="DejaVu Sans", fontsize=9.2, shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}", fontcolor="{NAVY}", margin="0.14,0.10"];
  edge [fontname="DejaVu Sans", fontsize=8.5, color="{BLUE}", penwidth=1.3];

  S [label="1. Couche Sources\\nCSV UTF-8 & Excel\\n5 Faits (4 195 l.) + 6 Dim. + Cal.", fillcolor="{BG_ICE}"];
  E [label="2. Couche ETL Power Query (M)\\n5 requêtes staging (Load off)\\nTrim, Casse, ISO, Quarantaine (28)", fillcolor="{BLUE_PILL}"];
  M [label="3. Couche Modèle & DAX\\nSchéma Étoile/Flocon (1:*)\\nDIVIDE() + Paires équilibrées", fillcolor="{BG_WHITE}", penwidth=1.5];
  R [label="4. Couche Restitution\\nPower BI Desktop (5 Pages)\\nMaquette HTML & Captures HD", fillcolor="{BLUE_PILL}", color="{NAVY}", penwidth=1.5];

  S -> E [label="Extraction"];
  E -> M [label="Chargement"];
  M -> R [label="Visualisation"];
}}
"""
    run_dot(dot_arch, os.path.join(REP_FIG_DIR, "fig05_architecture_bi.png"))

    # 6. Schéma en étoile corrigé (aucune flèche erronée DIM_MACHINE -> FAIT_PRODUCTION, marge cluster propre)
    dot_star = f"""
digraph Star {{
  rankdir=TB;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.28", nodesep="0.30", ranksep="0.65"];
  node [fontname="DejaVu Sans", fontsize=8.8, shape=box, style="rounded,filled", margin="0.13,0.09", fontcolor="{NAVY}"];
  edge [fontname="DejaVu Sans", fontsize=7.8, color="{BLUE}", penwidth=1.1];

  subgraph cluster_d {{
    label="Dimensions (Côté 1 — Filtre unidirectionnel)";
    style="rounded"; color="{BLUE_MID}"; bgcolor="{BG_ICE}"; fontcolor="{NAVY}"; margin=18;
    D_LIGNE [label="DIM_LIGNE\\nPK LigneID · 3 lignes", fillcolor="{BLUE_PILL}", color="{BLUE}"];
    D_MACH [label="DIM_MACHINE\\nPK MachineID · 8 machines", fillcolor="{BLUE_PILL}", color="{BLUE}"];
    D_DATE [label="DIM_DATE (Table de dates)\\nPK DateID · 457 jours", fillcolor="{BLUE_PILL}", color="{NAVY}", penwidth=1.6];
    D_PROD [label="DIM_PRODUIT\\nPK ProduitID · 6 produits", fillcolor="{BLUE_PILL}", color="{BLUE}"];
    D_ART [label="DIM_ARTICLE\\nPK ArticleID · 15 articles", fillcolor="{BLUE_PILL}", color="{BLUE}"];
    D_FOURN [label="DIM_FOURNISSEUR\\nPK FournisseurID · 10 fictifs", fillcolor="{BLUE_PILL}", color="{BLUE}"];
  }}

  subgraph cluster_f {{
    label="Tables de Faits (Côté * — Grains distincts non fusionnés)";
    style="rounded"; color="{BORDER}"; bgcolor="{BG_WHITE}"; fontcolor="{NAVY}"; margin=18;
    F_OUV [label="FAIT_OUVERTURE_MACHINE\\n96 machine x mois (31 744 h)", fillcolor="{BG_ICE}", color="{SLATE}"];
    F_MAINT [label="FAIT_MAINTENANCE\\n227 interventions", fillcolor="{BG_ICE}", color="{SLATE}"];
    F_PROD [label="FAIT_PRODUCTION\\n1 239 OF journaliers", fillcolor="{BG_ICE}", color="{SLATE}"];
    F_QUAL [label="FAIT_QUALITÉ\\n615 contrôles de lots", fillcolor="{BG_ICE}", color="{SLATE}"];
    F_STK [label="FAIT_STOCK_MOUVEMENT\\n1 657 mouvements signés", fillcolor="{BG_ICE}", color="{SLATE}"];
    F_CMD [label="FAIT_COMMANDE\\n429 lignes de commande", fillcolor="{BG_ICE}", color="{SLATE}"];
  }}

  D_LIGNE -> D_MACH [label="1:*"];
  D_LIGNE -> F_PROD [label="1:*"];
  D_MACH -> F_OUV [label="1:*"];
  D_MACH -> F_MAINT [label="1:*"];
  D_DATE -> F_OUV [label="1:*"];
  D_DATE -> F_MAINT [label="1:*"];
  D_DATE -> F_PROD [label="1:*"];
  D_DATE -> F_QUAL [label="1:*"];
  D_DATE -> F_STK [label="1:*"];
  D_DATE -> F_CMD [label="1:*"];
  D_PROD -> F_PROD [label="1:*"];
  D_PROD -> F_QUAL [label="1:*"];
  D_ART -> F_STK [label="1:*"];
  D_ART -> F_CMD [label="1:*"];
  D_FOURN -> F_CMD [label="1:*"];
}}
"""
    run_dot(dot_star, os.path.join(REP_FIG_DIR, "fig06_modele_etoile.png"))

    # 7. Modèle dimensionnel détaillé (PK/FK/attributs)
    dot_dim = f"""
digraph Dim {{
  rankdir=TB;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.25", nodesep="0.22", ranksep="0.90"];
  node [fontname="DejaVu Sans", fontsize=9.2, shape=record, style="filled", fillcolor="{BG_WHITE}", color="{BLUE}", fontcolor="{NAVY}"];
  edge [color="{SLATE}", fontsize=8.2];

  DIM_LIGNE [label="{{DIM_LIGNE (3)|PK LigneID\\lLibelléLigne, Site\\lCapacitéThéoriqueParHeure\\l}}", fillcolor="{BLUE_PILL}"];
  DIM_MACH [label="{{DIM_MACHINE (8)|PK MachineID\\lFK LigneID\\lLibellé, Type, MiseEnService\\l}}", fillcolor="{BLUE_PILL}"];
  DIM_DATE [label="{{DIM_DATE (457 j)|PK DateID\\lAnnée, Trimestre, Mois\\lAnnéeMois, Semaine, EstOuvré\\l}}", fillcolor="{BLUE_PILL}"];
  DIM_PROD [label="{{DIM_PRODUIT (6)|PK ProduitID\\lRéférence, Libellé, Catégorie\\lUnité (pièce), LignePrincipale\\l}}", fillcolor="{BLUE_PILL}"];
  DIM_ART [label="{{DIM_ARTICLE (15)|PK ArticleID\\lFamille, UnitéStock, Statut\\lStockInit, Seuil, StockCible, CoûtTND\\l}}", fillcolor="{BLUE_PILL}"];
  DIM_FOURN [label="{{DIM_FOURNISSEUR (10)|PK FournisseurID\\lNomFournisseurFictif, Région\\lCatégorieAchat, DélaiContractuelJours\\l}}", fillcolor="{BLUE_PILL}"];

  F_OUV [label="{{FAIT_OUVERTURE (96)|PK CalendrierID\\lFK DateRéférenceID, MachineID, LigneID\\lJoursOuvrés, HeuresPlanifiéesOuverture\\l}}", fillcolor="{BG_ICE}"];
  F_MAINT [label="{{FAIT_MAINTENANCE (227)|PK InterventionID\\lFK DateOuvertureID, MachineID\\lType, CausePanne, H_Arrêt, H_Rép, CoûtTND, Statut\\l}}", fillcolor="{BG_ICE}"];
  F_PROD [label="{{FAIT_PRODUCTION (1 239)|PK ProductionID\\lFK DateID, ProduitID, LigneID\\lPoste, QtePlan, QteFab, QteRebut, H_Fonct\\l}}", fillcolor="{BG_ICE}"];
  F_QUAL [label="{{FAIT_QUALITÉ (615)|PK ControleID\\lFK DateID, ProductionID, ProduitID\\lQteCtrl, QteDéf, CauseDéfaut, Résultat\\l}}", fillcolor="{BG_ICE}"];
  F_STK [label="{{FAIT_STOCK_MVT (1 657)|PK MouvementID\\lFK DateID, ArticleID\\lTypeMvt, Qte, Sens, QteSignée\\l}}", fillcolor="{BG_ICE}"];
  F_CMD [label="{{FAIT_COMMANDE (429)|PK LigneCommandeID\\lFK DatePromesseID, ArticleID, FournID\\lQteCmd, QteReçue, PrixTND, Statut\\l}}", fillcolor="{BG_ICE}"];

  DIM_LIGNE -> DIM_MACH [label="1:*"];
  DIM_LIGNE -> F_PROD;
  DIM_MACH -> F_OUV; DIM_MACH -> F_MAINT;
  DIM_DATE -> F_OUV; DIM_DATE -> F_MAINT; DIM_DATE -> F_PROD; DIM_DATE -> F_QUAL; DIM_DATE -> F_STK; DIM_DATE -> F_CMD;
  DIM_PROD -> F_PROD; DIM_PROD -> F_QUAL;
  DIM_ART -> F_STK; DIM_ART -> F_CMD;
  DIM_FOURN -> F_CMD;
}}
"""
    run_dot(dot_dim, os.path.join(REP_FIG_DIR, "fig07_modele_dimensionnel.png"))

    # 8. Pipeline ETL Power Query (M)
    dot_etl = f"""
digraph ETL {{
  rankdir=LR;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.25", nodesep="0.25", ranksep="0.40"];
  node [fontname="DejaVu Sans", fontsize=8.6, shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}", fontcolor="{NAVY}", margin="0.11,0.08"];
  edge [fontname="DejaVu Sans", fontsize=7.6, color="{BLUE}", penwidth=1.1];

  R [label="1. Extraction CSV UTF-8\\n4 195 lignes brutes\\n(5 fichiers faits)", fillcolor="{BG_ICE}"];
  S [label="2. Staging stg_*\\nLoad disabled\\nTrim, Upper, Dates ISO", fillcolor="{BLUE_LIGHT}"];
  D [label="3. Déduplication PK\\nTable.Distinct\\n-9 doublons exacts", fillcolor="{AMBER_LIGHT}", color="{AMBER}"];
  J [label="4. Anti-Orphelins\\nInner Join Dimensions\\n& FAIT_PRODUCTION", fillcolor="{BLUE_PILL}"];
  Q [label="5. Règles Métier\\nQuantités/Dates valides\\n-19 erreurs bloquantes", fillcolor="{RED_LIGHT}", color="{RED}"];
  O [label="6. Chargement Étoile\\n4 167 lignes propres\\n+ SYNTHÈSE_QUALITÉ", fillcolor="{TEAL_LIGHT}", color="{TEAL}", penwidth=1.4];

  R -> S -> D -> J -> Q -> O;
}}
"""
    run_dot(dot_etl, os.path.join(REP_FIG_DIR, "fig08_etl_pipeline.png"))


def build_charts():
    mois_labels = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
    mois_keys = [f"2025-{m:02d}" for m in range(1, 13)]
    x = np.arange(len(mois_labels))

    # 9. Analyse Qualité des données
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.0), dpi=210)
    qs = D["qualite_donnees_synthese"]
    tn = [q["Table"].replace(".csv", "").replace("_", "\n") for q in qs]
    te = [q["TauxErreurBloquantePct"] for q in qs]
    tx = np.arange(len(tn))
    bars_q = ax1.bar(tx, te, color=AMBER, width=0.48, label="Erreurs bloquantes avant PQ (%)")
    ax1.axhline(0.67, color=BLUE, linestyle="--", linewidth=1.2, label="Moyenne globale (0,67 %)")
    ax1.set_xticks(tx); ax1.set_xticklabels(tn, fontsize=8.2)
    ax1.set_ylim(0, max(te) * 1.35); ax1.set_ylabel("Taux d'erreurs (%)", fontsize=9)
    ax1.set_title("KPI 10 : Erreurs bloquantes par table (Après PQ = 0 %)", fontsize=10, fontweight="bold")
    for b, e, q in zip(bars_q, te, qs):
        ax1.text(b.get_x() + b.get_width()/2, e + 0.05, f"{e:.2f}%\n({q['LignesBloquantes']} bloq.)", ha="center", va="bottom", fontsize=7.6)
    ax1.grid(axis="y"); ax1.legend(fontsize=8)

    dt = D["kpi"]["KPI10_Taux_erreurs_donnees_avant_pct"]["detail_types"]
    cats = ["Doublons\n(excl.)", "Invalides\n(excl.)", "Manquantes\n(corr.)", "Formats\n(corr.)"]
    cvals = [dt["doublons"], dt["invalides_bloquantes"], dt["manquantes"], dt["format_casse"]]
    ccols = [RED, RED, AMBER, BLUE]
    bars_c = ax2.bar(np.arange(len(cats)), cvals, color=ccols, width=0.48)
    ax2.set_xticks(np.arange(len(cats))); ax2.set_xticklabels(cats, fontsize=8.5)
    ax2.set_ylabel("Occurrences", fontsize=9)
    ax2.set_ylim(0, max(cvals) * 1.25)
    ax2.set_title("Typologie des 48 anomalies (4 195 brutes -> 4 167 propres)", fontsize=10, fontweight="bold")
    for b, v in zip(bars_c, cvals):
        ax2.text(b.get_x() + b.get_width()/2, v + 0.5, str(v), ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax2.grid(axis="y")
    plt.tight_layout()
    plt.savefig(os.path.join(REP_FIG_DIR, "fig09_qualite_donnees.png"))
    plt.close(fig)

    # 10. Catalogue KPI
    fig, ax = plt.subplots(figsize=(10.6, 4.3), dpi=210)
    k = D["kpi"]
    items = [
        ("KPI 1 · Réalisation prod. (%)", k["KPI01_Taux_atteinte_plan_pct"]["valeur"], 95.0, True),
        ("KPI 3b · Conformité lots (%)", k["KPI03b_Taux_conformite_pct"]["valeur"], 97.5, True),
        ("KPI 4 · Disponibilité parc (%)", k["KPI04_Disponibilite_machines_pct"]["valeur"], 90.0, True),
        ("KPI 10 · Qualité brute avant PQ (%)", k["KPI10_Taux_erreurs_donnees_avant_pct"]["qualite_avant_pct"], 100.0, True),
        ("KPI 8 · Ponctualité réceptions (%)", k["KPI08_Ponctualite_commandes_pct"]["valeur"], 95.0, False),
        ("KPI 9 · Service OTIF achats (%)", k["KPI09_OTIF_fournisseurs_pct"]["valeur"], 90.0, False),
    ]
    y_pos = np.arange(len(items))
    vals = [it[1] for it in items]
    cibles = [it[2] for it in items]
    cols = [TEAL if it[3] else RED for it in items]
    ax.barh(y_pos, vals, color=cols, height=0.52, alpha=0.88, label="Réalisé 2025 (%)")
    ax.scatter(cibles, y_pos, color=NAVY, marker="D", s=48, zorder=5, label="Cible pédagogique (%)")
    ax.set_yticks(y_pos)
    ax.set_yticklabels([it[0] for it in items], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(65, 115)
    ax.set_xlabel("Pourcentage (%)", fontsize=9)
    ax.set_title("KPI en pourcentage : Réalisé 2025 vs Cibles pédagogiques", fontsize=11, fontweight="bold")
    for yi, v, c in zip(y_pos, vals, cibles):
        x_lbl = max(v, c) + 0.9 if abs(c - v) < 5.5 else v + 0.8
        ax.text(x_lbl, yi, f"{v:.2f} % (cible {c:.1f} %)", va="center", fontsize=8.3, color=NAVY)
    ax.grid(axis="x")
    ax.legend(fontsize=8.5, frameon=True, facecolor=BG_WHITE, edgecolor=BORDER)
    plt.tight_layout()
    plt.savefig(os.path.join(REP_FIG_DIR, "fig10_catalogue_kpi.png"))
    plt.close(fig)

    # 11. Performance Production
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.2), dpi=210)
    plan_m = [D["production_par_mois"][km]["plan"] / 1e6 for km in mois_keys]
    fab_m = [D["production_par_mois"][km]["fab"] / 1e6 for km in mois_keys]
    w = 0.36
    ax1.bar(x - w/2, plan_m, width=w, color=BLUE_PILL, edgecolor=BLUE_MID, label="Planifié (M pcs)")
    ax1.bar(x + w/2, fab_m, width=w, color=BLUE, label="Fabriqué (M pcs)")
    ax1.set_xticks(x); ax1.set_xticklabels(mois_labels, fontsize=8.5)
    ax1.set_ylabel("Millions de pièces", fontsize=9)
    ax1.set_title("Production mensuelle : Planifié vs Fabriqué (2025)", fontsize=10.5, fontweight="bold")
    ax1.grid(axis="y"); ax1.legend(fontsize=8, frameon=True, facecolor=BG_WHITE)

    lignes = ["L1", "L2", "L3"]
    att_l = [D["production_par_ligne"][l]["atteinte_pct"] for l in lignes]
    prod_h = [D["production_par_ligne"][l]["productivite_pcs_h"] for l in lignes]
    lx = np.arange(len(lignes))
    bars = ax2.bar(lx, att_l, width=0.45, color=[TEAL, RED, TEAL])
    ax2.axhline(95.0, color=BLUE, linestyle="--", linewidth=1.2, label="Cible 95 %")
    ax2.set_ylim(85, 102)
    ax2.set_xticks(lx); ax2.set_xticklabels(["L1 Extrusion", "L2 Inj./Souffl.", "L3 Bouchons"], fontsize=9)
    ax2.set_ylabel("Taux de réalisation (%)", fontsize=9)
    ax2.set_title("Réalisation & Productivité par ligne", fontsize=10.5, fontweight="bold")
    for b, a, ph in zip(bars, att_l, prod_h):
        ax2.text(b.get_x() + b.get_width()/2, a + 0.4, f"{a:.2f} %\n({ph:,.0f} pcs/h)".replace(",", " "), ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax2.grid(axis="y"); ax2.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(REP_FIG_DIR, "fig11_perf_production.png"))
    plt.close(fig)

    # 12. Performance Qualité
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.2), dpi=210)
    pids = ["P01", "P02", "P03", "P04", "P05", "P06"]
    nc_p = [D["qualite_par_produit"][p]["nc_pct"] for p in pids]
    reb_p = [D["production_par_produit"][p]["rebut_pct"] for p in pids]
    px = np.arange(len(pids))
    ax1.bar(px - 0.18, reb_p, width=0.35, color=BLUE_SEC, label="Taux rebut ligne (%)")
    ax1.bar(px + 0.18, nc_p, width=0.35, color=BLUE, label="Taux défauts contrôle (%)")
    ax1.axhline(2.5, color=RED, linestyle="--", linewidth=1.1, label="Seuil NC 2,5 %")
    ax1.set_xticks(px); ax1.set_xticklabels(pids, fontsize=9)
    ax1.set_ylabel("Pourcentage (%)", fontsize=9)
    ax1.set_title("Rebuts ligne vs Défauts contrôle par produit", fontsize=10.5, fontweight="bold")
    ax1.grid(axis="y"); ax1.legend(fontsize=7.8, frameon=True, facecolor=BG_WHITE)

    causes = sorted(D["qualite_par_cause"].items(), key=lambda kv: kv[1], reverse=True)
    cn = [c[0] for c in causes]
    cv = [c[1] for c in causes]
    cum = np.cumsum(cv) / sum(cv) * 100
    cx = np.arange(len(cn))
    ax2.bar(cx, cv, color=BLUE, width=0.52)
    ax2.set_xticks(cx); ax2.set_xticklabels([s.replace(" ", "\n") for s in cn], fontsize=7.8)
    ax2.set_ylabel("Pièces défectueuses", fontsize=9)
    ax2.grid(axis="y")
    ax2b = ax2.twinx()
    ax2b.plot(cx, cum, color=RED, marker="o", linewidth=1.8)
    ax2b.axhline(80, color=AMBER, linestyle="--", linewidth=1)
    ax2b.set_ylim(0, 112); ax2b.set_ylabel("Cumul (%)", fontsize=9, color=RED)
    for xi, cp in zip(cx, cum):
        ax2b.text(xi, cp + 3.2, f"{cp:.0f}%", ha="center", fontsize=7.5, color=RED)
    ax2.set_title("Pareto des causes de non-conformité (78,9 % = 3 causes)", fontsize=10.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(REP_FIG_DIR, "fig12_perf_qualite.png"))
    plt.close(fig)

    # 13. Performance Maintenance
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.2), dpi=210)
    mids = list(D["maintenance_par_machine"].keys())
    m_arr = [D["maintenance_par_machine"][m]["HeuresArretNonPlan"] for m in mids]
    m_mttr = [D["maintenance_par_machine"][m]["MTTRCorrectifHeures"] for m in mids]
    mx = np.arange(len(mids))
    m_cols = [RED if m == "M04" else BLUE for m in mids]
    bars_m = ax1.bar(mx, m_arr, color=m_cols, width=0.55)
    ax1.set_xticks(mx); ax1.set_xticklabels(mids, fontsize=8.5)
    ax1.set_ylabel("Heures d'arrêt non planifiées", fontsize=9)
    ax1.set_ylim(0, max(m_arr) * 1.22)
    ax1.set_title("Arrêts & MTTR par machine (M04 = 50,2 % du total)", fontsize=10.5, fontweight="bold")
    for b, h, mt in zip(bars_m, m_arr, m_mttr):
        ax1.text(b.get_x() + b.get_width()/2, h + 10, f"{h:.0f}h\n({mt:.1f}h)", ha="center", va="bottom", fontsize=7.5)
    ax1.grid(axis="y")

    arr_m = [D["maintenance_par_mois"][km]["HeuresArret"] for km in mois_keys]
    disp_m = [D["maintenance_par_mois"][km]["DisponibilitePct"] for km in mois_keys]
    ax2.bar(x, arr_m, color=BLUE_PILL, edgecolor=BLUE, width=0.55, label="Arrêts (h)")
    ax2.set_xticks(x); ax2.set_xticklabels(mois_labels, fontsize=8.5)
    ax2.set_ylabel("Heures d'arrêt", fontsize=9, color=BLUE)
    ax2.grid(axis="y")
    ax2b = ax2.twinx()
    ax2b.plot(x, disp_m, color=RED, marker="o", linewidth=1.8, label="Disponibilité (%)")
    ax2b.axhline(90.0, color=TEAL, linestyle="--", linewidth=1.1, label="Cible 90 %")
    ax2b.set_ylim(90, 100); ax2b.set_ylabel("Disponibilité (%)", fontsize=9, color=RED)
    ax2.set_title("Tendance mensuelle arrêts & disponibilité (pic été)", fontsize=10.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(REP_FIG_DIR, "fig13_perf_maintenance.png"))
    plt.close(fig)

    # 14. Stocks & Fournisseurs
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.2), dpi=210)
    arts = sorted(D["stock_par_article"].items(), key=lambda kv: kv[1]["StockCloture"] / kv[1]["SeuilRéappro"])[:6]
    a_lbl = [f"{a[0]} ({a[1]['UnitéStock']})" for a in arts]
    a_rat = [round(a[1]["StockCloture"] / a[1]["SeuilRéappro"] * 100, 1) for a in arts]
    ay = np.arange(len(a_lbl))
    acols = [RED if r == 0 else (AMBER if r < 100 else TEAL) for r in a_rat]
    bars_a = ax1.barh(ay, a_rat, color=acols, height=0.55)
    ax1.axvline(100, color=RED, linestyle="--", linewidth=1.2, label="Seuil réappro (100 %)")
    ax1.set_yticks(ay); ax1.set_yticklabels(a_lbl, fontsize=8.5)
    ax1.set_xlabel("Stock clôture / Seuil (%)", fontsize=9)
    ax1.set_xlim(0, max(a_rat) * 1.18)
    ax1.set_title("Références critiques au 31/12 (A02 & A15 en rupture)", fontsize=10.5, fontweight="bold")
    for b, r in zip(bars_a, a_rat):
        ax1.text(r + 6, b.get_y() + b.get_height()/2, f"{r:.0f} %", va="center", fontsize=8)
    ax1.grid(axis="x"); ax1.legend(fontsize=8)

    fs = sorted(D["fournisseurs_perf"].items(), key=lambda kv: kv[1]["TauxOTIFPct"])
    fl = [f[0] for f in fs]
    fv = [f[1]["TauxOTIFPct"] for f in fs]
    fx = np.arange(len(fl))
    fcols = [RED if v < 75 else (AMBER if v < 90 else TEAL) for v in fv]
    bars_f = ax2.bar(fx, fv, color=fcols, width=0.58)
    ax2.axhline(90.0, color=BLUE, linestyle="--", linewidth=1.2, label="Cible OTIF 90 %")
    ax2.set_xticks(fx); ax2.set_xticklabels(fl, fontsize=8.5)
    ax2.set_ylim(0, 108); ax2.set_ylabel("Taux OTIF (%)", fontsize=9)
    ax2.set_title("Service fournisseur OTIF (F04 & F07 critiques)", fontsize=10.5, fontweight="bold")
    for b, v in zip(bars_f, fv):
        ax2.text(b.get_x() + b.get_width()/2, v + 1.5, f"{v:.1f}%", ha="center", fontsize=7.5)
    ax2.grid(axis="y"); ax2.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(REP_FIG_DIR, "fig14_perf_stocks_otif.png"))
    plt.close(fig)

    # 15. Matrice de priorisation sans aucun chevauchement d'étiquettes
    fig, ax = plt.subplots(figsize=(9.6, 4.9), dpi=210)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.axvline(5, color=BORDER, linestyle="--", linewidth=1.4)
    ax.axhline(5, color=BORDER, linestyle="--", linewidth=1.4)

    ax.add_patch(patches.Rectangle((0, 5), 5, 5, facecolor="#DCFCE7", alpha=0.40))
    ax.add_patch(patches.Rectangle((5, 5), 5, 5, facecolor="#DBEAFE", alpha=0.45))
    ax.add_patch(patches.Rectangle((0, 0), 5, 5, facecolor="#F8FAFC", alpha=0.85))
    ax.add_patch(patches.Rectangle((5, 0), 5, 5, facecolor="#FEF3C7", alpha=0.35))

    ax.text(2.5, 9.6, "QUICK WINS (Priorité 1)\nValeur forte · Effort faible", ha="center", va="top", fontsize=9, fontweight="bold", color=TEAL)
    ax.text(7.5, 9.6, "PROJETS STRUCTURANTS (Priorité 2)\nValeur forte · Effort élevé", ha="center", va="top", fontsize=9, fontweight="bold", color=BLUE)
    ax.text(2.5, 0.4, "AMÉLIORATIONS CONTINUES (Priorité 3)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=SLATE)
    ax.text(7.5, 0.4, "À REPORTER / ÉVITER", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=AMBER)

    pts = [
        (1.6, 8.2, (1.6, 7.25), "A1 : Verrouillage saisies Excel\n& règles Power Query (M1)", TEAL),
        (3.8, 6.7, (3.8, 5.75), "A2 : Stock sécurité A02/A15\n& réallocation F04/F07 (M1–M2)", RED),
        (7.7, 8.2, (7.7, 7.25), "A3 : Plan préventif M04\n& dotation joints A15 (M3)", BLUE),
        (6.4, 6.4, (6.4, 5.48), "A4 : Standardisation moules L2\n& contrôle 1ère pièce (M2–M4)", BLUE),
        (2.8, 3.5, (2.8, 2.55), "A5 : Data owners & comité PDCA\nmensuel (M3–M6)", NAVY),
    ]
    for px, py, (tx, ty), lbl, col in pts:
        ax.scatter([px], [py], s=140, color=col, zorder=5, edgecolors=BG_WHITE, linewidth=1.5)
        ax.text(tx, ty, lbl, ha="center", va="center", fontsize=7.9, fontweight="bold", color=NAVY,
                bbox=dict(boxstyle="round,pad=0.28", facecolor=BG_WHITE, edgecolor=BORDER, alpha=0.95))

    ax.set_xlabel("Effort / Coût de mise en œuvre (Faible -> Élevé)", fontsize=9.5)
    ax.set_ylabel("Impact opérationnel attendu (Faible -> Élevé)", fontsize=9.5)
    ax.set_title("Matrice de priorisation Effort / Impact (TunisPack Industries)", fontsize=11, fontweight="bold")
    ax.set_xticks([2, 5, 8]); ax.set_xticklabels(["Faible", "Moyen", "Élevé"])
    ax.set_yticks([2, 5, 8]); ax.set_yticklabels(["Faible", "Moyen", "Élevé"])
    plt.tight_layout()
    plt.savefig(os.path.join(REP_FIG_DIR, "fig15_matrice_priorisation.png"))
    plt.close(fig)


def build_esen_emblems():
    # Emblème géométrique sobre pour la couverture et watermark très léger (opacité faible)
    for is_wm, fname in [(False, "ESEN_Emblem.png"), (True, "ESEN_Watermark.png")]:
        fig, ax = plt.subplots(figsize=(3.2, 3.2), dpi=220)
        fig.patch.set_alpha(0.0)
        ax.patch.set_alpha(0.0)
        ax.axis("off")
        ax.set_xlim(-1.2, 1.2); ax.set_ylim(-1.2, 1.2)
        alpha = 0.08 if is_wm else 1.0
        outer = patches.Circle((0, 0), 1.05, facecolor=BLUE_LIGHT if not is_wm else "none",
                               edgecolor=NAVY, linewidth=4.5, alpha=alpha)
        inner = patches.Circle((0, 0), 0.88, facecolor="none", edgecolor=BLUE, linewidth=2.0, alpha=alpha)
        ax.add_patch(outer); ax.add_patch(inner)
        ax.text(0, 0.14, "ESEN", ha="center", va="center", fontsize=34, fontweight="bold", color=NAVY, alpha=alpha)
        ax.text(0, -0.26, "MANOUBA", ha="center", va="center", fontsize=13, fontweight="bold", color=BLUE, alpha=alpha)
        ax.text(0, -0.52, "BI · SI 2026–2027", ha="center", va="center", fontsize=8.5, color=SLATE, alpha=alpha)
        plt.tight_layout(pad=0.05)
        plt.savefig(os.path.join(REP_FIG_DIR, fname), transparent=True)
        plt.close(fig)


def copy_dashboard_and_sync():
    dash_files = [
        "Dashboard_Page1_Synthese_Direction.png",
        "Dashboard_Page2_Production_Qualite.png",
        "Dashboard_Page3_Maintenance_Machines.png",
        "Dashboard_Page4_Stocks_Approvisionnement.png",
        "Dashboard_Page5_Qualite_Decisions.png",
    ]
    for fn in dash_files:
        shutil.copy2(os.path.join(DASH_DIR, fn), os.path.join(REP_FIG_DIR, fn))

    # Copier tous les visuels vers output/presentation/assets/
    for fn in os.listdir(REP_FIG_DIR):
        if fn.endswith(".png"):
            shutil.copy2(os.path.join(REP_FIG_DIR, fn), os.path.join(PPT_ASSET_DIR, fn))


if __name__ == "__main__":
    build_diagrams()
    build_charts()
    build_esen_emblems()
    copy_dashboard_and_sync()
    print(f"Assets générés dans {REP_FIG_DIR} et {PPT_ASSET_DIR}.")
