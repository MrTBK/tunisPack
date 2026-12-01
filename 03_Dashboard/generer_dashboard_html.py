#!/usr/bin/env python3
"""
Génère la version interactive HTML du Tableau de Bord Power BI
(03_Dashboard/Tableau_de_Bord_TunisPack.html) STRICTEMENT EN THÈME CLAIR
(#FFFFFF / #F8FAFC / #2563EB / #DBEAFE / #172B4D), 100 % en français,
avec filtres croisés dynamiques (Mois, Ligne, Produit, Machine, Fournisseur)
alimentés directement par les CSV nettoyés et Resume_metriques_reconciliees.json.
CAS FICTIF — DONNÉES SIMULÉES À DES FINS PÉDAGOGIQUES — EXERCICE 2025.
"""

import csv
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(BASE, "04_Donnees", "Resume_metriques_reconciliees.json")
CLEAN_DIR = os.path.join(BASE, "04_Donnees", "CSV_Nettoyes")
SRC_DIR = os.path.join(BASE, "04_Donnees", "CSV_Sources")
DIM_DIR = os.path.join(SRC_DIR, "Dimensions")
OUT_HTML = os.path.join(BASE, "03_Dashboard", "Tableau_de_Bord_TunisPack.html")

with open(JSON_PATH, "r", encoding="utf-8") as f:
    resume = json.load(f)


def load_csv(path):
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


prod_clean = load_csv(os.path.join(CLEAN_DIR, "Production_Clean.csv"))
qual_clean = load_csv(os.path.join(CLEAN_DIR, "Qualite_Clean.csv"))
maint_clean = load_csv(os.path.join(CLEAN_DIR, "Maintenance_Clean.csv"))
cmd_clean = load_csv(os.path.join(CLEAN_DIR, "Commandes_Fournisseurs_Clean.csv"))
cal_ouv = load_csv(os.path.join(SRC_DIR, "Calendrier_Ouverture_Machines.csv"))

dim_prod = {r["ProduitID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_PRODUIT.csv"))}
dim_ligne = {r["LigneID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_LIGNE.csv"))}
dim_mach = {r["MachineID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_MACHINE.csv"))}
dim_fourn = {r["FournisseurID"]: r for r in load_csv(os.path.join(DIM_DIR, "DIM_FOURNISSEUR.csv"))}

# Pré-agrégats légers par grain compatible pour filtrage instantané dans le navigateur
prod_agg = {}
for r in prod_clean:
    k = f"{r['DateID'][:7]}|{r['LigneID']}|{r['ProduitID']}"
    b = prod_agg.setdefault(k, {"m": r["DateID"][:7], "l": r["LigneID"], "p": r["ProduitID"], "plan": 0, "fab": 0, "reb": 0, "h": 0.0, "n": 0})
    b["plan"] += int(r["QuantitéPlanifiée"])
    b["fab"] += int(r["QuantitéFabriquée"])
    b["reb"] += int(r["QuantitéRebut"])
    b["h"] += float(r["HeuresFonctionnement"])
    b["n"] += 1

qual_agg = {}
for r in qual_clean:
    p_ligne = dim_prod[r["ProduitID"]]["LignePrincipale"]
    k = f"{r['DateID'][:7]}|{p_ligne}|{r['ProduitID']}|{r['CauseDéfaut']}"
    b = qual_agg.setdefault(k, {"m": r["DateID"][:7], "l": p_ligne, "p": r["ProduitID"], "c": r["CauseDéfaut"], "ctrl": 0, "def": 0, "n": 0})
    b["ctrl"] += int(r["QuantitéContrôlée"])
    b["def"] += int(r["QuantitéDéfectueuse"])
    b["n"] += 1

maint_agg = []
for r in maint_clean:
    mid = r["MachineID"]
    maint_agg.append({
        "m": r["DateOuvertureID"][:7],
        "mid": mid,
        "l": dim_mach[mid]["LigneID"],
        "t": r["TypeIntervention"],
        "cause": r["CausePanne"],
        "st": r["Statut"],
        "arr": float(r["HeuresArrêt"]),
        "rep": float(r["HeuresRéparation"]),
        "cout": float(r["CoûtTND"]),
    })

ouv_agg = [
    {"m": r["AnnéeMois"], "mid": r["MachineID"], "l": r["LigneID"], "h": float(r["HeuresPlanifiéesOuverture"])}
    for r in cal_ouv
]

cmd_agg = [
    {
        "m": r["DatePromesseID"][:7],
        "fid": r["FournisseurID"],
        "aid": r["ArticleID"],
        "st": r["Statut"],
        "echue": r["DatePromesseID"] <= "2025-12-31",
        "qcmd": float(r["QuantitéCommandée"]),
        "qrec": float(r["QuantitéReçue"]),
        "otif": (r["Statut"] == "Reçue" and r["DatePromesseID"] <= "2025-12-31" and r["DateRéceptionID"] != "" and r["DateRéceptionID"] <= r["DatePromesseID"]),
    }
    for r in cmd_clean
]

payload = {
    "resume": resume,
    "prod_agg": list(prod_agg.values()),
    "qual_agg": list(qual_agg.values()),
    "maint_agg": maint_agg,
    "ouv_agg": ouv_agg,
    "cmd_agg": cmd_agg,
    "dim_prod": dim_prod,
    "dim_ligne": dim_ligne,
    "dim_mach": dim_mach,
    "dim_fourn": dim_fourn,
}

