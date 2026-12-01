#!/usr/bin/env python3
"""
Génère l'ensemble des diagrammes et graphiques de performance STRICTEMENT EN THÈME CLAIR
(Light Theme : fond #FFFFFF / #F8FAFC, texte #172B4D / #64748B, bleu #2563EB / #60A5FA / #DBEAFE,
vert #16A34A, ambre #D97706, rouge #DC2626, bordures #E2E8F0).
Aucun fond noir ou bleu foncé (dark navy) n'est utilisé.
"""

import json
import os
import subprocess

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(BASE, "04_Donnees", "Resume_metriques_reconciliees.json")
VIS_DIR = os.path.join(BASE, "05_Documentation", "Visuels_Light")
DASH_DIR = os.path.join(BASE, "03_Dashboard")

os.makedirs(VIS_DIR, exist_ok=True)
os.makedirs(DASH_DIR, exist_ok=True)

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)

BG_WHITE = "#FFFFFF"
BG_SEC = "#F8FAFC"
TEXT_MAIN = "#172B4D"
TEXT_SEC = "#64748B"
BLUE = "#2563EB"
BLUE_SEC = "#60A5FA"
BLUE_LIGHT = "#DBEAFE"
GREEN = "#16A34A"
AMBER = "#D97706"
RED = "#DC2626"
BORDER = "#E2E8F0"
SEP = "#F1F5F9"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "figure.facecolor": BG_WHITE,
    "axes.facecolor": BG_WHITE,
    "axes.edgecolor": BORDER,
    "axes.labelcolor": TEXT_MAIN,
    "xtick.color": TEXT_SEC,
    "ytick.color": TEXT_SEC,
    "text.color": TEXT_MAIN,
    "grid.color": SEP,
    "grid.linestyle": "-",
    "grid.linewidth": 0.9,
})


def run_dot(dot_src, out_png, dpi=190):
    tmp_dot = "/tmp/graph_light.dot"
    with open(tmp_dot, "w", encoding="utf-8") as f:
        f.write(dot_src)
    subprocess.run(["dot", "-Tpng", f"-Gdpi={dpi}", tmp_dot, "-o", out_png], check=True)


