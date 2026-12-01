#!/usr/bin/env python3
"""
Génère 5 captures d'écran haute résolution (1600x900) du Tableau de Bord Power BI
STRICTEMENT EN THÈME CLAIR (#FFFFFF / #F8FAFC / #2563EB / #172B4D), sans aucun
élément sombre, reproduisant les 5 pages et toutes les métriques réconciliées.
CAS FICTIF — DONNÉES SIMULÉES À DES FINS PÉDAGOGIQUES — EXERCICE 2025.
"""

import json
import os

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(BASE, "04_Donnees", "Resume_metriques_reconciliees.json")
OUT_DIR = os.path.join(BASE, "03_Dashboard")

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)

BG_CANVAS = "#F8FAFC"
BG_SEC = "#F8FAFC"
BG_CARD = "#FFFFFF"
TEXT_MAIN = "#172B4D"
TEXT_SEC = "#64748B"
BLUE = "#2563EB"
BLUE_SEC = "#60A5FA"
BLUE_LIGHT = "#DBEAFE"
GREEN = "#16A34A"
GREEN_BG = "#DCFCE7"
AMBER = "#D97706"
AMBER_BG = "#FEF3C7"
RED = "#DC2626"
RED_BG = "#FEE2E2"
BORDER = "#E2E8F0"
SEP = "#F1F5F9"

plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": TEXT_MAIN})

PAGES = [
    "1. Synthèse Direction",
    "2. Production & Qualité",
    "3. Maintenance & Machines",
    "4. Stocks & Approvisionnement",
    "5. Qualité Données & Décisions",
]


def new_pbi_canvas(active_idx, page_subtitle):
    fig = plt.figure(figsize=(16.0, 9.0), dpi=130, facecolor=BG_CANVAS)
    # Full canvas overlay axes for crisp Chrome (header, slicers, tabs, footer)
    ax_bg = fig.add_axes([0, 0, 1, 1], facecolor=BG_CANVAS)
    ax_bg.set_xlim(0, 1600); ax_bg.set_ylim(0, 900); ax_bg.axis("off")

    # Top white header bar
    ax_bg.add_patch(patches.Rectangle((0, 826), 1600, 74, facecolor=BG_CARD, edgecolor=BORDER, linewidth=1.0))
    ax_bg.add_patch(patches.Rectangle((0, 896), 1600, 4, facecolor=BLUE, edgecolor="none"))
    ax_bg.text(28, 868, "TunisPack Industries — Pilotage Décisionnel Industriel", fontsize=15.5, fontweight="bold", color=TEXT_MAIN, va="center")
    ax_bg.text(28, 843, f"{page_subtitle}  |  Actualisation : 31/12/2025", fontsize=9.8, color=TEXT_SEC, va="center")

    # Permanent simulated notice pill (Light Theme)
    ax_bg.add_patch(patches.FancyBboxPatch((835, 845), 735, 34, boxstyle="round,pad=2,rounding_size=8",
                                           facecolor=AMBER_BG, edgecolor="#FCD34D", linewidth=1))
    ax_bg.text(1202, 862, "Cas fictif — Données simulées à des fins pédagogiques — Exercice 2025",
               fontsize=9.5, fontweight="bold", color="#92400E", ha="center", va="center")

    # Slicer strip
    ax_bg.add_patch(patches.Rectangle((0, 774), 1600, 52, facecolor=BG_SEC, edgecolor=BORDER, linewidth=0.8))
    slicers = [("Exercice :", "2025 (Jan–Déc)"), ("Ligne :", "Toutes (L1, L2, L3)"), ("Produit :", "Tous (P01–P06)"), ("Machine :", "Toutes (M01–M08)"), ("Fourn. :", "Tous (F01–F10)")]
    sx = 28
    for lbl, val in slicers:
        ax_bg.add_patch(patches.FancyBboxPatch((sx, 784), 255, 32, boxstyle="round,pad=1,rounding_size=6",
                                               facecolor=BG_CARD, edgecolor=BORDER, linewidth=1))
        ax_bg.text(sx + 10, 800, lbl, fontsize=8.8, fontweight="bold", color=TEXT_SEC, va="center")
        ax_bg.text(sx + 88, 800, val, fontsize=8.8, color=TEXT_MAIN, va="center")
        sx += 270
    ax_bg.add_patch(patches.FancyBboxPatch((1400, 784), 170, 32, boxstyle="round,pad=1,rounding_size=6",
                                           facecolor=BLUE_LIGHT, edgecolor=BLUE_SEC, linewidth=1))
    ax_bg.text(1485, 800, "Effacer filtres", fontsize=8.8, fontweight="bold", color=BLUE, ha="center", va="center")

    # Bottom Power BI Page Tabs
    ax_bg.add_patch(patches.Rectangle((0, 0), 1600, 44, facecolor=BG_CARD, edgecolor=BORDER, linewidth=1))
    tx = 28
    for idx, pname in enumerate(PAGES):
        w = 275
        is_act = (idx == active_idx)
        bg = BLUE_LIGHT if is_act else BG_CARD
        ec = BLUE if is_act else BORDER
        fw = "bold" if is_act else "normal"
        fc = BLUE if is_act else TEXT_SEC
        ax_bg.add_patch(patches.FancyBboxPatch((tx, 7), w, 30, boxstyle="round,pad=1,rounding_size=5",
                                               facecolor=bg, edgecolor=ec, linewidth=1.2 if is_act else 0.8))
        ax_bg.text(tx + w/2, 22, pname, fontsize=8.8, fontweight=fw, color=fc, ha="center", va="center")
        tx += w + 12

    return fig, ax_bg