html_content = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TunisPack Industries — Tableau de Bord Power BI (Thème Clair)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg-main: #FFFFFF;
      --bg-canvas: #F8FAFC;
      --bg-card: #FFFFFF;
      --text-main: #172B4D;
      --text-sec: #64748B;
      --blue: #2563EB;
      --blue-sec: #60A5FA;
      --blue-light: #DBEAFE;
      --blue-soft: #EFF6FF;
      --green: #16A34A;
      --green-bg: #DCFCE7;
      --amber: #D97706;
      --amber-bg: #FEF3C7;
      --amber-text: #92400E;
      --red: #DC2626;
      --red-bg: #FEE2E2;
      --border: #E2E8F0;
      --sep: #F1F5F9;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, -apple-system, sans-serif;
      background-color: var(--bg-canvas);
      color: var(--text-main);
      min-height: 100vh;
      line-height: 1.45;
    }}
    .num, .mono {{
      font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
      font-variant-numeric: tabular-nums;
    }}
    /* En-tête Thème Clair strict avec filet supérieur bleu #2563EB */
    .top-header {{
      background: var(--bg-main);
      border-top: 4px solid var(--blue);
      border-bottom: 1px solid var(--border);
      position: sticky;
      top: 0;
      z-index: 40;
      box-shadow: 0 1px 4px rgba(23, 43, 77, 0.04);
    }}
    .top-header-inner {{
      max-width: 1480px;
      margin: 0 auto;
      padding: 12px 24px 10px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }}
    .brand h1 {{
      font-size: 20px;
      font-weight: 800;
      color: var(--text-main);
      text-wrap: balance;
      letter-spacing: -0.01em;
    }}
    .brand p {{
      font-size: 12.5px;
      color: var(--text-sec);
      margin-top: 2px;
      text-wrap: pretty;
    }}
    .sim-pill {{
      background: var(--amber-bg);
      border: 1px solid #FCD34D;
      color: var(--amber-text);
      font-size: 11.5px;
      font-weight: 700;
      padding: 6px 14px;
      border-radius: 8px;
      white-space: nowrap;
    }}

    /* Barre de segments (Slicers) */
    .slicers-wrap {{
      max-width: 1480px;
      margin: 14px auto 12px;
      padding: 0 24px;
    }}
    .slicers {{
      background: var(--bg-main);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 14px;
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: flex-end;
      box-shadow: 0 1px 2px rgba(23, 43, 77, 0.03);
    }}
    .slicer-group {{
      display: flex;
      flex-direction: column;
      gap: 3px;
      flex: 1 1 170px;
    }}
    .slicer-group label {{
      font-size: 10.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--text-sec);
    }}
    select {{
      font-family: inherit;
      font-size: 12.5px;
      font-weight: 500;
      padding: 7px 10px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: var(--bg-canvas);
      color: var(--text-main);
      cursor: pointer;
      transition: border-color 0.15s ease, background-color 0.15s ease;
    }}
    select:focus {{ outline: 2px solid var(--blue-light); border-color: var(--blue); background: var(--bg-main); }}
    button.reset-btn {{
      font-family: inherit;
      font-size: 12.5px;
      font-weight: 700;
      padding: 8px 16px;
      border-radius: 7px;
      border: 1px solid var(--blue-sec);
      background: var(--blue-light);
      color: var(--blue);
      cursor: pointer;
      transition: background-color 0.15s ease, transform 0.1s ease;
      white-space: nowrap;
    }}
    button.reset-btn:hover {{ background: #BFDBFE; }}
    button.reset-btn:active, .tab-btn:active {{ transform: scale(0.98); }}

    /* Navigation 5 pages Power BI */
    nav.tabs {{
      max-width: 1480px;
      margin: 0 auto 14px;
      padding: 0 24px;
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .tab-btn {{
      flex: 1 1 200px;
      border: 1px solid var(--border);
      background: var(--bg-main);
      padding: 9px 14px;
      border-radius: 8px;
      font-family: inherit;
      font-size: 12.8px;
      font-weight: 600;
      color: var(--text-sec);
      cursor: pointer;
      text-align: center;
      transition: all 0.15s ease;
    }}
    .tab-btn:hover {{ border-color: var(--blue-sec); color: var(--text-main); }}
    .tab-btn.active {{
      background: var(--blue-light);
      color: var(--blue);
      border: 1.5px solid var(--blue);
      font-weight: 700;
    }}

    main {{
      max-width: 1480px;
      margin: 0 auto 36px;
      padding: 0 24px;
    }}
    .page {{ display: none; }}
    .page.active {{ display: block; }}

    .question-bar {{
      background: var(--bg-main);
      border: 1px solid var(--border);
      border-left: 4px solid var(--blue);
      padding: 10px 14px;
      border-radius: 8px;
      margin-bottom: 14px;
      font-size: 12.8px;
      color: var(--text-main);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .question-bar .lvl {{ color: var(--blue); font-weight: 700; font-size: 12px; }}

    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 12px;
      margin-bottom: 14px;
    }}
    .card {{
      position: relative;
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 16px;
      box-shadow: 0 1px 3px rgba(23, 43, 77, 0.04);
      overflow: hidden;
    }}
    .kpi-card {{
      border-top: 3px solid var(--blue);
      padding-top: 12px;
    }}
    .kpi-label {{
      font-size: 11px;
      font-weight: 700;
      color: var(--text-sec);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    .kpi-value {{
      font-size: clamp(18px, 1.35vw, 22px);
      font-weight: 800;
      margin: 6px 0 6px;
      color: var(--text-main);
      white-space: nowrap;
    }}
    .kpi-meta {{
      font-size: 11.5px;
      color: var(--text-sec);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 6px;
    }}
    .pill {{
      padding: 2px 8px;
      border-radius: 6px;
      font-size: 11px;
      font-weight: 700;
      display: inline-block;
      white-space: nowrap;
    }}
    .pill.ok {{ background: var(--green-bg); color: #166534; }}
    .pill.warn {{ background: var(--amber-bg); color: var(--amber-text); }}
    .pill.bad {{ background: var(--red-bg); color: #991B1B; }}
    .pill.info {{ background: var(--blue-light); color: var(--blue); }}

    .bento-2 {{
      display: grid;
      grid-template-columns: 7fr 5fr;
      gap: 14px;
      margin-bottom: 14px;
    }}
    .bento-equal {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      margin-bottom: 14px;
    }}
    @media (max-width: 1000px) {{
      .bento-2, .bento-equal {{ grid-template-columns: 1fr; }}
    }}

    .card h3 {{
      font-size: 14.5px;
      font-weight: 700;
      color: var(--text-main);
      margin-bottom: 3px;
      text-wrap: balance;
    }}
    .card .sub {{
      font-size: 11.5px;
      color: var(--text-sec);
      margin-bottom: 12px;
      text-wrap: pretty;
    }}

    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 12px;
    }}
    th {{
      text-align: left;
      padding: 8px 9px;
      background: var(--blue-light);
      color: var(--text-main);
      font-weight: 700;
      border-bottom: 1.5px solid var(--blue-sec);
    }}
    td {{
      padding: 7px 9px;
      border-bottom: 1px solid var(--sep);
      vertical-align: middle;
    }}
    tbody tr:nth-child(even) td {{ background: var(--bg-canvas); }}
    tbody tr:hover td {{ background: var(--blue-soft); }}
    .right {{ text-align: right; }}

    .alert-item {{
      background: var(--bg-canvas);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 9px 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      margin-bottom: 8px;
    }}
    .alert-item strong {{ font-size: 12.5px; color: var(--text-main); display: block; }}
    .alert-item span.det {{ font-size: 11.5px; color: var(--text-sec); }}

    .synth-box {{
      background: var(--blue-soft);
      border: 1px solid var(--blue-sec);
      border-radius: 8px;
      padding: 12px 14px;
      font-size: 12.2px;
      color: var(--text-main);
      margin-top: 10px;
    }}
    .synth-box h4 {{ font-size: 12.5px; color: var(--blue); margin-bottom: 6px; }}
    .synth-box ul {{ padding-left: 16px; display: grid; gap: 4px; }}

    svg.chart {{ width: 100%; height: auto; display: block; }}
    .bar-row {{ margin-bottom: 9px; }}
    .bar-row-hd {{ display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 3px; gap: 8px; }}
    .bar-track {{ background: var(--sep); height: 10px; border-radius: 999px; overflow: hidden; border: 1px solid var(--border); }}
    .bar-fill {{ height: 100%; border-radius: 999px; transition: width 0.25s ease; }}
    .tooltip-note {{ font-size: 11px; color: var(--text-sec); margin-top: 8px; font-style: italic; }}
    footer.page-footer {{
      max-width: 1480px;
      margin: 0 auto 24px;
      padding: 0 24px;
      font-size: 11.5px;
      color: var(--text-sec);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }}
  </style>
</head>
<body>

<header class="top-header">
  <div class="top-header-inner">
    <div class="brand">
      <h1>TunisPack Industries — Pilotage Décisionnel Industriel</h1>
      <p>ESEN Manouba (2026–2027) · Groupe TunisPack : Med Aziz Tabakh, Wissal Jaafer, Ikbel Matmati · Encadrante : Ibtihel Jlassi · Actualisation : 31/12/2025</p>
    </div>
    <div class="sim-pill">Cas fictif — Données simulées à des fins pédagogiques — Exercice 2025</div>
  </div>
</header>

<div class="slicers-wrap">
  <div class="slicers">
    <div class="slicer-group">
      <label for="fMois">Exercice / Mois (2025)</label>
      <select id="fMois"><option value="ALL">2025 complet (Jan–Déc)</option></select>
    </div>
    <div class="slicer-group">
      <label for="fLigne">Ligne de fabrication</label>
      <select id="fLigne">
        <option value="ALL">Toutes (L1, L2, L3)</option>
        <option value="L1">L1 — Extrusion & Thermo.</option>
        <option value="L2">L2 — Injection & Soufflage</option>
        <option value="L3">L3 — Bouchonnerie</option>
      </select>
    </div>
    <div class="slicer-group">
      <label for="fProd">Produit fini</label>
      <select id="fProd"><option value="ALL">Tous (P01–P06)</option></select>
    </div>
    <div class="slicer-group">
      <label for="fMach">Machine</label>
      <select id="fMach"><option value="ALL">Toutes (M01–M08)</option></select>
    </div>
    <div class="slicer-group">
      <label for="fFourn">Fournisseur (fictif)</label>
      <select id="fFourn"><option value="ALL">Tous (F01–F10)</option></select>
    </div>
    <button class="reset-btn" id="btnReset">Effacer filtres</button>
  </div>
</div>

<nav class="tabs" role="tablist">
  <button class="tab-btn active" data-page="p1">1. Synthèse Direction</button>
  <button class="tab-btn" data-page="p2">2. Production & Qualité</button>
  <button class="tab-btn" data-page="p3">3. Maintenance & Machines</button>
  <button class="tab-btn" data-page="p4">4. Stocks & Approvisionnement</button>
  <button class="tab-btn" data-page="p5">5. Qualité Données & Décisions</button>
</nav>

<main>
  <!-- PAGE 1 : SYNTHÈSE DIRECTION -->
  <section id="p1" class="page active">
    <div class="question-bar">
      <span><strong>Page 1 — Synthèse Direction :</strong> Les indicateurs consolidés respectent-ils les cibles ou masquent-ils des dérives critiques sur certaines lignes, machines ou fournisseurs ?</span>
      <span class="lvl mono">Niveau Stratégique</span>
    </div>
    <div class="kpi-grid" id="p1-kpis"></div>
    <div class="bento-2">
      <div class="card">
        <h3>Production planifiée vs réalisée & Taux de réalisation mensuel (2025)</h3>
        <div class="sub">Unité homogène : millions de pièces · Ligne pointillée verte = cible 95 % (décrochage estival juin–sept. sur L2 / M04)</div>
        <div id="chart-p1-prod"></div>
      </div>
      <div class="card">
        <h3>Alertes prioritaires & Interprétation Direction</h3>
        <div class="sub">Pourquoi les moyennes globales ne doivent pas masquer les écarts locaux</div>
        <div class="alert-item">
          <div><strong>Ligne L2 (P01, P02, P03)</strong><span class="det">92,75 % réalisation | 3,79 % rebut | 2 396 pcs/h</span></div>
          <span class="pill bad">ÉCART</span>
        </div>
        <div class="alert-item">
          <div><strong>Machine M04 (Souffleuse S1)</strong><span class="det">86,81 % disponibilité | 523,4 h d'arrêt (50,2 % du total)</span></div>
          <span class="pill bad">CRITIQUE</span>
        </div>
        <div class="alert-item">
          <div><strong>Fournisseurs F04 & F07</strong><span class="det">OTIF 44,68 % (F04) et 53,33 % (F07)</span></div>
          <span class="pill bad">CRITIQUE</span>
        </div>
        <div class="alert-item">
          <div><strong>Stocks A02 & A15 (31/12/2025)</strong><span class="det">Rupture complète (0 en stock) en résine HDPE et joints</span></div>
          <span class="pill bad">RUPTURE</span>
        </div>
        <div class="alert-item">
          <div><strong>Qualité P03 & P01</strong><span class="det">Non-conformité 3,44 % (P03) et 3,05 % (P01) (&gt; 2,5 %)</span></div>
          <span class="pill warn">VIGILANCE</span>
        </div>
        <div class="synth-box">
          <h4>Synthèse analytique :</h4>
          <ul>
            <li>Les taux consolidés (95,98 % réal., 97,94 % conformité, 96,71 % dispo.) atteignent les cibles.</li>
            <li>La désagrégation révèle 3 goulots : <strong>M04</strong> (50,2 % des arrêts usine), la dérive estivale de <strong>L2</strong>, et les retards <strong>F04/F07</strong> provoquant 2 ruptures fin décembre (A02, A15).</li>
            <li>Priorité : préventif M04, sécurisation A02/A15 et réallocation F04/F07.</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <!-- PAGE 2 : PRODUCTION & QUALITÉ -->
  <section id="p2" class="page">
    <div class="question-bar">
      <span><strong>Page 2 — Production & Qualité :</strong> Quelles lignes, quels produits et quelles causes de non-conformité expliquent les écarts de volume et les pertes matière ?</span>
      <span class="lvl mono">Production & Contrôle Qualité</span>
    </div>
    <div class="kpi-grid" id="p2-kpis"></div>
    <div class="bento-equal">
      <div class="card">
        <h3>Réalisation (%), Rebut (%) & Productivité (pcs/h) par ligne</h3>
        <div class="sub">L1 (3 063 pcs/h) et L3 (4 152 pcs/h) tiennent &gt; 97,4 % ; L2 chute à 92,75 % (2 396 pcs/h)</div>
        <div id="chart-p2-lines"></div>
      </div>
      <div class="card">
        <h3>Pareto des causes de non-conformité (FAIT_QUALITÉ)</h3>
        <div class="sub">Les 3 premières causes (bavures, épaisseur, déformation thermique) cumulent 78,9 % des défauts</div>
        <div id="chart-p2-pareto"></div>
      </div>
    </div>
    <div class="bento-equal">
      <div class="card">
        <h3>Détail par produit fini (Unité homogène : pièce)</h3>
        <div class="sub">Distinction entre Taux de rebut ligne (sur fabriqué) et Défauts contrôle (sur inspecté)</div>
        <div id="table-p2-prod"></div>
      </div>
      <div class="card">
        <h3>Évolution mensuelle du taux de défauts (%) & rebuts (%)</h3>
        <div class="sub">Dégradation estivale marquée de juin à septembre (jusqu'à 2,45 % de défauts en juin)</div>
        <div id="chart-p2-trend"></div>
      </div>
    </div>
  </section>

  <!-- PAGE 3 : MAINTENANCE & MACHINES -->
  <section id="p3" class="page">
    <div class="question-bar">
      <span><strong>Page 3 — Maintenance & Machines :</strong> Quelles machines concentrent les arrêts non planifiés et quel est le délai moyen de réparation (MTTR) ?</span>
      <span class="lvl mono">Maintenance & Fiabilité</span>
    </div>
    <div class="kpi-grid" id="p3-kpis"></div>
    <div class="bento-equal">
      <div class="card">
        <h3>Heures d'arrêt non planifiées par machine (2025)</h3>
        <div class="sub">M04 (Souffleuse S1, mise en service 2016) concentre 50,2 % des arrêts totaux</div>
        <div id="chart-p3-mach"></div>
      </div>
      <div class="card">
        <h3>Tendance mensuelle des arrêts (h) & Disponibilité (%)</h3>
        <div class="sub">Pic estival juin–août (176,8 h en juillet ; 162,7 h en août ; dispo. usine 93,31 % en août)</div>
        <div id="chart-p3-trend"></div>
      </div>
    </div>
    <div class="bento-2">
      <div class="card">
        <h3>Classement des 8 machines par criticité</h3>
        <div class="sub">Disponibilité calculée sur dénominateur fiable Calendrier_Ouverture (3 968 h/machine/an) · Coûts simulés (TND)</div>
        <div id="table-p3-mach"></div>
      </div>
      <div class="card">
        <h3>Répartition des arrêts par type de panne corrective</h3>
        <div class="sub">Surchauffes moteur, capteurs, usure moule et fuites hydrauliques dominent</div>
        <div id="chart-p3-causes"></div>
        <p class="tooltip-note">Note méthodologique : 2 interventions correctives « En cours » au 31/12/2025 sont exclues du MTTR (194 clôturées retenues).</p>
      </div>
    </div>
  </section>

  <!-- PAGE 4 : STOCKS & APPROVISIONNEMENT -->
  <section id="p4" class="page">
    <div class="question-bar">
      <span><strong>Page 4 — Stocks & Approvisionnement :</strong> Quels articles sont en rupture ou surstockage, et quels fournisseurs dégradent le taux OTIF ?</span>
      <span class="lvl mono">Magasin & Achats</span>
    </div>
    <div class="kpi-grid" id="p4-kpis"></div>
    <div class="bento-equal">
      <div class="card">
        <h3>Couverture stock de clôture vs Seuil minimum (Top 7 tendus)</h3>
        <div class="sub">A02 (résine HDPE) et A15 (joint buse) tombent à 0 % fin décembre</div>
        <div id="chart-p4-cov"></div>
      </div>
      <div class="card">
        <h3>Performance livraison fournisseurs : OTIF (%) sur lignes échues</h3>
        <div class="sub">Exclut les 12 lignes annulées et les 3 commandes à promesse en janvier 2026 (cible ≥ 90 %)</div>
        <div id="chart-p4-otif"></div>
      </div>
    </div>
    <div class="bento-equal">
      <div class="card">
        <h3>Consommation mensuelle valorisée (milliers TND) & État des 15 articles</h3>
        <div class="sub">Valorisation homogène en TND (évite d'additionner kg, litres, pièces et rouleaux)</div>
        <div id="chart-p4-conso"></div>
        <div id="table-p4-stock" style="max-height:240px;overflow:auto;margin-top:10px;"></div>
      </div>
      <div class="card">
        <h3>Détail des 10 fournisseurs fictifs (2025)</h3>
        <div class="sub" id="sub-p4-comp">Complétude globale des quantités commandées : 98,45 %</div>
        <div id="table-p4-fourn"></div>
      </div>
    </div>
  </section>

  <!-- PAGE 5 : QUALITÉ DES DONNÉES & DÉCISIONS -->
  <section id="p5" class="page">
    <div class="question-bar">
      <span><strong>Page 5 — Qualité des Données & Décisions :</strong> Les sources sont-elles fiables après Power Query et quelles actions prioriser ?</span>
      <span class="lvl mono">Gouvernance & Plan d'Action PDCA</span>
    </div>
    <div class="kpi-grid" id="p5-kpis"></div>
    <div class="bento-2">
      <div class="card">
        <h3>Audit de la qualité des données par table source (Avant vs Après Power Query)</h3>
        <div class="sub">4 195 lignes brutes → 9 doublons et 19 erreurs métier mis en quarantaine → 4 167 lignes valides (100,00 %)</div>
        <div id="table-p5-dq"></div>
      </div>
      <div class="card">
        <h3>Cadre éthique, limites et gouvernance</h3>
        <div class="sub">Conformité ESEN Manouba et Loi organique tunisienne n° 2004-63 (INPDP)</div>
        <ul style="font-size:12.2px;padding-left:18px;display:grid;gap:7px;color:var(--text-main);">
          <li><strong>Données 100 % simulées :</strong> Entreprise fictive, graine fixe <code>20250101</code>, coûts et cibles pédagogiques en TND.</li>
          <li><strong>Règle 1-10-100 :</strong> Aucune correction silencieuse des valeurs substantielles ; les 19 violations métier restent tracées en quarantaine.</li>
          <li><strong>Corrélation ≠ Causalité :</strong> La coïncidence M04 ↔ dérive L2 est une hypothèse forte à confirmer par audit mécanique terrain.</li>
          <li><strong>Loi 2004-63 (INPDP) :</strong> Agrégation stricte par ligne, machine ou poste sans suivi nominatif des opérateurs.</li>
        </ul>
      </div>
    </div>
    <div class="card">
      <h3>Matrice d'aide à la décision et plan d'action priorisé</h3>
      <div class="sub">Ordonnancement Effort / Impact : Quick Wins (M1–M2) suivis des projets structurants (M2–M6) — Estimation financière indicative (Payback simulé ~0,65 an)</div>
      <table>
        <thead>
          <tr><th>Priorité</th><th>Problème identifié (2025)</th><th>Action corrective recommandée</th><th>Service resp.</th><th>Horizon</th><th>Bénéfice attendu</th><th>KPI suivi</th></tr>
        </thead>
        <tbody>
          <tr>
            <td><span class="pill bad">P1 · Quick Win</span></td>
            <td class="num">28 err. bloq. + 20 mineures</td>
            <td>Listes contrôlées Excel, formats ISO, champs obligatoires + règles Power Query</td>
            <td>Analyste BI & Services</td>
            <td>1 mois</td>
            <td>0 erreur bloquante ; fin des ressaisies</td>
            <td><strong>Qualité = 100 %</strong></td>
          </tr>
          <tr>
            <td><span class="pill bad">P1 · Urgent</span></td>
            <td class="num">Ruptures A02/A15 ; OTIF F04 44,7 % / F07 53,3 %</td>
            <td>Rehausser stock sécurité A02/A15 + réallouer 40 % achats vers F01/F03/F06</td>
            <td>Achats & Magasinier</td>
            <td>1–2 mois</td>
            <td>0 rupture ; sécurisation approvisionnements</td>
            <td><strong>Ruptures = 0 ; OTIF ≥ 90 %</strong></td>
          </tr>
          <tr>
            <td><span class="pill warn">P2 · Structurant</span></td>
            <td class="num">M04 : 523,4 h arrêt (50,2 %), Dispo 86,81 %, MTTR 6,21 h</td>
            <td>Plan préventif mensuel M04 (hydraulique / refroidissement) + kit joints A15</td>
            <td>Maintenance</td>
            <td>3 mois</td>
            <td>Dispo M04 ≥ 92 % ; reprise cadence L2</td>
            <td><strong>Dispo ≥ 92 % ; MTTR ≤ 4 h</strong></td>
          </tr>
          <tr>
            <td><span class="pill warn">P2 · Qualité</span></td>
            <td class="num">Rebut L2 3,79 % ; 78,9 % défauts (3 causes)</td>
            <td>Standardiser T°/pression moules P01/P03 et contrôle 1ère pièce systématique</td>
            <td>Qualité & Chef L2</td>
            <td>2–4 mois</td>
            <td>Rebut L2 ≤ 2,8 % ; baisse non-conformités</td>
            <td><strong>Défauts ≤ 2,5 %</strong></td>
          </tr>
          <tr>
            <td><span class="pill info">P3 · Gouvernance</span></td>
            <td class="num">Surstock A04/A06 ; moyennes globales trompeuses</td>
            <td>Réajuster plafonds A04/A06 ; nommer 1 data owner/service et revue mensuelle PDCA</td>
            <td>Direction & Chefs</td>
            <td>3–6 mois</td>
            <td>Réduction BFR et pilotage pérenne</td>
            <td><strong>Rotation 4–6/an ; Adoption ≥ 90 %</strong></td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</main>

<footer class="page-footer">
  <span>TunisPack Industries — Cas fictif — Données simulées à des fins pédagogiques — Exercice 2025 (graine 20250101)</span>
  <span>ESEN Manouba · Information and Digital Systems Management · 2026–2027</span>
</footer>

<script>
const DB = {json.dumps(payload, ensure_ascii=False)};

const MOIS_NOMS = {{
  "2025-01":"Janvier","2025-02":"Février","2025-03":"Mars","2025-04":"Avril",
  "2025-05":"Mai","2025-06":"Juin","2025-07":"Juillet","2025-08":"Août",
  "2025-09":"Septembre","2025-10":"Octobre","2025-11":"Novembre","2025-12":"Décembre"
}};
const MOIS_ABBR = {{
  "2025-01":"Jan","2025-02":"Fév","2025-03":"Mar","2025-04":"Avr",
  "2025-05":"Mai","2025-06":"Juin","2025-07":"Juil","2025-08":"Août",
  "2025-09":"Sep","2025-10":"Oct","2025-11":"Nov","2025-12":"Déc"
}};

const selMois = document.getElementById("fMois");
Object.entries(MOIS_NOMS).forEach(([k, v]) => {{
  const o = document.createElement("option"); o.value = k; o.textContent = v + " 2025"; selMois.appendChild(o);
}});
const selProd = document.getElementById("fProd");
Object.entries(DB.dim_prod).forEach(([k, v]) => {{
  const o = document.createElement("option"); o.value = k; o.textContent = `${{k}} — ${{v.LibelléProduit}} (${{v.LignePrincipale}})`; selProd.appendChild(o);
}});
const selMach = document.getElementById("fMach");
Object.entries(DB.dim_mach).forEach(([k, v]) => {{
  const o = document.createElement("option"); o.value = k; o.textContent = `${{k}} — ${{v.LibelléMachine}} (${{v.LigneID}})`; selMach.appendChild(o);
}});
const selFourn = document.getElementById("fFourn");
Object.entries(DB.dim_fourn).forEach(([k, v]) => {{
  const o = document.createElement("option"); o.value = k; o.textContent = `${{k}} — ${{v.NomFournisseurFictif}}`; selFourn.appendChild(o);
}});

function activatePage(pid) {{
  if (!document.getElementById(pid)) pid = "p1";
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.page === pid));
  document.querySelectorAll(".page").forEach(p => p.classList.toggle("active", p.id === pid));
}}
document.querySelectorAll(".tab-btn").forEach(btn => {{
  btn.addEventListener("click", () => {{
    activatePage(btn.dataset.page);
    if (history.replaceState) history.replaceState(null, "", "#" + btn.dataset.page);
  }});
}});
window.addEventListener("hashchange", () => {{
  const h = (location.hash || "#p1").replace("#", "");
  activatePage(h);
}});

function fmtInt(n) {{ return n == null ? "N.D." : Math.round(n).toLocaleString("fr-FR"); }}
function fmtDec(n, d=2) {{ return n == null || isNaN(n) ? "N.D." : n.toLocaleString("fr-FR", {{minimumFractionDigits: d, maximumFractionDigits: d}}); }}
function pill(cls, txt) {{ return `<span class="pill ${{cls}}">${{txt}}</span>`; }}
function kpiCard(title, value, sub, statusCls, badgeTxt) {{
  return `<div class="card kpi-card">
    <div class="kpi-label">${{title}}</div>
    <div class="kpi-value num">${{value}}</div>
    <div class="kpi-meta"><span>${{sub}}</span>${{pill(statusCls, badgeTxt)}}</div>
  </div>`;
}}

function renderAll() {{
  const fM = document.getElementById("fMois").value;
  const fL = document.getElementById("fLigne").value;
  const fP = document.getElementById("fProd").value;
  const fMa = document.getElementById("fMach").value;
  const fF = document.getElementById("fFourn").value;

  const prodF = DB.prod_agg.filter(r =>
    (fM === "ALL" || r.m === fM) && (fL === "ALL" || r.l === fL) && (fP === "ALL" || r.p === fP)
  );
  const sumPlan = prodF.reduce((s, r) => s + r.plan, 0);
  const sumFab = prodF.reduce((s, r) => s + r.fab, 0);
  const sumReb = prodF.reduce((s, r) => s + r.reb, 0);
  const sumHF = prodF.reduce((s, r) => s + r.h, 0);
  const sumOF = prodF.reduce((s, r) => s + r.n, 0);
  const pctAtt = sumPlan > 0 ? sumFab / sumPlan * 100 : null;
  const pctReb = sumFab > 0 ? sumReb / sumFab * 100 : null;
  const prodH = sumHF > 0 ? sumFab / sumHF : null;

  const qualF = DB.qual_agg.filter(r =>
    (fM === "ALL" || r.m === fM) && (fL === "ALL" || r.l === fL) && (fP === "ALL" || r.p === fP)
  );
  const sumCtrl = qualF.reduce((s, r) => s + r.ctrl, 0);
  const sumDef = qualF.reduce((s, r) => s + r.def, 0);
  const sumLots = qualF.reduce((s, r) => s + r.n, 0);
  const pctNC = sumCtrl > 0 ? sumDef / sumCtrl * 100 : null;
  const pctConf = pctNC != null ? 100 - pctNC : null;

  const maintF = DB.maint_agg.filter(r =>
    (fM === "ALL" || r.m === fM) && (fL === "ALL" || r.l === fL) && (fMa === "ALL" || r.mid === fMa)
  );
  const ouvF = DB.ouv_agg.filter(r =>
    (fM === "ALL" || r.m === fM) && (fL === "ALL" || r.l === fL) && (fMa === "ALL" || r.mid === fMa)
  );
  const sumOuv = ouvF.reduce((s, r) => s + r.h, 0);
  const corrF = maintF.filter(r => r.t === "Corrective");
  const prevF = maintF.filter(r => r.t === "Préventive");
  const sumArr = corrF.reduce((s, r) => s + r.arr, 0);
  const pctDispo = sumOuv > 0 ? (sumOuv - sumArr) / sumOuv * 100 : null;
  const closedCorr = corrF.filter(r => r.st === "Clôturée" && r.rep > 0);
  const openCorr = corrF.filter(r => r.st !== "Clôturée").length;
  const mttr = closedCorr.length > 0 ? closedCorr.reduce((s, r) => s + r.rep, 0) / closedCorr.length : null;
  const coutMaint = maintF.reduce((s, r) => s + r.cout, 0);

  const cmdF = DB.cmd_agg.filter(r => (fM === "ALL" || r.m === fM) && (fF === "ALL" || r.fid === fF));
  const echues = cmdF.filter(r => r.st !== "Annulée" && r.echue);
  const recues = echues.filter(r => r.st === "Reçue" || r.st === "Partielle");
  const otifN = echues.filter(r => r.otif).length;
  const pctPonc = recues.length > 0 ? otifN / recues.length * 100 : null;
  const pctOTIF = echues.length > 0 ? otifN / echues.length * 100 : null;
  const sumQCmd = echues.reduce((s, r) => s + r.qcmd, 0);
  const sumQRec = echues.reduce((s, r) => s + r.qrec, 0);
  const compPct = sumQCmd > 0 ? sumQRec / sumQCmd * 100 : null;

  const k6 = DB.resume.kpi.KPI06_Couverture_sous_seuil_pct;
  const k7 = DB.resume.kpi.KPI07_Rotation_stock_valeur;
  const k10 = DB.resume.kpi.KPI10_Taux_erreurs_donnees_avant_pct;

  // PAGE 1 KPIs (6 cartes alignées avec Capture Page 1)
  document.getElementById("p1-kpis").innerHTML =
    kpiCard("Total Production", fmtInt(sumFab) + " pcs", `Planifié : ${{fmtDec(sumPlan/1e6, 2)}} M pcs`, pctAtt >= 95 ? "ok" : "bad", fmtDec(pctAtt) + " %") +
    kpiCard("Taux de Réalisation", fmtDec(pctAtt) + " %", `Prod : ${{fmtDec(prodH, 0)}} pcs/h`, pctAtt >= 95 ? "ok" : "bad", pctAtt >= 95 ? "Cible ≥ 95 %" : "< 95 %") +
    kpiCard("Non-Conformité", fmtDec(pctNC) + " %", `Conf. : ${{fmtDec(pctConf)}} % (${{fmtInt(sumDef)}} déf.)`, pctNC <= 2.5 ? "ok" : "bad", pctNC <= 2.5 ? "Cible ≤ 2,5 %" : "> 2,5 %") +
    kpiCard("Arrêts Machines", fmtDec(sumArr, 1) + " h", `Dispo : ${{fmtDec(pctDispo)}} % (MTTR ${{fmtDec(mttr)}} h)`, pctDispo >= 90 ? "warn" : "bad", fMa === "ALL" ? "M04 : 523,4 h" : fMa) +
    kpiCard("Ruptures de Stock", k6.nb_rupture + " articles", `Sous seuil : ${{fmtDec(k6.valeur)}} % (A02, A15)`, "bad", "Cible : 0") +
    kpiCard("Livraison à Temps", fmtDec(pctPonc) + " %", `OTIF : ${{fmtDec(pctOTIF)}} % (${{otifN}}/${{echues.length}})`, pctOTIF >= 90 ? "ok" : "bad", "Cible ≥ 90 %");

  // Chart Page 1 : Planifié vs Fabriqué + Courbe Réalisation %
  const mKeys = Object.keys(MOIS_NOMS);
  const mStats = mKeys.map(mk => {{
    const rows = DB.prod_agg.filter(r => r.m === mk && (fL === "ALL" || r.l === fL) && (fP === "ALL" || r.p === fP));
    const p = rows.reduce((s, r) => s + r.plan, 0);
    const f = rows.reduce((s, r) => s + r.fab, 0);
    return {{ mk, lbl: MOIS_ABBR[mk], p, f, att: p>0 ? f/p*100 : 0 }};
  }});
  const maxV = Math.max(...mStats.map(x => Math.max(x.p, x.f)), 1);
  const minAtt = Math.min(...mStats.map(x => x.att), 91) - 1;
  const maxAtt = Math.max(...mStats.map(x => x.att), 99) + 0.5;
  const attY = v => 185 - ((v - minAtt) / Math.max(maxAtt - minAtt, 1)) * 145;
  let svg1 = `<svg class="chart" viewBox="0 0 740 250">`;
  [92, 94, 96, 98].forEach(g => {{
    const yg = attY(g);
    if (yg >= 25 && yg <= 190) {{
      svg1 += `<line x1="42" y1="${{yg}}" x2="700" y2="${{yg}}" stroke="#F1F5F9" stroke-width="1"/>`;
    }}
  }});
  const y95 = attY(95);
  svg1 += `<line x1="42" y1="${{y95}}" x2="700" y2="${{y95}}" stroke="#16A34A" stroke-width="1.5" stroke-dasharray="5,4"/>`;
  let pts1 = [];
  mStats.forEach((d, i) => {{
    const x0 = 50 + i * 54;
    const hp = (d.p / maxV) * 155;
    const hf = (d.f / maxV) * 155;
    const active = (fM === "ALL" || fM === d.mk) ? 1 : 0.35;
    svg1 += `<g opacity="${{active}}">
      <rect x="${{x0}}" y="${{185-hp}}" width="16" height="${{hp}}" rx="2" fill="#DBEAFE" stroke="#60A5FA" stroke-width="1"><title>${{d.lbl}} Planifié : ${{fmtInt(d.p)}} pcs</title></rect>
      <rect x="${{x0+18}}" y="${{185-hf}}" width="16" height="${{hf}}" rx="2" fill="#2563EB"><title>${{d.lbl}} Réalisé : ${{fmtInt(d.f)}} pcs (${{fmtDec(d.att)}} %)</title></rect>
      <text x="${{x0+17}}" y="203" text-anchor="middle" font-size="10.5" fill="#64748B">${{d.lbl}}</text>
      <text x="${{x0+17}}" y="218" text-anchor="middle" font-size="9.5" font-weight="700" fill="${{d.att < 95 ? '#DC2626' : '#16A34A'}}">${{d.att.toFixed(1)}}%</text>
    </g>`;
    pts1.push(`${{x0+17}},${{attY(d.att)}}`);
  }});
  svg1 += `<polyline fill="none" stroke="#DC2626" stroke-width="2.2" points="${{pts1.join(' ')}}"/>`;
  pts1.forEach((pt, idx) => {{
    const [cx, cy] = pt.split(",");
    svg1 += `<circle cx="${{cx}}" cy="${{cy}}" r="3.6" fill="#DC2626" stroke="#FFFFFF" stroke-width="1.2"><title>${{mStats[idx].lbl}} : ${{fmtDec(mStats[idx].att)}} %</title></circle>`;
  }});
  svg1 += `<text x="50" y="240" font-size="10.5" fill="#64748B">■ Planifié (bleu clair)   ■ Réalisé (bleu)   ● Taux réalisation % (rouge)   -- Cible 95 % (vert)</text></svg>`;
  document.getElementById("chart-p1-prod").innerHTML = svg1;

  // PAGE 2 : Production & Qualité
  document.getElementById("p2-kpis").innerHTML =
    kpiCard("Volume Réalisé", fmtInt(sumFab) + " pcs", `${{sumOF}} ordres valides`, pctAtt >= 95 ? "ok" : "bad", fmtDec(pctAtt) + " %") +
    kpiCard("Productivité", fmtDec(prodH, 1) + " pcs/h", `${{fmtDec(sumHF, 1)}} h fonctionnement`, prodH >= 3000 ? "ok" : "warn", "L3 : 4 152") +
    kpiCard("Taux de Rebut Ligne", fmtDec(pctReb) + " %", `${{fmtInt(sumReb)}} pcs rebutées`, pctReb <= 3 ? "warn" : "bad", "Cible ≤ 3,0 %") +
    kpiCard("Quantité Inspectée", fmtInt(sumCtrl) + " pcs", `${{sumLots}} contrôles de lots`, "info", "~50 % des OF") +
    kpiCard("Taux de Conformité", fmtDec(pctConf) + " %", `Défauts : ${{fmtDec(pctNC)}} % (${{fmtInt(sumDef)}})`, pctNC <= 2.5 ? "ok" : "bad", "Cible ≥ 97,5 %");

  const lignes = ["L1", "L2", "L3"];
  const lineBarsHtml = lignes.map(lid => {{
    const lr = prodF.filter(r => r.l === lid);
    const lp = lr.reduce((s,r)=>s+r.plan,0), lf = lr.reduce((s,r)=>s+r.fab,0), lrb = lr.reduce((s,r)=>s+r.reb,0), lh = lr.reduce((s,r)=>s+r.h,0);
    if (lp === 0) return "";
    const att = lf/lp*100, rbp = lrb/lf*100, ph = lh>0 ? lf/lh : 0;
    const ok = att >= 95;
    return `<div class="bar-row">
      <div class="bar-row-hd">
        <span><strong>${{lid}} — ${{DB.dim_ligne[lid].LibelléLigne}}</strong> (${{fmtInt(ph)}} pcs/h)</span>
        <span class="num">Réal. <strong style="color:${{ok?'#16A34A':'#DC2626'}}">${{fmtDec(att)}} %</strong> · Rebut ${{fmtDec(rbp)}} %</span>
      </div>
      <div class="bar-track"><div class="bar-fill" style="width:${{Math.min(att,100)}}%;background:${{ok?'#16A34A':'#DC2626'}};"></div></div>
    </div>`;
  }}).join("");
  document.getElementById("chart-p2-lines").innerHTML = lineBarsHtml || "<p class='sub'>Aucune donnée pour cette sélection.</p>";

  const causeTotals = {{}};
  qualF.forEach(r => {{ if (r.def > 0) causeTotals[r.c] = (causeTotals[r.c] || 0) + r.def; }});
  const cSorted = Object.entries(causeTotals).sort((a,b) => b[1]-a[1]);
  const maxC = cSorted.length ? cSorted[0][1] : 1;
  const sumC = cSorted.reduce((s,x)=>s+x[1],0) || 1;
  let cumC = 0;
  document.getElementById("chart-p2-pareto").innerHTML = cSorted.map(([c, v]) => {{
    cumC += v;
    const w = Math.round(v / maxC * 100);
    return `<div class="bar-row">
      <div class="bar-row-hd"><span><strong>${{c}}</strong></span><span class="num">${{fmtInt(v)}} pcs (${{fmtDec(v/sumC*100,1)}} % · Cumul ${{fmtDec(cumC/sumC*100,1)}} %)</span></div>
      <div class="bar-track"><div class="bar-fill" style="width:${{w}}%;background:#2563EB;"></div></div>
    </div>`;
  }}).join("") || "<p class='sub'>Aucun défaut sur cette sélection.</p>";

  const prodRowsHtml = Object.entries(DB.dim_prod).map(([pid, pinfo]) => {{
    const pr = prodF.filter(r => r.p === pid);
    const qr = qualF.filter(r => r.p === pid);
    const pl = pr.reduce((s,r)=>s+r.plan,0), fb = pr.reduce((s,r)=>s+r.fab,0), rb = pr.reduce((s,r)=>s+r.reb,0);
    const ct = qr.reduce((s,r)=>s+r.ctrl,0), df = qr.reduce((s,r)=>s+r.def,0);
    if (pl === 0) return "";
    const att = fb/pl*100, rbp = rb/fb*100, ncp = ct>0 ? df/ct*100 : null;
    return `<tr>
      <td><strong>${{pid}}</strong> (${{pinfo.LignePrincipale}}) — ${{pinfo.LibelléProduit}}</td>
      <td class="num right">${{fmtInt(fb)}}</td>
      <td class="num right">${{pill(att>=95?'ok':'bad', fmtDec(att)+"%")}}</td>
      <td class="num right">${{pill(rbp<=3?'ok':'bad', fmtDec(rbp)+"%")}}</td>
      <td class="num right">${{ncp==null?"N.D.":pill(ncp<=2.5?'ok':'bad', fmtDec(ncp)+"%")}}</td>
    </tr>`;
  }}).join("");
  document.getElementById("table-p2-prod").innerHTML = `<table><thead><tr><th>Produit fini</th><th class="right">Fabriqué</th><th class="right">Réal.</th><th class="right">Rebut</th><th class="right">Défauts</th></tr></thead><tbody>${{prodRowsHtml}}</tbody></table>`;

  const mqStats = mKeys.map(mk => {{
    const pr = DB.prod_agg.filter(r => r.m === mk && (fL === "ALL" || r.l === fL) && (fP === "ALL" || r.p === fP));
    const qr = DB.qual_agg.filter(r => r.m === mk && (fL === "ALL" || r.l === fL) && (fP === "ALL" || r.p === fP));
    const fb = pr.reduce((s,r)=>s+r.fab,0), rb = pr.reduce((s,r)=>s+r.reb,0);
    const ct = qr.reduce((s,r)=>s+r.ctrl,0), df = qr.reduce((s,r)=>s+r.def,0);
    return {{ lbl: MOIS_ABBR[mk], reb: fb>0?rb/fb*100:0, nc: ct>0?df/ct*100:0 }};
  }});
  const qy = v => 145 - ((v - 1.2) / 3.0) * 115;
  let svg2 = `<svg class="chart" viewBox="0 0 600 185">`;
  svg2 += `<line x1="36" y1="${{qy(2.5)}}" x2="575" y2="${{qy(2.5)}}" stroke="#DC2626" stroke-width="1.2" stroke-dasharray="4,4"/>`;
  let ptsR = [], ptsN = [];
  mqStats.forEach((d, i) => {{
    const cx = 54 + i * 46;
    ptsR.push(`${{cx}},${{qy(Math.min(Math.max(d.reb, 1.2), 4.2))}}`);
    ptsN.push(`${{cx}},${{qy(Math.min(Math.max(d.nc, 1.2), 4.2))}}`);
    svg2 += `<text x="${{cx}}" y="164" text-anchor="middle" font-size="10" fill="#64748B">${{d.lbl}}</text>`;
  }});
  svg2 += `<polyline fill="none" stroke="#D97706" stroke-width="2.2" points="${{ptsR.join(' ')}}"/>`;
  svg2 += `<polyline fill="none" stroke="#2563EB" stroke-width="2.2" points="${{ptsN.join(' ')}}"/>`;
  ptsR.forEach((pt, i) => {{
    const [cx, cy] = pt.split(",");
    svg2 += `<circle cx="${{cx}}" cy="${{cy}}" r="3.4" fill="#D97706"><title>${{mqStats[i].lbl}} Rebut : ${{fmtDec(mqStats[i].reb)}} %</title></circle>`;
  }});
  ptsN.forEach((pt, i) => {{
    const [cx, cy] = pt.split(",");
    svg2 += `<circle cx="${{cx}}" cy="${{cy}}" r="3.4" fill="#2563EB"><title>${{mqStats[i].lbl}} Défauts : ${{fmtDec(mqStats[i].nc)}} %</title></circle>`;
  }});
  svg2 += `<text x="36" y="180" font-size="10" fill="#64748B">● Rebut ligne % (ambre)   ● Défauts contrôle % (bleu)   -- Seuil NC 2,5 % (rouge)</text></svg>`;
  document.getElementById("chart-p2-trend").innerHTML = svg2;

  // PAGE 3 : Maintenance & Machines
  document.getElementById("p3-kpis").innerHTML =
    kpiCard("Pannes Correctives", fmtInt(corrF.length), `+ ${{prevF.length}} révisions préventives`, openCorr > 0 ? "warn" : "ok", `${{openCorr}} en cours`) +
    kpiCard("Temps d'Arrêt Total", fmtDec(sumArr, 2) + " h", `Sur ${{fmtInt(sumOuv)}} h ouverture`, sumArr > 200 ? "bad" : "ok", fMa === "ALL" ? "M04 : 523,4 h" : fMa) +
    kpiCard("Disponibilité Machines", fmtDec(pctDispo) + " %", "Dénominateur Calendrier_Ouv.", pctDispo >= 90 ? "ok" : "bad", pctDispo >= 90 ? "Cible ≥ 90 %" : "< 90 %") +
    kpiCard("MTTR (Clôturées)", fmtDec(mttr) + " h", `${{closedCorr.length}} clôturées`, mttr <= 4 ? "ok" : "bad", mttr <= 4 ? "Cible ≤ 4,0 h" : "> 4,0 h") +
    kpiCard("Coûts Simulés", fmtInt(coutMaint) + " TND", "Hypothèse pédagogique", "warn", "M04 : 48,8 %");

  const machStats = Object.entries(DB.dim_mach).map(([mid, minfo]) => {{
    if ((fL !== "ALL" && minfo.LigneID !== fL) || (fMa !== "ALL" && mid !== fMa)) return null;
    const mm = corrF.filter(r => r.mid === mid);
    const om = ouvF.filter(r => r.mid === mid).reduce((s,r)=>s+r.h,0);
    const ha = mm.reduce((s,r)=>s+r.arr,0);
    const mc = mm.filter(r => r.st === "Clôturée" && r.rep > 0);
    const mt = mc.length ? mc.reduce((s,r)=>s+r.rep,0)/mc.length : null;
    const dp = om > 0 ? (om - ha)/om*100 : null;
    const ct = maintF.filter(r => r.mid === mid).reduce((s,r)=>s+r.cout,0);
    return {{ mid, minfo, nb: mm.length, ha, mt, dp, ct }};
  }}).filter(Boolean).sort((a,b) => b.ha - a.ha);

  const maxH = Math.max(...machStats.map(x => x.ha), 1);
  let svg3m = `<svg class="chart" viewBox="0 0 600 190">`;
  machStats.forEach((d, i) => {{
    const x0 = 36 + i * 68;
    const h = (d.ha / maxH) * 128;
    const col = d.mid === "M04" ? "#DC2626" : "#2563EB";
    svg3m += `<rect x="${{x0}}" y="${{154-h}}" width="36" height="${{h}}" rx="3" fill="${{col}}"><title>${{d.mid}} : ${{fmtDec(d.ha,1)}} h</title></rect>
      <text x="${{x0+18}}" y="172" text-anchor="middle" font-size="10.5" font-weight="700" fill="#172B4D">${{d.mid}}</text>
      <text x="${{x0+18}}" y="${{148-h}}" text-anchor="middle" font-size="9.5" font-weight="700" fill="${{col}}">${{Math.round(d.ha)}}h</text>`;
  }});
  svg3m += `</svg>`;
  document.getElementById("chart-p3-mach").innerHTML = svg3m;

  const mMaint = mKeys.map(mk => {{
    const rows = DB.maint_agg.filter(r => r.m === mk && r.t === "Corrective" && (fL === "ALL" || r.l === fL) && (fMa === "ALL" || r.mid === fMa));
    const om = DB.ouv_agg.filter(r => r.m === mk && (fL === "ALL" || r.l === fL) && (fMa === "ALL" || r.mid === fMa)).reduce((s,r)=>s+r.h,0);
    const arr = rows.reduce((s,r)=>s+r.arr,0);
    return {{ lbl: MOIS_ABBR[mk], arr, disp: om>0?(om-arr)/om*100:100 }};
  }});
  const maxArr = Math.max(...mMaint.map(x=>x.arr), 1);
  let svg3t = `<svg class="chart" viewBox="0 0 600 190">`;
  mMaint.forEach((d, i) => {{
    const x0 = 26 + i * 46;
    const h = (d.arr / maxArr) * 125;
    svg3t += `<rect x="${{x0}}" y="${{152-h}}" width="26" height="${{h}}" rx="3" fill="${{d.arr > 100 ? '#FEE2E2' : '#DBEAFE'}}" stroke="${{d.arr > 100 ? '#DC2626' : '#2563EB'}}"><title>${{d.lbl}} : ${{fmtDec(d.arr,1)}} h (Dispo ${{fmtDec(d.disp)}} %)</title></rect>
      <text x="${{x0+13}}" y="170" text-anchor="middle" font-size="10" fill="#64748B">${{d.lbl}}</text>
      <text x="${{x0+13}}" y="${{147-h}}" text-anchor="middle" font-size="9" font-weight="700" fill="${{d.arr > 100 ? '#DC2626' : '#172B4D'}}">${{Math.round(d.arr)}}</text>`;
  }});
  svg3t += `</svg>`;
  document.getElementById("chart-p3-trend").innerHTML = svg3t;

  document.getElementById("table-p3-mach").innerHTML = `<table><thead><tr><th>Machine</th><th class="right">Pannes</th><th class="right">Arrêts</th><th class="right">Dispo.</th><th class="right">MTTR</th><th class="right">Coût simulé</th></tr></thead><tbody>${{
    machStats.map(d => `<tr>
      <td><strong>${{d.mid}}</strong> — ${{d.minfo.LibelléMachine}} (${{d.minfo.LigneID}})</td>
      <td class="num right">${{d.nb}}</td>
      <td class="num right">${{fmtDec(d.ha,1)}} h</td>
      <td class="num right">${{pill(d.dp>=90?'ok':'bad', fmtDec(d.dp)+"%")}}</td>
      <td class="num right">${{d.mt==null?"N.D.":fmtDec(d.mt)+" h"}}</td>
      <td class="num right">${{fmtInt(d.ct)}} TND</td>
    </tr>`).join("")
  }}</tbody></table>`;

  const causeArr = {{}};
  corrF.forEach(r => {{ causeArr[r.cause] = (causeArr[r.cause] || 0) + r.arr; }});
  const caSorted = Object.entries(causeArr).sort((a,b)=>b[1]-a[1]);
  const maxCA = caSorted.length ? caSorted[0][1] : 1;
  document.getElementById("chart-p3-causes").innerHTML = caSorted.map(([c, h]) => `<div class="bar-row">
    <div class="bar-row-hd"><span><strong>${{c}}</strong></span><span class="num">${{fmtDec(h,1)}} h</span></div>
    <div class="bar-track"><div class="bar-fill" style="width:${{Math.round(h/maxCA*100)}}%;background:#2563EB;"></div></div>
  </div>`).join("") || "<p class='sub'>Aucune panne corrective sur cette sélection.</p>";

  // PAGE 4 : Stocks & Fournisseurs
  document.getElementById("p4-kpis").innerHTML =
    kpiCard("Valeur Stock (31/12)", fmtInt(k6.val_stock_cloture_tnd) + " TND", `Moy. : ${{fmtInt(k7.stock_moy_tnd)}} TND`, "warn", "Surstock A04/A06") +
    kpiCard("Articles Sous Seuil", `${{k6.nb_sous_seuil}} / ${{k6.den}} (${{fmtDec(k6.valeur,1)}} %)`, "A02 (HDPE) & A15 (Joint)", "bad", "Cible ≤ 10 %") +
    kpiCard("Incidents de Rupture", k6.nb_rupture + " ruptures", "Stock ≤ 0 au 31/12/2025", "bad", "Cible : 0") +
    kpiCard("Rotation des Stocks", fmtDec(k7.valeur) + " tours/an", "Calcul homogène en TND", "ok", "A15 : 9,12/an") +
    kpiCard("OTIF Fournisseurs", fmtDec(pctOTIF) + " %", `Ponctualité : ${{fmtDec(pctPonc)}} %`, pctOTIF >= 90 ? "ok" : "bad", fF === "ALL" ? "F04 : 44,68 %" : fF);

  document.getElementById("sub-p4-comp").textContent = `Complétude des quantités commandées sur la sélection : ${{fmtDec(compPct)}} %`;

  const covEntries = Object.entries(DB.resume.stock_par_article)
    .map(([aid, a]) => ({{ aid, nom: a.LibelléArticle, u: a.UnitéStock, pct: a.SeuilRéappro > 0 ? a.StockCloture / a.SeuilRéappro * 100 : 0 }}))
    .sort((a,b) => a.pct - b.pct)
    .slice(0, 7);
  const maxCov = Math.max(...covEntries.map(x => x.pct), 100);
  document.getElementById("chart-p4-cov").innerHTML = covEntries.map(x => `<div class="bar-row">
    <div class="bar-row-hd"><span><strong>${{x.aid}}</strong> (${{x.u}}) — ${{x.nom}}</span><span class="num" style="color:${{x.pct<=100?'#DC2626':'#16A34A'}}">${{fmtInt(x.pct)}} % du seuil</span></div>
    <div class="bar-track"><div class="bar-fill" style="width:${{Math.max(Math.round(x.pct/maxCov*100), x.pct===0?2:0)}}%;background:${{x.pct<=100?'#DC2626':'#16A34A'}};"></div></div>
  </div>`).join("");

  const fStats = Object.entries(DB.dim_fourn).map(([fid, finfo]) => {{
    if (fF !== "ALL" && fid !== fF) return null;
    const fc = DB.cmd_agg.filter(r => r.fid === fid && (fM === "ALL" || r.m === fM) && r.st !== "Annulée" && r.echue);
    const fr = fc.filter(r => r.st === "Reçue" || r.st === "Partielle");
    const fp = fc.filter(r => r.st === "Partielle").length;
    const fo = fc.filter(r => r.otif).length;
    const otif = fc.length ? fo/fc.length*100 : null;
    const ponc = fr.length ? fo/fr.length*100 : null;
    return {{ fid, nom: finfo.NomFournisseurFictif, echues: fc.length, retards: fc.length - fo, part: fp, ponc, otif }};
  }}).filter(Boolean).sort((a,b) => (a.otif??999) - (b.otif??999));

  let svg4o = `<svg class="chart" viewBox="0 0 600 185">`;
  const y90 = 152 - (90 / 105) * 126;
  svg4o += `<line x1="28" y1="${{y90}}" x2="585" y2="${{y90}}" stroke="#2563EB" stroke-width="1.3" stroke-dasharray="5,4"/>`;
  fStats.forEach((d, i) => {{
    const x0 = 32 + i * 54;
    const v = d.otif || 0;
    const h = (v / 105) * 126;
    const col = v >= 90 ? "#16A34A" : (v >= 80 ? "#D97706" : "#DC2626");
    svg4o += `<rect x="${{x0}}" y="${{152-h}}" width="34" height="${{h}}" rx="3" fill="${{col}}"><title>${{d.fid}} : ${{fmtDec(v)}} % OTIF</title></rect>
      <text x="${{x0+17}}" y="170" text-anchor="middle" font-size="10.5" font-weight="700" fill="#172B4D">${{d.fid}}</text>
      <text x="${{x0+17}}" y="${{146-h}}" text-anchor="middle" font-size="9" font-weight="700" fill="${{col}}">${{v.toFixed(1)}}%</text>`;
  }});
  svg4o += `</svg>`;
  document.getElementById("chart-p4-otif").innerHTML = svg4o;

  const consoM = mKeys.map(mk => ({{ lbl: MOIS_ABBR[mk], val: (DB.resume.stock_conso_mensuelle_tnd[mk] || 0) / 1000 }}));
  const maxCM = Math.max(...consoM.map(x => x.val), 1);
  let svg4c = `<svg class="chart" viewBox="0 0 600 140">`;
  let ptsC = [];
  consoM.forEach((d, i) => {{
    const cx = 36 + i * 48;
    const cy = 112 - (d.val / maxCM) * 86;
    ptsC.push(`${{cx}},${{cy}}`);
    svg4c += `<text x="${{cx}}" y="130" text-anchor="middle" font-size="10" fill="#64748B">${{d.lbl}}</text>`;
  }});
  svg4c += `<polygon fill="#DBEAFE" opacity="0.55" points="36,112 ${{ptsC.join(' ')}} ${{36 + 11*48}},112"/>`;
  svg4c += `<polyline fill="none" stroke="#2563EB" stroke-width="2.2" points="${{ptsC.join(' ')}}"/>`;
  ptsC.forEach((pt, i) => {{
    const [cx, cy] = pt.split(",");
    svg4c += `<circle cx="${{cx}}" cy="${{cy}}" r="3.4" fill="#2563EB"><title>${{consoM[i].lbl}} : ${{fmtDec(consoM[i].val,1)}} kTND</title></circle>`;
  }});
  svg4c += `</svg>`;
  document.getElementById("chart-p4-conso").innerHTML = svg4c;

  const stRows = Object.entries(DB.resume.stock_par_article).map(([aid, a]) => {{
    const badge = a.EnRupture ? pill("bad", "RUPTURE") : (a.SousSeuil ? pill("warn", "Sous seuil") : (a.Surstock ? pill("info", "Surstock") : pill("ok", "OK")));
    return `<tr><td><strong>${{aid}}</strong> — ${{a.LibelléArticle}}</td><td>${{a.UnitéStock}}</td><td class="num right">${{fmtInt(a.StockCloture)}}</td><td class="num right">${{fmtInt(a.SeuilRéappro)}}</td><td class="num right">${{fmtDec(a.RotationAnnuelle)}}</td><td>${{badge}}</td></tr>`;
  }}).join("");
  document.getElementById("table-p4-stock").innerHTML = `<table><thead><tr><th>Article</th><th>Unité</th><th class="right">Clôture</th><th class="right">Seuil</th><th class="right">Rot./an</th><th>Statut</th></tr></thead><tbody>${{stRows}}</tbody></table>`;

  document.getElementById("table-p4-fourn").innerHTML = `<table><thead><tr><th>Fournisseur (fictif)</th><th class="right">Échues</th><th class="right">Retards</th><th class="right">Part.</th><th class="right">OTIF</th><th>Statut</th></tr></thead><tbody>${{
    fStats.map(d => `<tr>
      <td><strong>${{d.fid}}</strong> — ${{d.nom}}</td>
      <td class="num right">${{d.echues}}</td>
      <td class="num right">${{d.retards}}</td>
      <td class="num right">${{d.part}}</td>
      <td class="num right">${{d.otif==null?"N.D.":fmtDec(d.otif)+" %"}}</td>
      <td>${{d.otif>=90?pill("ok","Conforme"):(d.otif>=80?pill("warn","Vigilance"):pill("bad","Critique"))}}</td>
    </tr>`).join("")
  }}</tbody></table>`;

  // PAGE 5 : Qualité des données
  const dt = k10.detail_types;
  document.getElementById("p5-kpis").innerHTML =
    kpiCard("Total Enregistrements", fmtInt(k10.brutes) + " brutes", `${{fmtInt(k10.nettoyees)}} lignes valides`, "info", "5 tables faits") +
    kpiCard("Doublons Supprimés", String(dt.doublons), "Clés primaires exactes", "ok", "0 résiduel") +
    kpiCard("Valeurs Manquantes", String(dt.manquantes), "Complétées « Non renseigné »", "ok", `${{dt.format_casse}} formats corr.`) +
    kpiCard("Erreurs Invalides", String(dt.invalides_bloquantes), "Mises en quarantaine PQ", "bad", "Règles R01–R08") +
    kpiCard("Qualité Avant → Après", fmtDec(k10.qualite_avant_pct) + " %", `Erreur avant : ${{fmtDec(k10.valeur)}} %`, "ok", "100,00 % après");

  const dqRows = DB.resume.qualite_donnees_synthese.map(x => `<tr>
    <td><strong>${{x.Table}}</strong></td>
    <td class="num right">${{fmtInt(x.LignesBrutes)}}</td>
    <td class="num right">${{x.Doublons}}</td>
    <td class="num right">${{x.ValeursManquantes}}</td>
    <td class="num right">${{x.ValeursInvalides}}</td>
    <td class="num right">${{x.NormalisationsFormat}}</td>
    <td class="num right">${{fmtInt(x.LignesNettoyees)}}</td>
    <td class="num right">${{pill("warn", fmtDec(x.TauxQualiteAvantPct)+" %")}}</td>
    <td class="num right">${{pill("ok", "100,00 %")}}</td>
  </tr>`).join("");
  document.getElementById("table-p5-dq").innerHTML = `<table>
    <thead><tr><th>Table source</th><th class="right">Brutes</th><th class="right">Doubl.</th><th class="right">Manq.</th><th class="right">Inval.</th><th class="right">Formats</th><th class="right">Valides</th><th class="right">Qual. Avant</th><th class="right">Après PQ</th></tr></thead>
    <tbody>${{dqRows}}
      <tr style="font-weight:700;background:#EFF6FF;">
        <td>TOTAL FAITS</td><td class="num right">${{fmtInt(k10.brutes)}}</td><td class="num right">${{dt.doublons}}</td><td class="num right">${{dt.manquantes}}</td>
        <td class="num right">${{dt.invalides_bloquantes}}</td><td class="num right">${{dt.format_casse}}</td>
        <td class="num right">${{fmtInt(k10.nettoyees)}}</td><td class="num right">${{fmtDec(k10.qualite_avant_pct)}} %</td><td class="num right">${{pill("ok", "100,00 %")}}</td>
      </tr>
    </tbody>
  </table>`;
}}

["fMois", "fLigne", "fProd", "fMach", "fFourn"].forEach(id => document.getElementById(id).addEventListener("change", renderAll));
document.getElementById("btnReset").addEventListener("click", () => {{
  ["fMois", "fLigne", "fProd", "fMach", "fFourn"].forEach(id => document.getElementById(id).value = "ALL");
  renderAll();
}});

renderAll();
if (location.hash) activatePage(location.hash.replace("#", ""));
</script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
<script>
if (window.Lenis) {{
  const lenis = new Lenis({{ duration: 0.9, smoothWheel: true }});
  function raf(time) {{ lenis.raf(time); requestAnimationFrame(raf); }}
  requestAnimationFrame(raf);
}}
if (window.gsap) {{
  gsap.from(".card", {{ y: 10, opacity: 0, duration: 0.35, stagger: 0.03, ease: "power2.out", clearProps: "all" }});
}}
</script>
</body>
</html>
"""

os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_content)
print(f"Dashboard HTML Thème Clair généré -> {OUT_HTML}")
