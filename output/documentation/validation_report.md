# Rapport de validation et d'assurance qualité

## 1. Inventaire des livrables générés (`output/`)
- **Rapport LaTeX (`output/report/`) :**
  - `main.tex` (adapté de `/home/tbk/Downloads/Main.tex`, classe `book` `12pt oneside a4paper`, `spacing{1.5}`, `biblatex` style IEEE, `glossaries` Abréviations + Liste des Symboles, filigrane subtil `ESEN_Watermark.png`).
  - `AuxFiles/` (`Packages.tex`, `Glossaries.tex`, `ProjectBib.bib`) et `references.bib`.
  - `CoverPages/` (`Certificate.tex`, `Declaration.tex`, `Ack.tex`, `Abstract.tex`).
  - `chapters/` (`chapter1_introduction.tex` à `chapter6_conclusion_future.tex`, `appendix.tex`).
  - `figures/` (`fig01` à `fig15`, `Dashboard_Page1` à `Dashboard_Page5`, `ESEN_Emblem.png`, `ESEN_Watermark.png`).
  - `report.pdf` (28 pages compilées en deux passes via `build_report_pdf.py` avec Table des matières, Liste des figures, Liste des tableaux, numérotation romaine préliminaire et arabe principale).
- **Présentation (`output/presentation/`) :**
  - `presentation.pptx` (16 diapositives 16:9, thème clair blanc/bleu clair/navy, notes orateur pour soutenance 15 min).
  - `presentation.pdf` (16 pages exportées via LibreOffice headless).
  - `assets/` (22 PNG haute résolution synchronisés avec `output/report/figures/`).
- **Documentation (`output/documentation/`) :**
  - `project_summary.md` et `validation_report.md`.

## 2. Vérifications exécutées et défauts corrigés
1. **Exactitude des modèles et schémas :**
   - Correction de l'ancien schéma en étoile (`06_Modele_Donnees.png`) qui reliait à tort `DIM_MACHINE` à `FAIT_PRODUCTION` et chevauchait le titre du conteneur bas. Dans `fig06_modele_etoile.png`, `DIM_MACHINE` relie uniquement `FAIT_OUVERTURE_MACHINE` et `FAIT_MAINTENANCE`, conformément aux en-têtes CSV vérifiés (`Production.csv`, `Maintenance.csv`, `Calendrier_Ouverture_Machines.csv`).
   - Suppression du chevauchement de la boucle de retour dans `fig04_flux_information.png` et séparation des étiquettes dans `fig15_matrice_priorisation.png`.
   - Ajout du diagramme de cas d'utilisation UML (`fig03_use_cases.png`) et du pipeline ETL Power Query (`fig08_etl_pipeline.png`).
2. **Contrôle statique LaTeX :**
   - Vérification automatisée de tous les fichiers `.tex` : `0` erreur de référence (`\ref` vs `\label`), `0` clé bibliographique manquante (`\cite` vs `ProjectBib.bib`), `0` acronyme manquant (`\acrshort` vs `Glossaries.tex`), `0` image manquante (`23` occurrences vérifiées), et correction de 3 tableaux `tabularx` dont la signature de colonnes contenait une colonne excédentaire (`0` discordance après correction) ainsi que des `&` non échappés dans `chapter6_conclusion_future.tex`.
3. **Inspection visuelle des PDF (`pdftoppm` + inspection directe des PNG) :**
   - Correction du décalage d'en-tête de chapitre dans `report.pdf` (passage à `onPageEnd` dans `build_report_pdf.py`) et raccourcissement de l'en-tête gauche pour éviter toute collision avec `Annexe A` et `Bibliographie`.
   - Réorganisation de la diapositive 10 (`slide-10.png`) en disposition haut/bas afin d'afficher le graphique `fig10_catalogue_kpi.png` sur toute la largeur (`12,43"`).
   - Confirmation de la pagination (`28` pages pour `report.pdf`, `16` pages pour `presentation.pdf`), de la lisibilité et de l'absence de thème sombre.
4. **Cohérence inter-documents :**
   - Tous les chiffres de `main.tex`, `report.pdf`, `presentation.pptx` et `presentation.pdf` correspondent exactement à `04_Donnees/Resume_metriques_reconciliees.json` (`27 700 444` pièces, `95,98 %`, `2,06 %` défauts, `96,71 %` disponibilité, `M04 = 523,38 h`, `MTTR = 3,96 h`, `984 281,85 TND`, `2,56` tours/an, `OTIF = 79,71 %`, `4 195 -> 4 167` lignes).
   - Aucun fichier original dans `01_Rapport/`, `02_Presentation/`, `03_Dashboard/`, `04_Donnees/` ou `05_Documentation/` n'a été écrasé.

## 3. Limitations documentées
1. **Absence de compilateur LaTeX local :** aucun moteur `pdflatex`, `xelatex`, `lualatex`, `biber` ou `tectonic` n'est installé sur cette machine Linux, et `/home/tbk/Downloads/Main.tex` ne contenait pas les sous-dossiers `AuxFiles/`, `CoverPages/` et `Figures/`. Les fichiers manquants ont été reconstruits de manière autonome dans `output/report/`, prêts à compiler sous Overleaf ou TeX Live (`pdflatex` + `bibtex` + `makeglossaries`), et un PDF de repli (`output/report/report.pdf`) fidèle à la structure 6 chapitres a été généré via ReportLab.
2. **Assemblage binaire `.pbix` :** Power BI Desktop n'étant pas disponible sous Linux, les scripts Power Query M (`03_Dashboard/Power_Query_Scripts.txt`) et DAX (`03_Dashboard/DAX_Measures.txt`) s'assemblent sous Windows via `05_Documentation/Guide_Installation.pdf`.
3. **Données et ROI synthétiques :** l'entreprise TunisPack Industries, les données 2025 (graine `20250101`), les cibles pédagogiques et l'estimation financière indicative (`38 500 TND` CAPEX, payback `0,65 an`) sont synthétiques et nécessitent une validation terrain en conditions réelles.