def draw_kpi_card(ax, x, y, w, h, label, value, sub, badge_txt, status="ok"):
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=2,rounding_size=10",
                                        facecolor=BG_CARD, edgecolor=BORDER, linewidth=1.1))
    ax.add_patch(patches.Rectangle((x, y + h - 4), w, 4, facecolor=BLUE, edgecolor="none"))
    ax.text(x + 14, y + h - 22, label, fontsize=8.8, fontweight="bold", color=TEXT_SEC, va="center")
    ax.text(x + 14, y + h - 55, value, fontsize=19, fontweight="bold", color=TEXT_MAIN, va="center")
    ax.text(x + 14, y + 18, sub, fontsize=8.0, color=TEXT_SEC, va="center")
    b_bg, b_fg = {
        "ok": (GREEN_BG, GREEN),
        "warn": (AMBER_BG, AMBER),
        "bad": (RED_BG, RED),
    }[status]
    bw = max(len(badge_txt) * 6.4 + 14, 72)
    ax.add_patch(patches.FancyBboxPatch((x + w - bw - 12, y + 10), bw, 20, boxstyle="round,pad=1,rounding_size=8",
                                        facecolor=b_bg, edgecolor="none"))
    ax.text(x + w - bw/2 - 12, y + 20, badge_txt, fontsize=7.8, fontweight="bold", color=b_fg, ha="center", va="center")


def draw_panel(ax, x, y, w, h, title, subtitle=""):
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=2,rounding_size=10",
                                        facecolor=BG_CARD, edgecolor=BORDER, linewidth=1.1))
    ax.text(x + 16, y + h - 20, title, fontsize=10.8, fontweight="bold", color=TEXT_MAIN, va="center")
    if subtitle:
        ax.text(x + 16, y + h - 38, subtitle, fontsize=8.3, color=TEXT_SEC, va="center")


def add_inner_axes(fig, x, y, w, h):
    return fig.add_axes([x / 1600.0, y / 900.0, w / 1600.0, h / 900.0], facecolor=BG_CARD)


