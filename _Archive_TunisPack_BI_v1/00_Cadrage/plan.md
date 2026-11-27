# Plan Technique d’Exécution — Projet BI TunisPack Industries

## Phase 1 — Cadrage & Initialisation (`00_Cadrage/`)
* Formaliser `Hypotheses_et_perimetre.txt` et `Contributions_membres.txt` pour un groupe de 3 membres (`Med Aziz Tabakh`, `Wissal Jaafer`, `Ikbel Matmati`) avec reprise équilibrée des 4 pôles du guide.
* Référencer les exigences exactes de `guide_projets_esen2026-1.pdf` et les choix pédagogiques de `Guide_execution_projet_BI_TunisPack_FR.txt`.

## Phase 2 — Génération des Données Simulées & Dictionnaire (`01_Donnees_sources/`, `02_Preparation/`)
* Écrire un script Python déterministe (`seed = 20250101`) générant :
  * Les 6 dimensions dans `01_Donnees_sources/Dimensions/` (UTF-8, virgule/point-virgule documentés — virgule standard CSV UTF-8, point décimal dans CSV pour compatibilité universelle, formatage français dans Power BI/Excel/Rapport).
  * Les 5 tables de faits + `Calendrier_Ouverture_Machines.csv` + `Cibles_KPI.csv` dans `01_Donnees_sources/`.
  * Un récit industriel cohérent et réaliste sur 2025 :
    * **Ligne L2 (Injection/Soufflage) & Machine M04** : dérive estivale (juin–août) avec pannes hydrauliques récurrentes entraînant baisse d’atteinte du plan, hausse des rebuts et arrêts concentrés.
    * **Qualité** : défauts de bavures et épaisseur sur les flacons HDPE et bouchons en T2/T3.
    * **Stocks & Fournisseurs** : 2 fournisseurs (`F04`, `F07`) présentant des retards récurrents et livraisons partielles au T3/T4 provoquant des passages sous seuil et 2 ruptures ponctuelles sur des résines/colorants.
    * **Anomalies de données volontaires (~2–4 % par table)** : doublons exacts, espaces/casses hétérogènes (`kg`/`KG`, `Clôturée`/`cloturee`), valeurs nulles sur causes, 2–3 cas de règles métier violées (`QuantitéRebut > QuantitéFabriquée`, `QuantitéDéfectueuse > QuantitéContrôlée`, `HeuresArrêt < 0`, `DateRéception < DateCommande`, clé étrangère orpheline).
* Produire `LISEZ_MOI_DONNEES.txt`, `Dictionnaire_donnees.xlsx` et `Journal_qualite_donnees.xlsx` (construits proprement en OpenXML Python avec mise en forme, tableaux structurés, feuilles dédiées).

## Phase 3 — Contrôles Qualité, Nettoyage & Réconciliation (`02_Preparation/`)
* Implémenter `verifier_et_reconcilier.py` qui exécute exactement les mêmes règles de nettoyage, quarantaine et déduplication que `Requetes_PowerQuery.m`.
* Exporter les tables propres vers `02_Preparation/Donnees_nettoyees/` et enregistrer tous les KPI exacts (annuels, mensuels, par ligne, par produit, par machine, par fournisseur, avant/après qualité) dans `Resume_metriques_reconciliees.json`.
* Vérifier l’absence de dénominateur nul non géré, l’homogénéité des unités et la concordance des totaux.

## Phase 4 — Couche Power BI & Maquette Interactive (`03_PowerBI/`, `06_Livrables_annexes/`)
* Rédiger `Requetes_PowerQuery.m` (1 requête par table + requête de synthèse qualité + paramètres de dossier).
* Rédiger `Mesures_DAX.dax` avec toutes les mesures de base, les 10 KPI (`DIVIDE` sécurisé, filtres d’échéance/annulation/clôture), et les variations mensuelles.
* Rédiger `Guide_assemblage_PBIX.md` pour générer `TunisPack_Pilotage_Industriel.pbix` en quelques minutes sous Windows Power BI Desktop.
* Générer les diagrammes vectoriels/PNG via Graphviz (`Schema_flux_SI.png`, `Schema_modele_etoile.png`) et des graphiques Matplotlib haute résolution pour le rapport et les diapositives.
* Construire `Maquette_Tableau_de_Bord.html` (5 pages navigables, segments dynamiques, KPI réconciliés issus du JSON, bandeau permanent « Cas fictif — données simulées ») en appliquant le skill `frontend-design` / règles de design (GSAP, typographie soignée, tabular-nums).

## Phase 5 — Rapport Final (15–20 pages) & Présentation (`04_Rapport/`, `05_Presentation/`)
* Consulter les directives de rédaction (`natural-writing`) et de présentation (`slides`).
* Générer `Rapport_TunisPack_BI.docx` (OpenXML complet avec page de garde, sommaire, en-têtes/pieds de page, tableaux stylés, figures intégrées) et convertir/générer `Rapport_TunisPack_BI.pdf` avec vérification stricte : **15 à 20 pages de contenu** (hors page de garde, sommaire et annexes).
* Générer `Soutenance_TunisPack.pptx` (~14–16 diapositives synthétiques, graphiques légendés, découpage minuté 15 min pour 3 orateurs) et convertir en `Soutenance_TunisPack.pdf`.

## Phase 6 — Audit & Vérification Finale
* Vérifier avec `pdftoppm` + `pdfinfo` / `libreoffice` le nombre exact de pages du rapport, la lisibilité visuelle de pages clés du PDF et des diapositives, l’intégrité des XLSX/DOCX/PPTX, et la concordance à 100 % de chaque chiffre cité avec `Resume_metriques_reconciliees.json`.