def build_all_diagrams():
    # 1. Organigramme de l'entreprise
    dot_org = f"""
digraph Org {{
  rankdir=TB;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.25", nodesep="0.3", ranksep="0.5"];
  node [fontname="DejaVu Sans", fontsize=9.5, shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}", fontcolor="{TEXT_MAIN}", margin="0.14,0.09"];
  edge [color="{TEXT_SEC}", penwidth=1.2];

  DG [label="Direction Générale\\n(Site fictif Ben Arous · ~80 salariés)", fillcolor="{BLUE_LIGHT}", penwidth=1.6];
  BI [label="Cellule Pilotage & BI\\nAnalyste BI (Consolidation Power Query / Power BI)", fillcolor="{BG_SEC}", color="{BLUE_SEC}"];

  P [label="Service Production\\nChefs de ligne (L1, L2, L3)\\nOpérateurs (2 postes)"];
  Q [label="Service Qualité\\nContrôleurs qualité lots\\n& Métrologie"];
  M [label="Service Maintenance\\nTechniciens préventif\\n& correctif (M01–M08)"];
  S [label="Service Stocks\\nMagasiniers matières\\n& produits finis"];
  A [label="Service Achats\\nAcheteurs & suivi\\n10 fournisseurs"];

  DG -> BI [style=dashed, color="{BLUE}"];
  DG -> P; DG -> Q; DG -> M; DG -> S; DG -> A;
}}
"""
    run_dot(dot_org, os.path.join(VIS_DIR, "01_Organigramme_TunisPack.png"))

    # 2. Cartographie des processus industriels
    dot_proc = f"""
digraph Proc {{
  rankdir=LR;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.25", nodesep="0.3", ranksep="0.45"];
  node [fontname="DejaVu Sans", fontsize=9, shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}", fontcolor="{TEXT_MAIN}", margin="0.13,0.09"];
  edge [fontname="DejaVu Sans", fontsize=8, color="{BLUE}"];

  A [label="1. Achats\\nCommandes matières\\n(10 fournisseurs)"];
  S1 [label="2. Réception & Stock MP\\nEntrées / seuils\\n(15 références)"];
  P [label="3. Fabrication\\nL1 Extrusion · L2 Inj./Souffl.\\nL3 Bouchonnerie (6 produits)"];
  Q [label="4. Contrôle Qualité\\nÉchantillonnage lots\\n(50 % des OF)"];
  S2 [label="5. Stock PF & Expédition\\nEmballages conformes\\nAgroalimentaire / Boissons"];
  M [label="Processus Support : Maintenance\\nPréventif trimestriel & Correctif (8 machines)", fillcolor="{BG_SEC}", color="{AMBER}"];

  A -> S1 [label="Livraisons"];
  S1 -> P [label="Sorties résines"];
  P -> Q [label="Lots produits"];
  Q -> S2 [label="Lots conformes"];
  M -> P [label="Disponibilité", style=dashed, color="{AMBER}"];
}}
"""
    run_dot(dot_proc, os.path.join(VIS_DIR, "02_Cartographie_Processus.png"))

    # 3. Schéma des flux d'information
    dot_flux = f"""
digraph Flux {{
  rankdir=LR;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.25", nodesep="0.3", ranksep="0.5"];
  node [fontname="DejaVu Sans", fontsize=9, shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BORDER}", fontcolor="{TEXT_MAIN}", margin="0.12,0.08"];
  edge [fontname="DejaVu Sans", fontsize=8, color="{TEXT_SEC}"];

  subgraph cluster_s {{
    label="1. Saisie Terrain (5 Services)";
    style="rounded,dashed"; color="{BLUE_SEC}"; bgcolor="{BG_SEC}"; fontcolor="{TEXT_MAIN}";
    P [label="Production\\nProduction.csv", color="{BLUE}"];
    Q [label="Qualité\\nQualite.csv", color="{BLUE}"];
    M [label="Maintenance\\nMaintenance.csv", color="{BLUE}"];
    S [label="Stocks\\nMouvements_Stock.csv", color="{BLUE}"];
    A [label="Achats\\nCommandes_Fournisseurs.csv", color="{BLUE}"];
  }}

  D [label="2. Dossier Partagé\\nCollecte hebdomadaire\\nRisque : doublons, casse", fillcolor="#FEF3C7", color="{AMBER}"];
  PQ [label="3. Power Query (M)\\nNormalisation & Quarantaine\\n4 195 -> 4 167 valides", fillcolor="{BLUE_LIGHT}", color="{BLUE}"];
  MOD [label="4. Modèle Étoile & DAX\\n6 Dim. + 6 Faits\\n12 KPI réconciliés", fillcolor="{BG_SEC}", color="{BLUE}"];
  REP [label="5. Tableau de Bord\\n5 Pages Thème Clair\\nSegments & Alertes", fillcolor="{BLUE_LIGHT}", color="{BLUE}", penwidth=1.6];
  DEC [label="6. Décisions & Actions\\nDirection & Resp.\\nCycle PDCA", fillcolor="#DCFCE7", color="{GREEN}"];

  P -> D; Q -> D; M -> D; S -> D; A -> D;
  D -> PQ [label="Import UTF-8"];
  PQ -> MOD [label="0 % err. bloq."];
  MOD -> REP [label="Actualisation"];
  REP -> DEC [label="Constats"];
  DEC -> P [label="Boucle retour corrective", style=dashed, color="{GREEN}", constraint=false];
}}
"""
    run_dot(dot_flux, os.path.join(VIS_DIR, "03_Flux_Information.png"))

    # 4. Architecture du système décisionnel
    dot_arch = f"""
digraph Arch {{
  rankdir=LR;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.25", nodesep="0.35", ranksep="0.5"];
  node [fontname="DejaVu Sans", fontsize=9.5, shape=box, style="rounded,filled", fillcolor="{BG_WHITE}", color="{BLUE}", fontcolor="{TEXT_MAIN}", margin="0.14,0.1"];
  edge [fontname="DejaVu Sans", fontsize=8.5, color="{BLUE}"];

  S [label="Couche Sources\\nCSV UTF-8 & Excel\\n(5 Faits + 6 Dim. + Cal.)", fillcolor="{BG_SEC}"];
  E [label="Couche Préparation (ETL)\\nPower Query (Langage M)\\nTypage, Trim, Quarantaine", fillcolor="{BLUE_LIGHT}"];
  M [label="Couche Modèle & Calcul\\nModèle en Étoile (1:*)\\nMesures DAX (DIVIDE)", fillcolor="{BG_WHITE}", penwidth=1.5];
  R [label="Couche Restitution\\nPower BI (5 Pages)\\nSynthèse, Prod/Qual, Maint,\\nStocks/Achats, Qualité Data", fillcolor="{BLUE_LIGHT}", penwidth=1.5];

  S -> E [label="Extraction"];
  E -> M [label="Chargement"];
  M -> R [label="Visualisation"];
}}
"""
    run_dot(dot_arch, os.path.join(VIS_DIR, "04_Architecture_BI.png"))

    # 5. Modèle dimensionnel (Grains & Clés détaillés)
    dot_dim = f"""
digraph Dim {{
  rankdir=TB;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.25", nodesep="0.28", ranksep="0.45"];
  node [fontname="DejaVu Sans", fontsize=8.5, shape=record, style="filled", fillcolor="{BG_WHITE}", color="{BLUE}", fontcolor="{TEXT_MAIN}"];
  edge [color="{TEXT_SEC}", fontsize=8];

  DIM_DATE [label="{{DIM_DATE (457 j)|PK DateID\\lAnnée, Trimestre, Mois\\lAnnéeMois, EstOuvré\\l}}", fillcolor="{BLUE_LIGHT}"];
  DIM_PROD [label="{{DIM_PRODUIT (6)|PK ProduitID\\lLibellé, Catégorie\\lUnité (pièce), LignePrinc.\\l}}", fillcolor="{BLUE_LIGHT}"];
  DIM_LIGNE [label="{{DIM_LIGNE (3)|PK LigneID\\lLibelléLigne, Site\\lCapacitéThéorique/h\\l}}", fillcolor="{BLUE_LIGHT}"];
  DIM_MACH [label="{{DIM_MACHINE (8)|PK MachineID\\lFK LigneID\\lLibellé, Type, MiseService\\l}}", fillcolor="{BLUE_LIGHT}"];
  DIM_ART [label="{{DIM_ARTICLE (15)|PK ArticleID\\lFamille, UnitéStock\\lStockInit, Seuil, CoûtTND\\l}}", fillcolor="{BLUE_LIGHT}"];
  DIM_FOURN [label="{{DIM_FOURNISSEUR (10)|PK FournisseurID\\lNomFictif, Région\\lCatégorie, DélaiContrat\\l}}", fillcolor="{BLUE_LIGHT}"];

  F_PROD [label="{{FAIT_PRODUCTION (1 239)|PK ProductionID\\lFK DateID, ProduitID, LigneID\\lQtePlan, QteFab, QteRebut, H_Fonct\\l}}", fillcolor="{BG_SEC}"];
  F_QUAL [label="{{FAIT_QUALITÉ (615)|PK ControleID\\lFK DateID, ProduitID (OF)\\lQteCtrl, QteDéf, Cause, Résultat\\l}}", fillcolor="{BG_SEC}"];
  F_MAINT [label="{{FAIT_MAINTENANCE (227)|PK InterventionID\\lFK DateOuvertureID, MachineID\\lType, Cause, H_Arrêt, H_Rép, Coût\\l}}", fillcolor="{BG_SEC}"];
  F_OUV [label="{{FAIT_OUVERTURE (96)|PK CalendrierID\\lFK DateRéférenceID, MachineID\\lJoursOuvrés, H_PlanOuverture\\l}}", fillcolor="{BG_SEC}"];
  F_STK [label="{{FAIT_STOCK_MVT (1 657)|PK MouvementID\\lFK DateID, ArticleID\\lTypeMvt, Qte, Sens, QteSignée\\l}}", fillcolor="{BG_SEC}"];
  F_CMD [label="{{FAIT_COMMANDE (429)|PK LigneCommandeID\\lFK DatePromesseID, ArticleID, FournID\\lQteCmd, QteReçue, Prix, Statut\\l}}", fillcolor="{BG_SEC}"];

  DIM_LIGNE -> DIM_MACH [label="1:*"];
  DIM_DATE -> F_PROD; DIM_DATE -> F_QUAL; DIM_DATE -> F_MAINT; DIM_DATE -> F_OUV; DIM_DATE -> F_STK; DIM_DATE -> F_CMD;
  DIM_PROD -> F_PROD; DIM_PROD -> F_QUAL;
  DIM_LIGNE -> F_PROD;
  DIM_MACH -> F_MAINT; DIM_MACH -> F_OUV;
  DIM_ART -> F_STK; DIM_ART -> F_CMD;
  DIM_FOURN -> F_CMD;
}}
"""
    run_dot(dot_dim, os.path.join(VIS_DIR, "05_Modele_Dimensionnel.png"))

    # 6. Diagramme en étoile propre (aussi sauvegardé dans 03_Dashboard/Modele_Donnees.png)
    dot_star = f"""
digraph Star {{
  rankdir=TB;
  graph [fontname="DejaVu Sans", bgcolor="{BG_WHITE}", pad="0.25", nodesep="0.35", ranksep="0.55"];
  node [fontname="DejaVu Sans", fontsize=9, shape=box, style="rounded,filled", margin="0.13,0.09", fontcolor="{TEXT_MAIN}"];
  edge [fontname="DejaVu Sans", fontsize=8, color="{BLUE}"];

  subgraph cluster_d {{
    label="Dimensions (Côté 1 — Filtre à sens unique)";
    style="rounded"; color="{BLUE_SEC}"; bgcolor="{BG_SEC}"; fontcolor="{TEXT_MAIN}";
    D_LIGNE [label="DIM_LIGNE\\nLigneID (PK) · 3 lignes", fillcolor="{BLUE_LIGHT}", color="{BLUE}"];
    D_DATE [label="DIM_DATE\\nDateID (PK) · Table de dates", fillcolor="{BLUE_LIGHT}", color="{BLUE}", penwidth=1.6];
    D_PROD [label="DIM_PRODUIT\\nProduitID (PK) · Unité pièce", fillcolor="{BLUE_LIGHT}", color="{BLUE}"];
    D_FOURN [label="DIM_FOURNISSEUR\\nFournisseurID (PK) · 10 fictifs", fillcolor="{BLUE_LIGHT}", color="{BLUE}"];
    D_ART [label="DIM_ARTICLE\\nArticleID (PK) · 15 articles", fillcolor="{BLUE_LIGHT}", color="{BLUE}"];
    D_MACH [label="DIM_MACHINE\\nMachineID (PK) · 8 machines", fillcolor="{BLUE_LIGHT}", color="{BLUE}"];
  }}

  subgraph cluster_f {{
    label="Tables de Faits (Côté * — Grains distincts non fusionnés)";
    style="rounded"; color="{BORDER}"; bgcolor="{BG_WHITE}"; fontcolor="{TEXT_MAIN}";
    F_MAINT [label="FAIT_MAINTENANCE\\n227 interventions", fillcolor="{BG_SEC}", color="{TEXT_SEC}"];
    F_OUV [label="FAIT_OUVERTURE_MACHINE\\n96 machine × mois", fillcolor="{BG_SEC}", color="{TEXT_SEC}"];
    F_PROD [label="FAIT_PRODUCTION\\n1 239 OF", fillcolor="{BG_SEC}", color="{TEXT_SEC}"];
    F_QUAL [label="FAIT_QUALITÉ\\n615 contrôles", fillcolor="{BG_SEC}", color="{TEXT_SEC}"];
    F_STK [label="FAIT_STOCK_MOUVEMENT\\n1 657 mouvements", fillcolor="{BG_SEC}", color="{TEXT_SEC}"];
    F_CMD [label="FAIT_COMMANDE\\n429 lignes", fillcolor="{BG_SEC}", color="{TEXT_SEC}"];
  }}

  D_LIGNE -> D_MACH [label="1:*"];
  D_LIGNE -> F_PROD [label="1:*"];
  D_DATE -> F_MAINT [label="1:*"]; D_DATE -> F_OUV [label="1:*"]; D_DATE -> F_PROD [label="1:*"];
  D_DATE -> F_QUAL [label="1:*"]; D_DATE -> F_STK [label="1:*"]; D_DATE -> F_CMD [label="1:*"];
  D_MACH -> F_MAINT [label="1:*"]; D_MACH -> F_OUV [label="1:*"];
  D_PROD -> F_PROD [label="1:*"]; D_PROD -> F_QUAL [label="1:*"];
  D_ART -> F_STK [label="1:*"]; D_ART -> F_CMD [label="1:*"];
  D_FOURN -> F_CMD [label="1:*"];
}}
"""
    star_path_1 = os.path.join(VIS_DIR, "06_Modele_Donnees.png")
    star_path_2 = os.path.join(DASH_DIR, "Modele_Donnees.png")
    run_dot(dot_star, star_path_1)
    run_dot(dot_star, star_path_2)
    print("Diagrammes Graphviz Light-Theme générés.")