def build_page1():
    fig, ax = new_pbi_canvas(0, "Page 1 — Synthèse Direction")
    k = D["kpi"]
    cards = [
        ("TOTAL PRODUCTION", "27 700 444 pcs", "Plan : 28,86 M pcs", "95,98 %", "ok"),
        ("TAUX DE RÉALISATION", "95,98 %", "Prod : 3 030 pcs/h", "Cible >= 95 %", "ok"),
        ("NON-CONFORMITÉ", "2,06 %", "Conf. : 97,94 %", "Cible <= 2,5 %", "ok"),
        ("ARRÊTS MACHINES", "1 042,9 h", "Dispo : 96,71 %", "M04 : 523,4 h", "warn"),
        ("RUPTURES DE STOCK", "2 articles", "Sous seuil : 13,3 %", "Cible : 0", "bad"),
        ("LIVRAISON À TEMPS", "79,90 %", "OTIF : 79,71 %", "Cible >= 90 %", "bad"),
    ]
    cw = 244
    for i, (lb, val, sb, bdg, st) in enumerate(cards):
        draw_kpi_card(ax, 28 + i * 260, 646, cw, 110, lb, val, sb, bdg, st)

    # Left panel: Monthly Plan vs Real
    draw_panel(ax, 28, 66, 940, 560, "Production planifiée vs réalisée & Taux de réalisation mensuel (2025)", "Décrochage estival juin–septembre sous 95 % lié aux arrêts de L2 / M04")
    ax1 = add_inner_axes(fig, 75, 115, 855, 445)
    m_keys = [f"2025-{m:02d}" for m in range(1, 13)]
    m_lbl = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
    p_m = [D["production_par_mois"][m]["plan"] / 1e6 for m in m_keys]
    f_m = [D["production_par_mois"][m]["fab"] / 1e6 for m in m_keys]
    att_m = [D["production_par_mois"][m]["atteinte_pct"] for m in m_keys]
    x = np.arange(12)
    ax1.bar(x - 0.18, p_m, width=0.35, color=BLUE_LIGHT, edgecolor=BLUE_SEC, label="Planifié (M pcs)")
    ax1.bar(x + 0.18, f_m, width=0.35, color=BLUE, label="Réalisé (M pcs)")
    ax1.set_xticks(x); ax1.set_xticklabels(m_lbl, fontsize=9)
    ax1.set_ylabel("Millions de pièces", fontsize=9); ax1.set_ylim(0, 3.1)
    ax1.grid(axis="y", color=SEP)
    ax1b = ax1.twinx()
    ax1b.plot(x, att_m, color=RED, marker="o", linewidth=2, label="Taux réalisation (%)")
    ax1b.axhline(95.0, color=GREEN, linestyle="--", linewidth=1.2, label="Cible 95 %")
    ax1b.set_ylim(91, 99); ax1b.set_ylabel("Taux réalisation (%)", fontsize=9, color=RED)
    l1, lb1 = ax1.get_legend_handles_labels(); l2, lb2 = ax1b.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="upper left", ncol=4, fontsize=8, frameon=True, facecolor=BG_CARD)

    # Right panel: Alerts & Executive interpretation
    draw_panel(ax, 988, 66, 584, 560, "Alertes prioritaires & Interprétation Direction", "Pourquoi les moyennes globales ne doivent pas masquer les écarts locaux")
    alerts = [
        ("Ligne L2 (P01, P02, P03)", "92,75 % réal. | 3,79 % rebut", "ÉCART", RED_BG, RED),
        ("Machine M04 (Souffleuse S1)", "86,81 % dispo | 523,4 h arrêt", "CRITIQUE", RED_BG, RED),
        ("Fournisseurs F04 & F07", "OTIF 44,68 % et 53,33 %", "CRITIQUE", RED_BG, RED),
        ("Stocks A02 & A15 (31/12)", "Rupture (0 en stock)", "RUPTURE", RED_BG, RED),
        ("Qualité P03 & P01", "NC 3,44 % et 3,05 % (> 2,5 %)", "VIGILANCE", AMBER_BG, AMBER),
    ]
    ay = 535
    for dom, det, bdg, bbg, bfg in alerts:
        ax.add_patch(patches.FancyBboxPatch((1008, ay), 544, 56, boxstyle="round,pad=1,rounding_size=7",
                                            facecolor=BG_SEC, edgecolor=BORDER, linewidth=0.9))
        ax.text(1022, ay + 36, dom, fontsize=9.5, fontweight="bold", color=TEXT_MAIN, va="center")
        ax.text(1022, ay + 16, det, fontsize=8.5, color=TEXT_SEC, va="center")
        ax.add_patch(patches.FancyBboxPatch((1448, ay + 17), 90, 22, boxstyle="round,pad=1,rounding_size=6",
                                            facecolor=bbg, edgecolor="none"))
        ax.text(1493, ay + 28, bdg, fontsize=8.0, fontweight="bold", color=bfg, ha="center", va="center")
        ay -= 68

    ax.add_patch(patches.FancyBboxPatch((1008, 86), 544, 155, boxstyle="round,pad=2,rounding_size=8",
                                        facecolor="#EFF6FF", edgecolor=BLUE_SEC, linewidth=1.0))
    ax.text(1022, 222, "Synthèse analytique :", fontsize=9.5, fontweight="bold", color=BLUE, va="center")
    interp = (
        "• Les taux consolidés (95,98 % réal., 96,71 % dispo.) atteignent les cibles.\n"
        "• L'analyse détaillée révèle 3 goulots : M04 (50,2 % des arrêts usine),\n"
        "  la dérive estivale de L2 (rebut 3,79 %), et les retards F04/F07\n"
        "  provoquant 2 ruptures fin décembre (résine A02 et joint A15).\n"
        "• Priorité : préventif M04 + sécurisation A02/A15 + réallocation F04/F07."
    )
    ax.text(1022, 148, interp, fontsize=8.5, color=TEXT_MAIN, va="center", linespacing=1.45)

    plt.savefig(os.path.join(OUT_DIR, "Dashboard_Page1_Synthese_Direction.png"), dpi=130)
    plt.close(fig)


