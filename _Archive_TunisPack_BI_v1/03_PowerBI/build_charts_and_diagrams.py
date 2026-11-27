#!/usr/bin/env python3
"""
Génère les schémas Graphviz (flux SI et modèle en étoile) ainsi que les 5 graphiques
analytiques Matplotlib haute résolution à partir de Resume_metriques_reconciliees.json.
CAS FICTIF — DONNÉES SIMULÉES 2025.
"""

import json
import os
import subprocess

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = "/home/tbk/Projects/tunisPack/TunisPack_BI"
JSON_PATH = os.path.join(BASE, "02_Preparation", "Resume_metriques_reconciliees.json")
ANNEX_DIR = os.path.join(BASE, "06_Livrables_annexes")
CAP_DIR = os.path.join(BASE, "03_PowerBI", "Captures")

os.makedirs(ANNEX_DIR, exist_ok=True)
os.makedirs(CAP_DIR, exist_ok=True)

with open(JSON_PATH, "r", encoding="utf-8") as f:
    DATA = json.load(f)

NAVY = "#1E3A5F"
BLUE = "#2563EB"
TEAL = "#0D9488"
AMBER = "#D97706"
RED = "#DC2626"
SLATE = "#64748B"
LIGHT = "#F8FAFC"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
    "grid.color": "#E2E8F0",
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
})