def build_charts_and_matrices():
    mois_labels = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
    mois_keys = [f"2025-{m:02d}" for m in range(1, 13)]
    x = np.arange(len(mois_labels))

    # 0. Illustration sobre Thème Clair pour Page de Garde
    fig, ax = plt.subplots(figsize=(8.0, 2.2), dpi=200)
    ax.set_facecolor(BG_SEC)
    fig.patch.set_facecolor(BG_WHITE)
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.8)
    pillars = [
        (0.4, "Production", "27,70 M pcs", "95,98 %", BLUE),
        (2.3, "Qualité", "97,94 % conf.", "2,06 % déf.", GREEN),
        (4.2, "Maintenance", "96,71 % disp.", "M04 : 86,8 %", AMBER),
        (6.1, "Stocks", "2 ruptures", "A02 & A15", RED),
        (8.0, "Fournisseurs", "79,71 % OTIF", "F04 & F07", BLUE_SEC),
    ]
    for px, tit, v1, v2, col in pillars:
        rect = patches.FancyBboxPatch((px, 0.3), 1.65, 2.1, boxstyle="round,pad=0.06,rounding_size=0.12",
                                      facecolor=BG_WHITE, edgecolor=BORDER, linewidth=1.2)
        ax.add_patch(rect)
        bar = patches.Rectangle((px, 2.28), 1.65, 0.12, facecolor=col, edgecolor="none")
        ax.add_patch(bar)
        ax.text(px + 0.825, 1.85, tit, ha="center", va="center", fontsize=9.5, fontweight="bold", color=TEXT_MAIN)
        ax.text(px + 0.825, 1.25, v1, ha="center", va="center", fontsize=10, fontweight="bold", color=col)
        ax.text(px + 0.825, 0.72, v2, ha="center", va="center", fontsize=8.5, color=TEXT_SEC)
    plt.tight_layout(pad=0.1)
    plt.savefig(os.path.join(VIS_DIR, "00_Illustration_Couverture.png"))
    plt.close(fig)

    # 7. Catalogue visuel des KPI (écart vs cible)
    fig, ax = plt.subplots(figsize=(10.5, 4.4), dpi=190)
    k = D["kpi"]
    items = [
        ("KPI 1 · Réalisation prod. (%)", k["KPI01_Taux_atteinte_plan_pct"]["valeur"], 95.0, True),
        ("KPI 2 · Conformité contrôle (%)", k["KPI03b_Taux_conformite_pct"]["valeur"], 97.5, True),
        ("KPI 3 · Disponibilité machines (%)", k["KPI04_Disponibilite_machines_pct"]["valeur"], 90.0, True),
        ("KPI 4 · Qualité données avant PQ (%)", k["KPI10_Taux_erreurs_donnees_avant_pct"]["qualite_avant_pct"], 100.0, True),
        ("KPI 5 · Ponctualité réceptions (%)", k["KPI08_Ponctualite_commandes_pct"]["valeur"], 95.0, False),
        ("KPI 6 · Service OTIF fournisseurs (%)", k["KPI09_OTIF_fournisseurs_pct"]["valeur"], 90.0, False),
    ]
    y_pos = np.arange(len(items))
    vals = [it[1] for it in items]
    cibles = [it[2] for it in items]
    cols = [GREEN if it[3] else RED for it in items]
    ax.barh(y_pos, vals, color=cols, height=0.52, alpha=0.88, label="Réalisé 2025 (%)")
    ax.scatter(cibles, y_pos, color=TEXT_MAIN, marker="D", s=45, zorder=5, label="Cible pédagogique (%)")
    ax.set_yticks(y_pos)
    ax.set_yticklabels([it[0] for it in items], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(65, 114)
    ax.set_xlabel("Pourcentage (%)", fontsize=9)
    ax.set_title("Catalogue synthétique des KPI en % : Réalisé 2025 vs Cibles pédagogiques", fontsize=11, fontweight="bold", color=TEXT_MAIN)
    for yi, v, c in zip(y_pos, vals, cibles):
        x_lbl = max(v, c) + 0.9 if abs(c - v) < 5.5 else v + 0.7
        ax.text(x_lbl, yi, f"{v:.2f} % (cible {c:.1f} %)", va="center", fontsize=8.2, color=TEXT_MAIN)
    ax.grid(axis="x")
    ax.legend(fontsize=8.5, frameon=True, facecolor=BG_WHITE, edgecolor=BORDER)
    plt.tight_layout()
    plt.savefig(os.path.join(VIS_DIR, "07_Catalogue_KPI.png"))
    plt.close(fig)

    # 8a. Performance Production
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.2), dpi=190)
    plan_m = [D["production_par_mois"][km]["plan"] / 1e6 for km in mois_keys]
    fab_m = [D["production_par_mois"][km]["fab"] / 1e6 for km in mois_keys]
    att_m = [D["production_par_mois"][km]["atteinte_pct"] for km in mois_keys]
    w = 0.36
    ax1.bar(x - w/2, plan_m, width=w, color=BLUE_LIGHT, edgecolor=BLUE_SEC, label="Planifié (M pcs)")
    ax1.bar(x + w/2, fab_m, width=w, color=BLUE, label="Fabriqué (M pcs)")
    ax1.set_xticks(x); ax1.set_xticklabels(mois_labels, fontsize=8.5)
    ax1.set_ylabel("Millions de pièces", fontsize=9)
    ax1.set_title("Production mensuelle : Planifié vs Fabriqué", fontsize=10.5, fontweight="bold")
    ax1.grid(axis="y"); ax1.legend(fontsize=8, frameon=True, facecolor=BG_WHITE)

    lignes = ["L1", "L2", "L3"]
    att_l = [D["production_par_ligne"][l]["atteinte_pct"] for l in lignes]
    prod_h = [D["production_par_ligne"][l]["productivite_pcs_h"] for l in lignes]
    lx = np.arange(len(lignes))
    bars = ax2.bar(lx, att_l, width=0.45, color=[GREEN, RED, GREEN])
    ax2.axhline(95.0, color=BLUE, linestyle="--", linewidth=1.2, label="Cible 95 %")
    ax2.set_ylim(85, 102)
    ax2.set_xticks(lx); ax2.set_xticklabels(["L1 Extrusion", "L2 Inj./Souffl.", "L3 Bouchons"], fontsize=9)
    ax2.set_ylabel("Taux de réalisation (%)", fontsize=9)
    ax2.set_title("Réalisation & Productivité par ligne", fontsize=10.5, fontweight="bold")
    for b, a, ph in zip(bars, att_l, prod_h):
        ax2.text(b.get_x() + b.get_width()/2, a + 0.4, f"{a:.2f} %\n({ph:,.0f} pcs/h)".replace(",", " "), ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax2.grid(axis="y"); ax2.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(VIS_DIR, "08a_Perf_Production.png"))
    plt.close(fig)

    # 8b. Performance Qualité
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.2), dpi=190)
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
    ax2b.set_ylim(0, 110); ax2b.set_ylabel("Cumul (%)", fontsize=9, color=RED)
    for xi, cp in zip(cx, cum):
        ax2b.text(xi, cp + 3, f"{cp:.0f}%", ha="center", fontsize=7.5, color=RED)
    ax2.set_title("Pareto des causes de non-conformité (78,9 % = 3 causes)", fontsize=10.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(VIS_DIR, "08b_Perf_Qualite.png"))
    plt.close(fig)

    # 8c. Performance Maintenance
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.2), dpi=190)
    mids = list(D["maintenance_par_machine"].keys())
    m_arr = [D["maintenance_par_machine"][m]["HeuresArretNonPlan"] for m in mids]
    m_mttr = [D["maintenance_par_machine"][m]["MTTRCorrectifHeures"] for m in mids]
    mx = np.arange(len(mids))
    m_cols = [RED if m == "M04" else BLUE for m in mids]
    bars_m = ax1.bar(mx, m_arr, color=m_cols, width=0.55)
    ax1.set_xticks(mx); ax1.set_xticklabels(mids, fontsize=8.5)
    ax1.set_ylabel("Heures d'arrêt non planifiées", fontsize=9)
    ax1.set_ylim(0, max(m_arr) * 1.2)
    ax1.set_title("Arrêts & MTTR par machine (M04 = 50,2 % du total)", fontsize=10.5, fontweight="bold")
    for b, h, mt in zip(bars_m, m_arr, m_mttr):
        ax1.text(b.get_x() + b.get_width()/2, h + 10, f"{h:.0f}h\n({mt:.1f}h)", ha="center", va="bottom", fontsize=7.5)
    ax1.grid(axis="y")

    arr_m = [D["maintenance_par_mois"][km]["HeuresArret"] for km in mois_keys]
    disp_m = [D["maintenance_par_mois"][km]["DisponibilitePct"] for km in mois_keys]
    ax2.bar(x, arr_m, color=BLUE_LIGHT, edgecolor=BLUE, width=0.55, label="Arrêts (h)")
    ax2.set_xticks(x); ax2.set_xticklabels(mois_labels, fontsize=8.5)
    ax2.set_ylabel("Heures d'arrêt", fontsize=9, color=BLUE)
    ax2.grid(axis="y")
    ax2b = ax2.twinx()
    ax2b.plot(x, disp_m, color=RED, marker="o", linewidth=1.8, label="Disponibilité (%)")
    ax2b.axhline(90.0, color=GREEN, linestyle="--", linewidth=1.1, label="Cible 90 %")
    ax2b.set_ylim(90, 100); ax2b.set_ylabel("Disponibilité (%)", fontsize=9, color=RED)
    ax2.set_title("Tendance mensuelle arrêts & disponibilité (pic été)", fontsize=10.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(VIS_DIR, "08c_Perf_Maintenance.png"))
    plt.close(fig)

    # 8d. Performance Stocks & Fournisseurs
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.2), dpi=190)
    arts = sorted(D["stock_par_article"].items(), key=lambda kv: kv[1]["StockCloture"] / kv[1]["SeuilRéappro"])[:6]
    a_lbl = [f"{a[0]} ({a[1]['UnitéStock']})" for a in arts]
    a_rat = [round(a[1]["StockCloture"] / a[1]["SeuilRéappro"] * 100, 1) for a in arts]
    ay = np.arange(len(a_lbl))
    acols = [RED if r == 0 else (AMBER if r < 100 else GREEN) for r in a_rat]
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
    fcols = [RED if v < 75 else (AMBER if v < 90 else GREEN) for v in fv]
    bars_f = ax2.bar(fx, fv, color=fcols, width=0.58)
    ax2.axhline(90.0, color=BLUE, linestyle="--", linewidth=1.2, label="Cible OTIF 90 %")
    ax2.set_xticks(fx); ax2.set_xticklabels(fl, fontsize=8.5)
    ax2.set_ylim(0, 108); ax2.set_ylabel("Taux OTIF (%)", fontsize=9)
    ax2.set_title("Service fournisseur OTIF (F04 & F07 critiques)", fontsize=10.5, fontweight="bold")
    for b, v in zip(bars_f, fv):
        ax2.text(b.get_x() + b.get_width()/2, v + 1.5, f"{v:.1f}%", ha="center", fontsize=7.5)
    ax2.grid(axis="y"); ax2.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(VIS_DIR, "08d_Perf_Stocks_Fournisseurs.png"))
    plt.close(fig)

    # 9. Analyse de la qualité des données
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 3.9), dpi=190)
    qs = D["qualite_donnees_synthese"]
    tn = [q["Table"].replace(".csv", "").replace("_", "\n") for q in qs]
    te = [q["TauxErreurBloquantePct"] for q in qs]
    tx = np.arange(len(tn))
    bars_q = ax1.bar(tx, te, color=AMBER, width=0.48, label="Erreurs bloquantes avant PQ (%)")
    ax1.axhline(0.67, color=BLUE, linestyle="--", linewidth=1.1, label="Moyenne globale (0,67 %)")
    ax1.set_xticks(tx); ax1.set_xticklabels(tn, fontsize=8)
    ax1.set_ylim(0, max(te) * 1.32); ax1.set_ylabel("Taux d'erreurs (%)", fontsize=9)
    ax1.set_title("KPI 10 : Erreurs bloquantes par table (Après PQ = 0 %)", fontsize=10, fontweight="bold")
    for b, e, q in zip(bars_q, te, qs):
        ax1.text(b.get_x() + b.get_width()/2, e + 0.05, f"{e:.2f}%\n({q['LignesBloquantes']} bloq.)", ha="center", va="bottom", fontsize=7.5)
    ax1.grid(axis="y"); ax1.legend(fontsize=7.8)

    dt = D["kpi"]["KPI10_Taux_erreurs_donnees_avant_pct"]["detail_types"]
    cats = ["Doublons\n(excl.)", "Invalides\n(excl.)", "Manquantes\n(corr.)", "Formats\n(corr.)"]
    cvals = [dt["doublons"], dt["invalides_bloquantes"], dt["manquantes"], dt["format_casse"]]
    ccols = [RED, RED, AMBER, BLUE]
    bars_c = ax2.bar(np.arange(len(cats)), cvals, color=ccols, width=0.5)
    ax2.set_xticks(np.arange(len(cats))); ax2.set_xticklabels(cats, fontsize=8.5)
    ax2.set_ylabel("Nombre d'occurrences", fontsize=9)
    ax2.set_ylim(0, max(cvals) * 1.25)
    ax2.set_title("Répartition des 48 anomalies détectées (4 195 brutes)", fontsize=10, fontweight="bold")
    for b, v in zip(bars_c, cvals):
        ax2.text(b.get_x() + b.get_width()/2, v + 0.5, str(v), ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax2.grid(axis="y")
    plt.tight_layout()
    plt.savefig(os.path.join(VIS_DIR, "09_Analyse_Qualite_Donnees.png"))
    plt.close(fig)

    # 10. Matrice de priorisation des recommandations (Effort vs Impact)
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=190)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.axvline(5, color=BORDER, linestyle="--", linewidth=1.4)
    ax.axhline(5, color=BORDER, linestyle="--", linewidth=1.4)

    # Quadrants clairs
    ax.add_patch(patches.Rectangle((0, 5), 5, 5, facecolor="#DCFCE7", alpha=0.45))
    ax.add_patch(patches.Rectangle((5, 5), 5, 5, facecolor="#DBEAFE", alpha=0.45))
    ax.add_patch(patches.Rectangle((0, 0), 5, 5, facecolor="#F8FAFC", alpha=0.8))
    ax.add_patch(patches.Rectangle((5, 0), 5, 5, facecolor="#FEF3C7", alpha=0.35))

    ax.text(2.5, 9.4, "QUICK WINS (Priorité 1)\nValeur forte · Effort faible", ha="center", va="top", fontsize=9, fontweight="bold", color=GREEN)
    ax.text(7.5, 9.4, "PROJETS STRUCTURANTS (Priorité 2)\nValeur forte · Effort élevé", ha="center", va="top", fontsize=9, fontweight="bold", color=BLUE)
    ax.text(2.5, 0.6, "AMÉLIORATIONS CONTINUES (Priorité 3)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=TEXT_SEC)
    ax.text(7.5, 0.6, "À REPORTER / ÉVITER", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=AMBER)

    pts = [
        (2.0, 8.0, "A1 : Verrouillage saisies Excel\n& règles Power Query (M1)", GREEN),
        (3.4, 7.2, "A2 : Stock sécurité A02/A15\n& réallocation F04/F07 (M1–M2)", RED),
        (7.4, 8.2, "A3 : Plan préventif M04\n& dotation joints A15 (M3)", BLUE),
        (6.4, 6.7, "A4 : Standardisation moules L2\n& contrôle 1ère pièce (M2–M4)", BLUE),
        (3.6, 3.6, "A5 : Data owners & comité PDCA\nmensuel (M3–M6)", TEXT_MAIN),
    ]
    for px, py, lbl, col in pts:
        ax.scatter([px], [py], s=140, color=col, zorder=5, edgecolors=BG_WHITE, linewidth=1.5)
        ax.text(px, py - 0.55, lbl, ha="center", va="top", fontsize=8, fontweight="bold", color=TEXT_MAIN,
                bbox=dict(boxstyle="round,pad=0.25", facecolor=BG_WHITE, edgecolor=BORDER, alpha=0.92))

    ax.set_xlabel("Effort / Coût de mise en œuvre (Faible → Élevé)", fontsize=9.5)
    ax.set_ylabel("Impact opérationnel attendu (Faible → Élevé)", fontsize=9.5)
    ax.set_title("Matrice de priorisation des recommandations (TunisPack Industries)", fontsize=11, fontweight="bold")
    ax.set_xticks([2, 5, 8]); ax.set_xticklabels(["Faible", "Moyen", "Élevé"])
    ax.set_yticks([2, 5, 8]); ax.set_yticklabels(["Faible", "Moyen", "Élevé"])
    plt.tight_layout()
    plt.savefig(os.path.join(VIS_DIR, "10_Matrice_Priorisation.png"))
    plt.close(fig)
    print("Tous les visuels Light-Theme (11 fichiers PNG) générés.")


if __name__ == "__main__":
    build_all_diagrams()
    build_charts_and_matrices()