def build_page2():
    fig, ax = new_pbi_canvas(1, "Page 2 — Production & Qualité")
    k = D["kpi"]
    cards = [
        ("VOLUME RÉALISÉ", "27 700 444 pcs", "1 239 ordres valides", "95,98 %", "ok"),
        ("PRODUCTIVITÉ", "3 029,6 pcs/h", "9 143,2 h fonctionnement", "L3 : 4 152", "ok"),
        ("TAUX DE REBUT LIGNE", "2,62 %", "726 040 pcs rebutées", "L2 : 3,79 %", "warn"),
        ("QUANTITÉ INSPECTÉE", "1 908 238 pcs", "615 contrôles de lots", "~50 % des OF", "ok"),
        ("TAUX DE CONFORMITÉ", "97,94 %", "Défauts : 2,06 % (39 249)", "P03 : 3,44 % déf.", "ok"),
    ]
    for i, (lb, val, sb, bdg, st) in enumerate(cards):
        draw_kpi_card(ax, 28 + i * 312, 646, 296, 110, lb, val, sb, bdg, st)

    # Top-Left: Production & Productivité par ligne
    draw_panel(ax, 28, 360, 760, 266, "Production réalisée vs planifiée & Productivité par ligne", "L1 et L3 dépassent 97,4 % ; L2 chute à 92,75 %")
    ax1 = add_inner_axes(fig, 75, 395, 680, 180)
    lignes = ["L1", "L2", "L3"]
    att_l = [D["production_par_ligne"][l]["atteinte_pct"] for l in lignes]
    reb_l = [D["production_par_ligne"][l]["rebut_pct"] for l in lignes]
    lx = np.arange(3)
    b1 = ax1.bar(lx - 0.16, att_l, width=0.3, color=[GREEN, RED, GREEN], label="Réalisation (%)")
    ax1.axhline(95, color=BLUE, linestyle="--", linewidth=1.1, label="Cible 95 %")
    ax1.set_xticks(lx); ax1.set_xticklabels(["L1 Extrusion\n(3 063 pcs/h)", "L2 Inj./Souffl.\n(2 396 pcs/h)", "L3 Bouchons\n(4 152 pcs/h)"], fontsize=8.5)
    ax1.set_ylim(85, 102); ax1.grid(axis="y", color=SEP)
    for b, v in zip(b1, att_l):
        ax1.text(b.get_x() + b.get_width()/2, v + 0.5, f"{v:.2f}%", ha="center", fontsize=8.5, fontweight="bold")
    ax1b = ax1.twinx()
    ax1b.bar(lx + 0.16, reb_l, width=0.3, color=AMBER, alpha=0.85, label="Rebut (%)")
    ax1b.set_ylim(0, 6); ax1b.set_ylabel("Rebut (%)", fontsize=8.5, color=AMBER)

    # Top-Right: Pareto causes de non-conformité
    draw_panel(ax, 808, 360, 764, 266, "Pareto des causes de non-conformité (FAIT_QUALITÉ)", "Les 3 premières causes cumulent 78,9 % des 39 249 pièces défectueuses")
    ax2 = add_inner_axes(fig, 860, 398, 665, 175)
    causes = sorted(D["qualite_par_cause"].items(), key=lambda kv: kv[1], reverse=True)
    cn = [c[0] for c in causes]; cv = [c[1] for c in causes]
    cum = np.cumsum(cv) / sum(cv) * 100
    cx = np.arange(len(cn))
    ax2.bar(cx, cv, color=BLUE, width=0.5)
    ax2.set_xticks(cx); ax2.set_xticklabels([s.replace(" ", "\n") for s in cn], fontsize=7.8)
    ax2.grid(axis="y", color=SEP)
    ax2b = ax2.twinx()
    ax2b.plot(cx, cum, color=RED, marker="o", linewidth=1.8)
    ax2b.axhline(80, color=AMBER, linestyle="--", linewidth=1)
    ax2b.set_ylim(0, 112); ax2b.set_ylabel("Cumul %", fontsize=8.5, color=RED)

    # Bottom-Left: Table by product
    draw_panel(ax, 28, 66, 760, 274, "Détail par produit fini (Unité homogène : pièce)", "P01, P02 et P03 (Ligne L2) concentrent les rebuts et défauts au contrôle")
    rows_p = [
        ("P01 (L2)", "Bouteille PET 1,5 L Eau", "4 402 263", "92,75 %", "3,80 %", "3,05 %"),
        ("P02 (L2)", "Bouteille PET 0,5 L Jus", "2 035 530", "92,74 %", "3,82 %", "2,55 %"),
        ("P03 (L2)", "Flacon HDPE 1 L Lait", "2 056 291", "92,77 %", "3,74 %", "3,44 %"),
        ("P04 (L1)", "Barquette PP 500 g", "5 247 867", "97,65 %", "2,14 %", "1,66 %"),
        ("P05 (L1)", "Pot Yaourt PS 125 g", "6 129 351", "97,45 %", "2,07 %", "1,62 %"),
        ("P06 (L3)", "Bouchon PEHD 28 mm", "7 829 142", "97,40 %", "2,11 %", "1,63 %"),
    ]
    ax.add_patch(patches.Rectangle((44, 266), 728, 24, facecolor=BLUE_LIGHT, edgecolor=BORDER))
    cols_x = [52, 145, 365, 480, 575, 670]
    for cx0, hd in zip(cols_x, ["Produit", "Désignation", "Fabriqué", "Réal.", "Rebut", "Défauts"]):
        ax.text(cx0, 278, hd, fontsize=8.3, fontweight="bold", color=TEXT_MAIN, va="center")
    ry = 246
    for idx_r, r in enumerate(rows_p):
        if idx_r % 2 == 1:
            ax.add_patch(patches.Rectangle((44, ry - 11), 728, 24, facecolor=BG_SEC, edgecolor="none"))
        for cx0, val in zip(cols_x, r):
            col_t = RED if ("3,8" in val or "3,7" in val or "3,44" in val or "3,05" in val or "92,7" in val) else TEXT_MAIN
            ax.text(cx0, ry, val, fontsize=8.2, color=col_t, va="center")
        ry -= 27

    # Bottom-Right: Monthly defects trend
    draw_panel(ax, 808, 66, 764, 274, "Évolution mensuelle du taux de défauts contrôle (%) & rebuts (%)", "Pic de non-conformité de juin à septembre (jusqu'à 2,45 % en juin)")
    ax3 = add_inner_axes(fig, 860, 102, 685, 185)
    m_keys = [f"2025-{m:02d}" for m in range(1, 13)]
    m_lbl = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
    nc_m = [D["qualite_par_mois"][m]["nc_pct"] for m in m_keys]
    reb_m = [D["production_par_mois"][m]["rebut_pct"] for m in m_keys]
    xm = np.arange(12)
    ax3.plot(xm, reb_m, color=AMBER, marker="s", linewidth=2, label="Rebut ligne (%)")
    ax3.plot(xm, nc_m, color=BLUE, marker="o", linewidth=2, label="Défauts contrôle (%)")
    ax3.axhline(2.5, color=RED, linestyle="--", linewidth=1, label="Seuil NC 2,5 %")
    ax3.set_xticks(xm); ax3.set_xticklabels(m_lbl, fontsize=8.5)
    ax3.set_ylim(1.4, 3.4); ax3.grid(axis="y", color=SEP)
    ax3.legend(loc="upper right", ncol=3, fontsize=8, frameon=True, facecolor=BG_CARD)

    plt.savefig(os.path.join(OUT_DIR, "Dashboard_Page2_Production_Qualite.png"), dpi=130)
    plt.close(fig)