def build_graphviz_diagrams():
    # 1. Schéma des flux SI
    dot_flux = r"""
digraph FluxSI {
  rankdir=LR;
  graph [fontname="DejaVu Sans", fontsize=11, bgcolor="white", pad="0.3", nodesep="0.35", ranksep="0.55"];
  node [fontname="DejaVu Sans", fontsize=9.5, shape=box, style="rounded,filled", margin="0.14,0.09"];
  edge [fontname="DejaVu Sans", fontsize=8.5, color="#475569"];

  subgraph cluster_terrain {
    label="1. Saisie Terrain — 5 Services (Scénario simulé avant BI)";
    style="rounded,dashed"; color="#94A3B8"; bgcolor="#F8FAFC";
    P [label="Production\n(Chef de ligne)\nProduction.csv\nQuotidien / Poste", fillcolor="#DBEAFE", color="#1D4ED8"];
    Q [label="Qualité\n(Contrôleur)\nQualite.csv\nPar lot contrôlé", fillcolor="#DBEAFE", color="#1D4ED8"];
    M [label="Maintenance\n(Technicien)\nMaintenance.csv\nPar intervention", fillcolor="#DBEAFE", color="#1D4ED8"];
    S [label="Stocks\n(Magasinier)\nMouvements_Stock.csv\nPar mouvement", fillcolor="#DBEAFE", color="#1D4ED8"];
    A [label="Achats\n(Acheteur)\nCommandes_Fournisseurs.csv\nPar commande", fillcolor="#DBEAFE", color="#1D4ED8"];
  }

  Collecte [label="2. Dossier Partagé\n01_Donnees_sources/\nConsolidation hebdo.\nRisque : doublons, casse,\nvaleurs nulles, shadow IT", fillcolor="#FEF3C7", color="#D97706"];
  PQ [label="3. Power Query (ETL)\nNormalisation + Contrôles\nQuarantaine (28 lignes bloq.)\nJournal Qualité (KPI 10)", fillcolor="#E0E7FF", color="#4338CA"];
  Modele [label="4. Modèle en Étoile PBI\n6 Dimensions + 6 Faits\nMesures DAX (10 KPI)\nUnités & Dénominateurs", fillcolor="#CCFBF1", color="#0F766E"];
  Dash [label="5. Tableau de Bord 5 Pages\nDirection, Prod/Qualité,\nMaintenance, Stocks/Achats,\nQualité Données & Décisions", fillcolor="#1E3A5F", fontcolor="white", color="#1E3A5F"];
  Dec [label="6. Décideurs & Action\nDirection + Resp. Services\nArbitrages, Préventif M04,\nReclassement F04/F07", fillcolor="#DCFCE7", color="#15803D"];

  P -> Collecte [label="OF, rebuts"];
  Q -> Collecte [label="Contrôles"];
  M -> Collecte [label="Arrêts, MTTR"];
  S -> Collecte [label="Entrées/Sorties"];
  A -> Collecte [label="OTIF, délais"];

  Collecte -> PQ [label="Import UTF-8"];
  PQ -> Modele [label="4 167 lignes\nvalides (0 % err.)"];
  Modele -> Dash [label="Actualisation\npériodique"];
  Dash -> Dec [label="Alertes & KPI"];
  Dec -> P [label="Boucle retour : actions correctives & nouveau suivi", style=dashed, color="#15803D", constraint=false];
}
"""
    flux_dot_path = "/tmp/schema_flux_si.dot"
    with open(flux_dot_path, "w", encoding="utf-8") as f:
        f.write(dot_flux)
    subprocess.run(["dot", "-Tpng", "-Gdpi=180", flux_dot_path, "-o", os.path.join(ANNEX_DIR, "Schema_flux_SI.png")], check=True)

    # 2. Schéma modèle en étoile
    dot_star = r"""
digraph StarSchema {
  rankdir=TB;
  graph [fontname="DejaVu Sans", fontsize=11, bgcolor="white", pad="0.3", nodesep="0.4", ranksep="0.6"];
  node [fontname="DejaVu Sans", fontsize=9, shape=box, style="rounded,filled", margin="0.12,0.08"];
  edge [fontname="DejaVu Sans", fontsize=8, color="#334155", dir=forward];

  subgraph cluster_dims {
    label="Dimensions (Côté 1 — Filtre à sens unique)";
    style="rounded"; color="#1E3A5F"; bgcolor="#EFF6FF";
    D_DATE [label="DIM_DATE\n(DateID PK)\nAnnée, Trimestre, Mois,\nSemaine, EstOuvré", fillcolor="#1E3A5F", fontcolor="white"];
    D_PROD [label="DIM_PRODUIT\n(ProduitID PK)\nRéf, Libellé, Catégorie,\nUnité (pièce)", fillcolor="#1D4ED8", fontcolor="white"];
    D_LIGNE [label="DIM_LIGNE\n(LigneID PK)\nLibelléLigne, Site,\nCapacitéThéorique", fillcolor="#1D4ED8", fontcolor="white"];
    D_MACH [label="DIM_MACHINE\n(MachineID PK)\nLibelléMachine, LigneID,\nTypeMachine", fillcolor="#1D4ED8", fontcolor="white"];
    D_ART [label="DIM_ARTICLE\n(ArticleID PK)\nFamille, UnitéStock,\nStockInitial, Seuil, CoûtTND", fillcolor="#1D4ED8", fontcolor="white"];
    D_FOURN [label="DIM_FOURNISSEUR\n(FournisseurID PK)\nNomFournisseurFictif,\nDélaiContractuelJours", fillcolor="#1D4ED8", fontcolor="white"];
  }

  subgraph cluster_facts {
    label="Tables de Faits (Côté * — Grains distincts non fusionnés)";
    style="rounded"; color="#0F766E"; bgcolor="#F0FDFA";
    F_PROD [label="FAIT_PRODUCTION\nGrain : OF × Date × Poste\n1 239 lignes", fillcolor="white", color="#0F766E"];
    F_QUAL [label="FAIT_QUALITÉ\nGrain : Contrôle lot\n615 lignes", fillcolor="white", color="#0F766E"];
    F_MAINT [label="FAIT_MAINTENANCE\nGrain : Intervention\n227 lignes", fillcolor="white", color="#0F766E"];
    F_OUV [label="FAIT_OUVERTURE_MACHINE\nGrain : Machine × Mois\n96 lignes", fillcolor="white", color="#0F766E"];
    F_STK [label="FAIT_STOCK_MOUVEMENT\nGrain : Mouvement signé\n1 657 lignes", fillcolor="white", color="#0F766E"];
    F_CMD [label="FAIT_COMMANDE\nGrain : Ligne commande\n429 lignes", fillcolor="white", color="#0F766E"];
  }

  D_DATE -> F_PROD [label="1 : *"];
  D_DATE -> F_QUAL [label="1 : *"];
  D_DATE -> F_MAINT [label="1 : *"];
  D_DATE -> F_OUV [label="1 : *"];
  D_DATE -> F_STK [label="1 : *"];
  D_DATE -> F_CMD [label="1 : *"];

  D_PROD -> F_PROD [label="1 : *"];
  D_PROD -> F_QUAL [label="1 : *"];
  D_LIGNE -> F_PROD [label="1 : *"];
  D_LIGNE -> D_MACH [label="1 : *"];
  D_MACH -> F_MAINT [label="1 : *"];
  D_MACH -> F_OUV [label="1 : *"];
  D_ART -> F_STK [label="1 : *"];
  D_ART -> F_CMD [label="1 : *"];
  D_FOURN -> F_CMD [label="1 : *"];
}
"""
    star_dot_path = "/tmp/schema_modele_etoile.dot"
    with open(star_dot_path, "w", encoding="utf-8") as f:
        f.write(dot_star)
    subprocess.run(["dot", "-Tpng", "-Gdpi=180", star_dot_path, "-o", os.path.join(ANNEX_DIR, "Schema_modele_etoile.png")], check=True)
    print("Schémas Graphviz générés.")