def build_page3():
    fig, ax = new_pbi_canvas(2, "Page 3 — Maintenance & Machines")
    cards = [
        ("PANNES CORRECTIVES", "196", "+ 31 préventives", "2 en cours", "warn"),
        ("TEMPS D'ARRÊT TOTAL", "1 042,89 h", "Sur 31 744 h plan.", "M04 = 523,4 h", "bad"),
        ("DISPONIBILITÉ MACHINES", "96,71 %", "Base Calendrier", "M04 : 86,81 %", "ok"),
        ("MTTR (CLÔTURÉES)", "3,96 h", "194 clôturées", "M04 : 6,21 h", "ok"),
        ("COÛTS SIMULÉS", "216 785 TND", "Hypothèse pédag.", "M04 : 48,8 %", "warn"),
    ]
    for i, (lb, val, sb, bdg, st) in enumerate(cards):
        draw_kpi_card(ax, 28 + i * 312, 646, 296, 110, lb, val, sb, bdg, st)

    # Left: Machine downtime bar + causes
    draw_panel(ax, 28, 360, 760, 266, "Heures d'arrêt non planifiées par machine (2025)", "M04 (Souffleuse S1, mise en service 2016) concentre 50,2 % des arrêts")
    ax1 = add_inner_axes(fig, 75, 398, 680, 175)
    mids = list(D["maintenance_par_machine"].keys())
    m_arr = [D["maintenance_par_machine"][m]["HeuresArretNonPlan"] for m in mids]
    mx = np.arange(len(mids))
    bars = ax1.bar(mx, m_arr, color=[RED if m == "M04" else BLUE for m in mids], width=0.52)
    ax1.set_xticks(mx); ax1.set_xticklabels(mids, fontsize=9)
    ax1.set_ylim(0, 620); ax1.grid(axis="y", color=SEP)
    for b, h in zip(bars, m_arr):
        ax1.text(b.get_x() + b.get_width()/2, h + 12, f"{h:.0f}h", ha="center", fontsize=8.5, fontweight="bold")

    # Right: Monthly trend
    draw_panel(ax, 808, 360, 764, 266, "Tendance mensuelle des arrêts (h) & Disponibilité (%)", "Forte dégradation estivale juin–août (jusqu'à 176,8 h en juillet)")
    ax2 = add_inner_axes(fig, 860, 398, 665, 175)
    m_keys = [f"2025-{m:02d}" for m in range(1, 13)]
    m_lbl = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
    arr_m = [D["maintenance_par_mois"][m]["HeuresArret"] for m in m_keys]
    disp_m = [D["maintenance_par_mois"][m]["DisponibilitePct"] for m in m_keys]
    xm = np.arange(12)
    ax2.bar(xm, arr_m, color=BLUE_LIGHT, edgecolor=BLUE, width=0.5)
    ax2.set_xticks(xm); ax2.set_xticklabels(m_lbl, fontsize=8.5)
    ax2.grid(axis="y", color=SEP)
    ax2b = ax2.twinx()
    ax2b.plot(xm, disp_m, color=RED, marker="o", linewidth=1.8)
    ax2b.axhline(90.0, color=GREEN, linestyle="--", linewidth=1)
    ax2b.set_ylim(90, 100); ax2b.set_ylabel("Dispo %", fontsize=8.5, color=RED)

    # Bottom-Left: Machine ranking table
    draw_panel(ax, 28, 66, 980, 274, "Classement des machines par criticité (Maintenance corrective & coûts simulés)", "Disponibilité calculée sur 3 968 h d'ouverture planifiées par machine")
    ax.add_patch(patches.Rectangle((44, 270), 948, 22, facecolor=BLUE_LIGHT, edgecolor=BORDER))
    cols_m = [52, 115, 365, 435, 515, 615, 725, 845]
    for cx0, hd in zip(cols_m, ["ID", "Machine", "Ligne", "Pannes", "Arrêts", "Dispo.", "MTTR", "Coût (TND)"]):
        ax.text(cx0, 281, hd, fontsize=8.2, fontweight="bold", color=TEXT_MAIN, va="center")
    ry = 252
    m_sorted = sorted(D["maintenance_par_machine"].items(), key=lambda kv: kv[1]["HeuresArretNonPlan"], reverse=True)
    for idx_r, (mid, m) in enumerate(m_sorted):
        if idx_r % 2 == 1:
            ax.add_patch(patches.Rectangle((44, ry - 10), 948, 21, facecolor=BG_SEC, edgecolor="none"))
        vals = [mid, m["LibelléMachine"], m["LigneID"], str(m["NbIncidentsCorrectifs"]), f"{m['HeuresArretNonPlan']:.1f} h", f"{m['DisponibilitePct']:.2f} %", f"{m['MTTRCorrectifHeures']:.2f} h", f"{m['CoutTotalTND']:,.0f}".replace(",", " ")]
        for cx0, v in zip(cols_m, vals):
            ax.text(cx0, ry, v, fontsize=8.0, fontweight="bold" if mid == "M04" else "normal", color=RED if mid == "M04" else TEXT_MAIN, va="center")
        ry -= 22

    # Bottom-Right: Failure causes
    draw_panel(ax, 1028, 66, 544, 274, "Répartition par type de panne corrective", "Fuites hydrauliques et surchauffes dominent")
    ax3 = add_inner_axes(fig, 1140, 96, 405, 195)
    mc = sorted(D["maintenance_par_cause"].items(), key=lambda kv: kv[1]["heures_arret"], reverse=True)
    cn = [x[0] for x in mc]; ch = [x[1]["heures_arret"] for x in mc]
    yc = np.arange(len(cn))
    ax3.barh(yc, ch, color=BLUE, height=0.55)
    ax3.set_yticks(yc); ax3.set_yticklabels(cn, fontsize=8.2)
    ax3.invert_yaxis(); ax3.set_xlim(0, max(ch)*1.25); ax3.grid(axis="x", color=SEP)
    for yi, h in zip(yc, ch):
        ax3.text(h + 6, yi, f"{h:.0f} h", va="center", fontsize=8)

    plt.savefig(os.path.join(OUT_DIR, "Dashboard_Page3_Maintenance_Machines.png"), dpi=130)
    plt.close(fig)


def build_page4():
    fig, ax = new_pbi_canvas(3, "Page 4 — Stocks & Approvisionnement")
    k = D["kpi"]
    cards = [
        ("VALEUR STOCK (31/12)", "984 282 TND", "Stock moyen : 629 811 TND", "Surstock A04/A06", "warn"),
        ("ARTICLES SOUS SEUIL", "2 / 15 (13,3 %)", "A02 (HDPE) & A15 (Joint)", "Cible <= 10 %", "bad"),
        ("INCIDENTS DE RUPTURE", "2 ruptures", "Stock <= 0 au 31/12/2025", "Cible : 0", "bad"),
        ("ROTATION DES STOCKS", "2,56 tours/an", "Calcul homogène en TND", "A15 : 9,12 /an", "ok"),
        ("OTIF FOURNISSEURS", "79,71 %", "Ponctualité : 79,90 %", "F04 : 44,68 %", "bad"),
    ]
    for i, (lb, val, sb, bdg, st) in enumerate(cards):
        draw_kpi_card(ax, 28 + i * 312, 646, 296, 110, lb, val, sb, bdg, st)

    # Left: Stock vs Seuil
    draw_panel(ax, 28, 360, 760, 266, "Couverture stock de clôture vs Seuil minimum (Top 7 tendus)", "A02 et A15 tombent à 0 en fin d'année ; A06/A04 en surstockage")
    ax1 = add_inner_axes(fig, 130, 395, 625, 180)
    arts = sorted(D["stock_par_article"].items(), key=lambda kv: kv[1]["StockCloture"] / kv[1]["SeuilRéappro"])[:7]
    al = [f"{a[0]} ({a[1]['UnitéStock']})" for a in arts]
    ar = [a[1]["StockCloture"] / a[1]["SeuilRéappro"] * 100 for a in arts]
    ay = np.arange(len(al))
    bars_a = ax1.barh(ay, ar, color=[RED if r == 0 else (AMBER if r < 100 else GREEN) for r in ar], height=0.55)
    ax1.axvline(100, color=RED, linestyle="--", linewidth=1.2)
    ax1.set_yticks(ay); ax1.set_yticklabels(al, fontsize=8.3); ax1.invert_yaxis()
    ax1.set_xlim(0, max(ar)*1.18); ax1.grid(axis="x", color=SEP)
    for b, r in zip(bars_a, ar):
        ax1.text(r + 8, b.get_y() + b.get_height()/2, f"{r:.0f} %", va="center", fontsize=8)

    # Right: Supplier OTIF
    draw_panel(ax, 808, 360, 764, 266, "Performance livraison fournisseurs : OTIF (%) sur 414 lignes échues", "3 non échues (janv. 2026) et 12 annulées exclues du dénominateur")
    ax2 = add_inner_axes(fig, 860, 398, 685, 175)
    fs = sorted(D["fournisseurs_perf"].items(), key=lambda kv: kv[1]["TauxOTIFPct"])
    fl = [f[0] for f in fs]; fv = [f[1]["TauxOTIFPct"] for f in fs]
    fx = np.arange(len(fl))
    bars_f = ax2.bar(fx, fv, color=[RED if v < 75 else (AMBER if v < 90 else GREEN) for v in fv], width=0.55)
    ax2.axhline(90, color=BLUE, linestyle="--", linewidth=1.2)
    ax2.set_xticks(fx); ax2.set_xticklabels(fl, fontsize=8.5); ax2.set_ylim(0, 108)
    ax2.grid(axis="y", color=SEP)
    for b, v in zip(bars_f, fv):
        ax2.text(b.get_x() + b.get_width()/2, v + 2, f"{v:.1f}%", ha="center", fontsize=7.8)

    # Bottom-Left: Consumption monthly trend (TND)
    draw_panel(ax, 28, 66, 760, 274, "Consommation mensuelle valorisée (kTND) — 2025", "Valorisation homogène en TND évitant d'additionner kg, litres, pièces et rouleaux")
    ax3 = add_inner_axes(fig, 80, 102, 680, 185)
    m_keys = [f"2025-{m:02d}" for m in range(1, 13)]
    m_lbl = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
    cm = [D["stock_conso_mensuelle_tnd"][m] / 1000.0 for m in m_keys]
    xm = np.arange(12)
    ax3.plot(xm, cm, color=BLUE, marker="o", linewidth=2)
    ax3.fill_between(xm, cm, color=BLUE_LIGHT, alpha=0.5)
    ax3.set_xticks(xm); ax3.set_xticklabels(m_lbl, fontsize=8.5)
    ax3.set_ylabel("Milliers TND", fontsize=8.5); ax3.grid(axis="y", color=SEP)

    # Bottom-Right: Critical suppliers table
    draw_panel(ax, 808, 66, 764, 274, "Détail des fournisseurs critiques vs conformes (2025)", "Complétude globale des quantités commandées : 98,45 %")
    ax.add_patch(patches.Rectangle((824, 270), 732, 22, facecolor=BLUE_LIGHT, edgecolor=BORDER))
    cols_f = [832, 882, 1170, 1255, 1340, 1425, 1495]
    for cx0, hd in zip(cols_f, ["ID", "Fournisseur (fictif)", "Échues", "Retards", "Part.", "OTIF", "Statut"]):
        ax.text(cx0, 281, hd, fontsize=8.1, fontweight="bold", color=TEXT_MAIN, va="center")
    ry = 250
    for idx_r, (fid, f) in enumerate(fs[:7]):
        if idx_r % 2 == 1:
            ax.add_patch(patches.Rectangle((824, ry - 10), 732, 22, facecolor=BG_SEC, edgecolor="none"))
        st = "Critique" if f["TauxOTIFPct"] < 75 else ("Vigilance" if f["TauxOTIFPct"] < 90 else "Conforme")
        sc = RED if st == "Critique" else (AMBER if st == "Vigilance" else GREEN)
        vals = [fid, f["NomFournisseurFictif"][:28], str(f["LignesEchues"]), str(f["LignesEnRetard"]), str(f["LignesPartielles"]), f"{f['TauxOTIFPct']:.1f} %", st]
        for cx0, v in zip(cols_f, vals):
            ax.text(cx0, ry, v, fontsize=8.0, color=sc if v == st or (fid in ("F04", "F07") and "%" in v) else TEXT_MAIN, va="center")
        ry -= 24

    plt.savefig(os.path.join(OUT_DIR, "Dashboard_Page4_Stocks_Approvisionnement.png"), dpi=130)
    plt.close(fig)