def build_charts():
    mois_labels = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
    mois_keys = [f"2025-{m:02d}" for m in range(1, 13)]

    # Chart 1 : Production mensuelle + Atteinte & Rebut
    plan_m = [DATA["production_par_mois"][k]["plan"] / 1e6 for k in mois_keys]
    fab_m = [DATA["production_par_mois"][k]["fab"] / 1e6 for k in mois_keys]
    att_m = [DATA["production_par_mois"][k]["atteinte_pct"] for k in mois_keys]
    reb_m = [DATA["production_par_mois"][k]["rebut_pct"] for k in mois_keys]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.3), dpi=180)
    x = np.arange(len(mois_labels))
    w = 0.36
    ax1.bar(x - w/2, plan_m, width=w, label="Planifié (M pièces)", color="#94A3B8")
    ax1.bar(x + w/2, fab_m, width=w, label="Fabriqué (M pièces)", color=NAVY)
    ax1.set_title("Volumes mensuels : Planifié vs Fabriqué (2025)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax1.set_xticks(x)
    ax1.set_xticklabels(mois_labels, fontsize=8.5)
    ax1.set_ylabel("Millions de pièces", fontsize=9)
    ax1.grid(axis="y")
    ax1.legend(fontsize=8, frameon=True)

    ax2.plot(x, att_m, marker="o", color=BLUE, linewidth=2, label="Atteinte du plan (%)")
    ax2.axhline(95.0, color=TEAL, linestyle="--", linewidth=1.2, label="Cible atteinte (95 %)")
    ax2.set_ylim(91.5, 99.0)
    ax2.set_xticks(x)
    ax2.set_xticklabels(mois_labels, fontsize=8.5)
    ax2.set_ylabel("Atteinte du plan (%)", fontsize=9, color=BLUE)
    ax2.grid(axis="y")
    ax2b = ax2.twinx()
    ax2b.plot(x, reb_m, marker="s", color=RED, linewidth=1.8, linestyle="-", label="Taux de rebut (%)")
    ax2b.axhline(3.0, color=AMBER, linestyle=":", linewidth=1.2, label="Seuil max rebut (3 %)")
    ax2b.set_ylim(1.8, 3.6)
    ax2b.set_ylabel("Taux de rebut (%)", fontsize=9, color=RED)
    ax2.set_title("Décrochage estival (Juin–Sept) : Atteinte vs Rebut", fontsize=10.5, fontweight="bold", color=NAVY)
    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2b.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, fontsize=7.5, loc="lower left", frameon=True)

    fig.suptitle("Cas fictif — Données simulées 2025 | Synthèse Production", fontsize=8.5, color=SLATE, y=0.99)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(os.path.join(CAP_DIR, "chart1_prod_mensuel.png"))
    plt.close(fig)

    # Chart 2 : Performance par ligne & Pareto Causes Qualité
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.3), dpi=180)
    lignes = ["L1", "L2", "L3"]
    att_l = [DATA["production_par_ligne"][l]["atteinte_pct"] for l in lignes]
    reb_l = [DATA["production_par_ligne"][l]["rebut_pct"] for l in lignes]
    lx = np.arange(len(lignes))
    bars = ax1.bar(lx, att_l, width=0.45, color=[TEAL, RED, TEAL])
    ax1.axhline(95.0, color=NAVY, linestyle="--", linewidth=1.2, label="Cible 95 %")
    ax1.set_ylim(85, 101)
    ax1.set_xticks(lx)
    ax1.set_xticklabels(["L1 (Extrusion)", "L2 (Inj./Souffl.)", "L3 (Bouchons)"], fontsize=9)
    ax1.set_ylabel("Taux d'atteinte (%)", fontsize=9)
    ax1.set_title("Taux d'atteinte & Rebut par ligne (L2 sous cible)", fontsize=10.5, fontweight="bold", color=NAVY)
    for b, a, r in zip(bars, att_l, reb_l):
        ax1.text(b.get_x() + b.get_width()/2, a + 0.4, f"{a:.2f}%\n(Rebut {r:.2f}%)", ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax1.grid(axis="y")
    ax1.legend(fontsize=8)

    causes_items = sorted(DATA["qualite_par_cause"].items(), key=lambda kv: kv[1], reverse=True)
    c_names = [k for k, _ in causes_items]
    c_vals = [v for _, v in causes_items]
    tot_def = sum(c_vals)
    cum_pct = np.cumsum(c_vals) / tot_def * 100
    cx = np.arange(len(c_names))
    ax2.bar(cx, c_vals, color=BLUE, width=0.55)
    ax2.set_xticks(cx)
    ax2.set_xticklabels([c.replace(" ", "\n") for c in c_names], fontsize=7.8)
    ax2.set_ylabel("Pièces défectueuses", fontsize=9)
    ax2.grid(axis="y")
    ax2b = ax2.twinx()
    ax2b.plot(cx, cum_pct, color=RED, marker="o", linewidth=2)
    ax2b.axhline(80, color=AMBER, linestyle="--", linewidth=1)
    ax2b.set_ylim(0, 110)
    ax2b.set_ylabel("Cumul (%)", fontsize=9, color=RED)
    for xi, cp in zip(cx, cum_pct):
        ax2b.text(xi, cp + 3, f"{cp:.0f}%", ha="center", fontsize=7.5, color=RED)
    ax2.set_title("Pareto des causes de non-conformité (Qualité)", fontsize=10.5, fontweight="bold", color=NAVY)

    fig.suptitle("Cas fictif — Données simulées 2025 | Lignes & Qualité", fontsize=8.5, color=SLATE, y=0.99)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(os.path.join(CAP_DIR, "chart2_lignes_qualite.png"))
    plt.close(fig)

    # Chart 3 : Maintenance par machine & tendance mensuelle arrêts
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.3), dpi=180)
    m_ids = list(DATA["maintenance_par_machine"].keys())
    m_arr = [DATA["maintenance_par_machine"][m]["HeuresArretNonPlan"] for m in m_ids]
    m_mttr = [DATA["maintenance_par_machine"][m]["MTTRCorrectifHeures"] for m in m_ids]
    mx = np.arange(len(m_ids))
    colors_m = [RED if m == "M04" else BLUE for m in m_ids]
    bars_m = ax1.bar(mx, m_arr, color=colors_m, width=0.55)
    ax1.set_xticks(mx)
    ax1.set_xticklabels(m_ids, fontsize=8.5)
    ax1.set_ylabel("Heures d'arrêt non planifiées", fontsize=9)
    ax1.set_title("Arrêts par machine (M04 = 50,2 % du total !)", fontsize=10.5, fontweight="bold", color=NAVY)
    for b, h, mt in zip(bars_m, m_arr, m_mttr):
        ax1.text(b.get_x() + b.get_width()/2, h + 10, f"{h:.0f}h\n({mt:.1f}h)", ha="center", va="bottom", fontsize=7.2)
    ax1.set_ylim(0, max(m_arr) * 1.18)
    ax1.grid(axis="y")

    arr_mois = [DATA["maintenance_par_mois"][k]["HeuresArret"] for k in mois_keys]
    disp_mois = [DATA["maintenance_par_mois"][k]["DisponibilitePct"] for k in mois_keys]
    ax2.bar(x, arr_mois, color="#FCA5A5", edgecolor=RED, width=0.55, label="Heures arrêt non plan.")
    ax2.set_xticks(x)
    ax2.set_xticklabels(mois_labels, fontsize=8.5)
    ax2.set_ylabel("Heures d'arrêt", fontsize=9, color=RED)
    ax2.grid(axis="y")
    ax2b = ax2.twinx()
    ax2b.plot(x, disp_mois, color=NAVY, marker="o", linewidth=2, label="Disponibilité (%)")
    ax2b.axhline(90.0, color=TEAL, linestyle="--", linewidth=1.1, label="Cible 90 %")
    ax2b.set_ylim(90, 100)
    ax2b.set_ylabel("Disponibilité (%)", fontsize=9, color=NAVY)
    ax2.set_title("Évolution mensuelle des arrêts & disponibilité", fontsize=10.5, fontweight="bold", color=NAVY)

    fig.suptitle("Cas fictif — Données simulées 2025 | Maintenance & Disponibilité", fontsize=8.5, color=SLATE, y=0.99)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(os.path.join(CAP_DIR, "chart3_maintenance_machines.png"))
    plt.close(fig)

    # Chart 4 : Stocks critiques & Performance fournisseurs OTIF
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.3), dpi=180)
    # Top 6 articles par ratio stock/seuil (les plus tendus)
    arts_sorted = sorted(DATA["stock_par_article"].items(), key=lambda kv: kv[1]["StockCloture"] / kv[1]["SeuilRéappro"])[:6]
    a_labels = [f"{k}\n({v['UnitéStock']})" for k, v in arts_sorted]
    a_ratio = [round(v["StockCloture"] / v["SeuilRéappro"] * 100, 1) for _, v in arts_sorted]
    ax = np.arange(len(a_labels))
    bar_cols = [RED if r == 0 else (AMBER if r < 100 else TEAL) for r in a_ratio]
    bars_s = ax1.barh(ax, a_ratio, color=bar_cols, height=0.55)
    ax1.axvline(100, color=RED, linestyle="--", linewidth=1.2, label="Seuil réappro (100 %)")
    ax1.set_yticks(ax)
    ax1.set_yticklabels(a_labels, fontsize=8.5)
    ax1.set_xlabel("Stock clôture / Seuil réappro (%)", fontsize=9)
    ax1.set_title("Articles les plus tendus au 31/12/2025", fontsize=10.5, fontweight="bold", color=NAVY)
    for b, r in zip(bars_s, a_ratio):
        ax1.text(r + 5, b.get_y() + b.get_height()/2, f"{r:.0f}%", va="center", fontsize=8, fontweight="bold")
    ax1.set_xlim(0, max(a_ratio) * 1.18)
    ax1.grid(axis="x")
    ax1.legend(fontsize=8)

    f_sorted = sorted(DATA["fournisseurs_perf"].items(), key=lambda kv: kv[1]["TauxOTIFPct"])
    f_labels = [k for k, _ in f_sorted]
    f_otif = [v["TauxOTIFPct"] for _, v in f_sorted]
    fx = np.arange(len(f_labels))
    f_cols = [RED if v < 75 else (AMBER if v < 90 else TEAL) for v in f_otif]
    bars_f = ax2.bar(fx, f_otif, color=f_cols, width=0.58)
    ax2.axhline(90.0, color=NAVY, linestyle="--", linewidth=1.2, label="Cible OTIF (90 %)")
    ax2.set_xticks(fx)
    ax2.set_xticklabels(f_labels, fontsize=8.5)
    ax2.set_ylim(0, 108)
    ax2.set_ylabel("OTIF (%)", fontsize=9)
    ax2.set_title("Service fournisseur OTIF (F04 & F07 critiques)", fontsize=10.5, fontweight="bold", color=NAVY)
    for b, v in zip(bars_f, f_otif):
        ax2.text(b.get_x() + b.get_width()/2, v + 1.5, f"{v:.1f}%", ha="center", fontsize=7.5)
    ax2.grid(axis="y")
    ax2.legend(fontsize=8)

    fig.suptitle("Cas fictif — Données simulées 2025 | Stocks & Fournisseurs", fontsize=8.5, color=SLATE, y=0.99)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(os.path.join(CAP_DIR, "chart4_stocks_fournisseurs.png"))
    plt.close(fig)

    # Chart 5 : Qualité des données avant/après Power Query (KPI 10)
    fig, ax = plt.subplots(figsize=(9.5, 3.6), dpi=180)
    q_synth = DATA["qualite_donnees_synthese"]
    t_names = [x["Table"].replace(".csv", "").replace("_", "\n") for x in q_synth]
    t_err = [x["TauxErreurBloquantePct"] for x in q_synth]
    t_bloq = [x["LignesBloquantes"] for x in q_synth]
    t_min = [x["LignesAnomaliesMineures"] for x in q_synth]
    tx = np.arange(len(t_names))
    bars_q = ax.bar(tx, t_err, color=AMBER, width=0.45, label="Taux erreurs bloquantes avant PQ (%)")
    ax.axhline(0.67, color=NAVY, linestyle="--", linewidth=1.1, label="Moyenne globale avant PQ (0,67 %)")
    ax.set_xticks(tx)
    ax.set_xticklabels(t_names, fontsize=8.5)
    ax.set_ylim(0, max(t_err) * 1.35)
    ax.set_ylabel("Taux d'erreurs bloquantes (%)", fontsize=9)
    ax.set_title("KPI 10 — Anomalies interceptées par Power Query (Après nettoyage = 0,00 %)", fontsize=10.5, fontweight="bold", color=NAVY)
    for b, e, bl, mn in zip(bars_q, t_err, t_bloq, t_min):
        ax.text(b.get_x() + b.get_width()/2, e + 0.05, f"{e:.2f}%\n({bl} bloq., {mn} min.)", ha="center", va="bottom", fontsize=8)
    ax.grid(axis="y")
    ax.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(CAP_DIR, "chart5_qualite_donnees.png"))
    plt.close(fig)
    print("5 graphiques analytiques générés.")


if __name__ == "__main__":
    build_graphviz_diagrams()
    build_charts()