def build_page5():
    fig, ax = new_pbi_canvas(4, "Page 5 — Qualité des Données & Décisions")
    k10 = D["kpi"]["KPI10_Taux_erreurs_donnees_avant_pct"]
    dt = k10["detail_types"]
    cards = [
        ("TOTAL ENREGISTREMENTS", "4 195 bruts", "4 167 valides", "5 tables faits", "ok"),
        ("DOUBLONS SUPPRIMÉS", str(dt["doublons"]), "Déduplication PK", "0 résiduel", "ok"),
        ("VALEURS MANQUANTES", str(dt["manquantes"]), "'Non renseigné'", "15 formats corr.", "ok"),
        ("ERREURS INVALIDES", str(dt["invalides_bloquantes"]), "Quarantaine PQ", "Règles R01–R08", "warn"),
        ("QUALITÉ AVANT → APRÈS", f"{k10['qualite_avant_pct']:.2f} %", "0,67 % → 0 % err.", "100,0 % après", "ok"),
    ]
    for i, (lb, val, sb, bdg, st) in enumerate(cards):
        draw_kpi_card(ax, 28 + i * 312, 646, 296, 110, lb, val, sb, bdg, st)

    # Top panel: Data quality audit table
    draw_panel(ax, 28, 385, 1544, 240, "Audit de qualité des données par table source (Avant / Après Power Query)", "Toutes les anomalies bloquantes sont interceptées et journalisées avant le modèle en étoile")
    ax.add_patch(patches.Rectangle((44, 558), 1512, 24, facecolor=BLUE_LIGHT, edgecolor=BORDER))
    cols_dq = [55, 310, 445, 580, 745, 920, 1085, 1235, 1395]
    for cx0, hd in zip(cols_dq, ["Table source", "Brutes", "Doublons", "Manquantes", "Invalides bloq.", "Formats corr.", "Nettoyées", "Qualité Avant", "Qualité Après"]):
        ax.text(cx0, 570, hd, fontsize=8.4, fontweight="bold", color=TEXT_MAIN, va="center")
    ry = 540
    for idx_r, q in enumerate(D["qualite_donnees_synthese"]):
        if idx_r % 2 == 1:
            ax.add_patch(patches.Rectangle((44, ry - 10), 1512, 22, facecolor=BG_SEC, edgecolor="none"))
        vals = [q["Table"], str(q["LignesBrutes"]), str(q["Doublons"]), str(q["ValeursManquantes"]), str(q["ValeursInvalides"]), str(q["NormalisationsFormat"]), str(q["LignesNettoyees"]), f"{q['TauxQualiteAvantPct']:.2f} %", "100,00 %"]
        for cx0, v in zip(cols_dq, vals):
            ax.text(cx0, ry, v, fontsize=8.4, color=GREEN if v == "100,00 %" else TEXT_MAIN, va="center")
        ry -= 24
    ax.add_patch(patches.Rectangle((44, ry - 10), 1512, 24, facecolor="#EFF6FF", edgecolor=BORDER))
    tot_v = ["TOTAL FAITS ÉVALUÉS", "4 195", str(dt["doublons"]), str(dt["manquantes"]), str(dt["invalides_bloquantes"]), str(dt["format_casse"]), "4 167", f"{k10['qualite_avant_pct']:.2f} %", "100,00 %"]
    for cx0, v in zip(cols_dq, tot_v):
        ax.text(cx0, ry + 1, v, fontsize=8.5, fontweight="bold", color=TEXT_MAIN, va="center")

    # Bottom panel: Action Prioritization Matrix
    draw_panel(ax, 28, 66, 1544, 300, "Matrice d'aide à la décision et plan d'actions priorisé", "Chaque recommandation est reliée à un constat mesuré, un responsable et un KPI de suivi")
    ax.add_patch(patches.Rectangle((44, 298), 1512, 24, facecolor=BLUE_LIGHT, edgecolor=BORDER))
    cols_ac = [55, 190, 515, 925, 1125, 1345]
    for cx0, hd in zip(cols_ac, ["Priorité", "Problème identifié (2025)", "Action corrective recommandée", "Service resp.", "Bénéfice attendu", "KPI suivi"]):
        ax.text(cx0, 310, hd, fontsize=8.4, fontweight="bold", color=TEXT_MAIN, va="center")
    actions = [
        ("P1 · Quick Win", "28 err. bloq. + 20 mineures", "Listes contrôlées Excel, format ISO et règles PQ R01–R10", "Analyste BI / Serv.", "0 erreur bloquante", "KPI Qualité = 100 %", GREEN),
        ("P1 · Urgent", "Ruptures A02/A15 ; OTIF F04/F07", "Rehausser stock sécurité + réallouer 40 % achats F01/F03/F06", "Achats / Magasin", "Fin ruptures ; OTIF >= 90 %", "Ruptures = 0", RED),
        ("P2 · Structurant", "M04 : 523,4 h arrêt (50,2 %)", "Maintenance préventive mensuelle M04 + kit joints A15", "Maintenance", "Dispo M04 >= 92 %", "Dispo & MTTR <= 4 h", BLUE),
        ("P2 · Qualité", "Rebut L2 3,79 % ; Pareto 78,9 %", "Standardiser paramètres T°/pression moules P01/P03", "Qualité / Chef L2", "Rebut L2 <= 2,8 %", "Taux défauts <= 2,5 %", BLUE),
        ("P3 · Gouvernance", "Moyennes lissées, loi 2004-63", "Nommer data owners, revue PDCA mensuelle agrégée", "Direction / Chefs", "Pilotage pérenne", "Adoption >= 90 %", TEXT_MAIN),
    ]
    ry = 272
    for idx_r, (pr, pb, ac, rs, bn, kp, col_p) in enumerate(actions):
        if idx_r % 2 == 1:
            ax.add_patch(patches.Rectangle((44, ry - 14), 1512, 34, facecolor=BG_SEC, edgecolor="none"))
        for cx0, v in zip(cols_ac, [pr, pb, ac, rs, bn, kp]):
            ax.text(cx0, ry, v, fontsize=8.3, fontweight="bold" if v == pr else "normal", color=col_p if v == pr else TEXT_MAIN, va="center")
        ry -= 38

    plt.savefig(os.path.join(OUT_DIR, "Dashboard_Page5_Qualite_Decisions.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    build_page1()
    build_page2()
    build_page3()
    build_page4()
    build_page5()
    print("5 captures Power BI Light-Theme (1600x900) générées.")
