# Spécification du Projet Final — BI Industrielle : TunisPack Industries

**Établissement :** ESEN Manouba — Année universitaire 2026–2027  
**Matière :** Information and Digital Systems Management  
**Enseignante :** Ibtihel Jlassi  
**Sujet attribué :** *Système d’information pour le pilotage d’une entreprise industrielle — Auditer les systèmes de production, qualité, maintenance, stocks et fournisseurs. Identifier les dysfonctionnements et proposer une solution de reporting avec des KPI de production, qualité, maintenance et performance.*  
**Groupe :** Groupe TunisPack (3 membres)  
**Membres :** Med Aziz Tabakh, Wissal Jaafer, Ikbel Matmati  
**Date de remise / soutenance :** [À définir selon calendrier communiqué en classe]

---

## 1. Principes et Contraintes Impératives

1. **Langue française intégrale :** Tous les livrables, libellés de colonnes visibles, noms de KPI, visuels, commentaires, rapport, diapositives et documentation technique sont rédigés en français avec accents, dates au format `jj/mm/aaaa` (en restitution), montants en `TND` et séparateur décimal cohérent (virgule `,` en français dans les textes/rapports, point `.` ou format Power BI localisé dans les CSV documentés).
2. **Transparence de simulation :** TunisPack Industries est une entreprise fictive et l’ensemble des données (01/01/2025 – 31/12/2025) est entièrement synthétique et généré par graine fixe (`seed = 20250101`). Chaque fichier, le tableau de bord, le rapport et les diapositives portent explicitement la mention **« Cas fictif — données simulées »** / **« hypothèse pédagogique »**.
3. **Périmètre technique strict :** Fichiers sources Excel/CSV UTF-8 → Préparation Power Query (M) → Modèle en étoile Power BI Desktop → Mesures DAX → Tableau de bord 5 pages. Aucun serveur SQL, Flask, Angular, application Web opérationnelle ni modèle ML prédictif.
4. **Livrable Power BI sous Linux :** Comme Power BI Desktop (`.pbix`) est exclusif à Windows, le dossier `03_PowerBI/` fournit un **kit complet prêt à assembler** : scripts Power Query M complets, fichier de mesures DAX validées, schéma relationnel documenté, guide pas-à-pas d’assemblage `.pbix`, captures/visuels et une maquette HTML interactive fidèle aux 5 pages pour démonstration immédiate.
5. **Exactitude analytique :** Aucun résultat chiffré n’est inventé à l’avance. Tous les KPI, constats et recommandations du rapport et des diapositives sont calculés directement à partir des jeux de données générés et rapprochés entre les sources brutes, le nettoyage reproduisant Power Query et les formules DAX.

---

## 2. Cadre Organisationnel Simulé (TunisPack Industries)

* **Secteur :** Transformation des matières plastiques (emballages agroalimentaires et boissons : bouteilles PET, flacons HDPE, barquettes PP, bouchons, pots yaourt, films rétractables), implantation fictive en Tunisie (zone industrielle Ben Arous).
* **Dimensionnement fictif :** ~80 employés, 3 lignes de production (`L1-EXT` Extrusion/Thermoformage, `L2-INJ` Injection/Soufflage, `L3-IMP` Finition/Conditionnement), 8 machines (`M01` à `M08`), 6 produits finis (tous mesurés en `pièce` pour homogénéité des agrégats de production), 15 articles de matières premières/composants (mesurés en `kg`, `pièce` ou `litre`), 10 fournisseurs fictifs.
* **Services couverts :** Production, Qualité, Maintenance, Stocks, Achats/Fournisseurs.
* **Système d’information simulé (avant BI) :** Fichiers Excel/CSV isolés par service, saisies manuelles sans référentiel maître unique, consolidation hebdomadaire/mensuelle manuelle, shadow IT (fichiers parallèles), absence de contrôle de saisie et définitions de KPI non harmonisées.
* **Cadre théorique mobilisé (Cours ESEN Ch. 1–6) :**
  * 4 composantes du SI (Technologie, Personnes, Processus, Données) et écart prévu/réel.
  * 6 dimensions de la qualité des données (Exactitude, Complétude, Cohérence, Unicité, Actualité, Validité) et règle 1-10-100.
  * 4 familles de dysfonctionnements (SI contournés, Mauvaise intégration, Complexité, Appropriation) et causes (Techniques, Organisationnelles, Humaines).
  * Mesure équilibrée (Usage, Technique, Métier), prévention des pièges (vanity metrics, loi de Goodhart, moyennes trompeuses, données périmées) et loi organique tunisienne n° 2004-63 (INPDP).
  * Démarche d’amélioration (Éliminer-Simplifier-Automatiser-Intégrer, Ishikawa 6M, 5 Pourquoi, Pareto, PDCA, matrice Valeur/Effort, ROI/Délai/VAN sous hypothèses pédagogiques).

---

## 3. Architecture des Données (Modèle en Étoile)

### Dimensions (6 tables + calendrier opérationnel)
1. `DIM_DATE.csv` : `DateID` (clé `YYYY-MM-DD`), `Date`, `Année`, `Trimestre`, `MoisNo`, `Mois`, `AnnéeMois`, `Semaine`, `Jour`. (Marquée comme table de dates, 01/01/2025 – 31/12/2025 + dates commandes 2024 si antérieures).
2. `DIM_PRODUIT.csv` : `ProduitID`, `Référence`, `LibelléProduit`, `Catégorie`, `Unité` (`pièce`), `SeuilQualitéCible`. (6 produits finis).
3. `DIM_LIGNE.csv` : `LigneID`, `LibelléLigne`, `Site`, `CapacitéThéoriqueParHeure`. (3 lignes).
4. `DIM_MACHINE.csv` : `MachineID`, `LibelléMachine`, `LigneID`, `TypeMachine`, `DateMiseEnService`, `HeuresOuvertureJourPlanifiées`. (8 machines).
5. `DIM_ARTICLE.csv` : `ArticleID`, `RéférenceArticle`, `LibelléArticle`, `Famille`, `UnitéStock`, `StockInitial`, `SeuilRéapprovisionnement`, `StockCible`, `CoûtUnitaireMoyenTND`. (15 articles).
6. `DIM_FOURNISSEUR.csv` : `FournisseurID`, `NomFournisseurFictif`, `Région`, `CatégorieAchat`, `DélaiContractuelJours`. (10 fournisseurs).

### Faits (5 tables principales + table de capacité ouverture + cibles)
1. `Production.csv` (`FAIT_PRODUCTION`) — grain : ordre de fabrication × date × poste × ligne (~1 200 lignes + anomalies contrôlées).
2. `Qualite.csv` (`FAIT_QUALITÉ`) — grain : contrôle de lot lié à un `ProductionID` (~650 lignes + anomalies contrôlées).
3. `Maintenance.csv` (`FAIT_MAINTENANCE`) — grain : intervention/incident machine (~240 lignes, incluant interventions clôturées et quelques ouvertes en fin d’année + anomalies).
4. `Calendrier_Ouverture_Machines.csv` (`FAIT_OUVERTURE_MACHINE`) — grain : machine × mois (96 lignes = 8 machines × 12 mois) donnant les `HeuresPlanifiéesOuverture` de référence pour le calcul rigoureux de la disponibilité (KPI 4).
5. `Mouvements_Stock.csv` (`FAIT_STOCK_MOUVEMENT`) — grain : mouvement d’article signé (`Entrée`, `Sortie`, `Ajustement`) sur 2025 (~1 800 lignes + anomalies).
6. `Commandes_Fournisseurs.csv` (`FAIT_COMMANDE`) — grain : ligne de commande fournisseur (~420 lignes, statuts `Reçue`, `Partielle`, `En attente`, `Annulée` + anomalies).
7. `Cibles_KPI.csv` (`TABLE_CIBLES_KPI`) — cibles pédagogiques et seuils d’alerte documentés.

---

## 4. Les 10 KPI Obligatoires (Formules & Règles de Dénominateur)

1. **KPI 1 — Taux d’atteinte du plan de production (%)** : `SUM(QuantitéFabriquée) / SUM(QuantitéPlanifiée) * 100` (dénominateur : plans > 0 ; unité homogène `pièce` ; cible ≥ 95 %).
2. **KPI 2 — Taux de rebut (%)** : `SUM(QuantitéRebut) / SUM(QuantitéFabriquée) * 100` (dénominateur : fabriquée > 0 sinon `BLANK()`/`N.D.` ; cible ≤ 3 %).
3. **KPI 3 — Taux de non-conformité au contrôle (%)** : `SUM(QuantitéDéfectueuse) / SUM(QuantitéContrôlée) * 100` (dénominateur : contrôlée > 0 ; cible ≤ 2,5 %).
4. **KPI 4 — Disponibilité opérationnelle des machines (%)** : `(SUM(HeuresPlanifiéesOuverture) - SUM(HeuresArrêtNonPlanifiées)) / SUM(HeuresPlanifiéesOuverture) * 100` via `FAIT_OUVERTURE_MACHINE` (cible ≥ 90 %).
5. **KPI 5 — Durée moyenne de réparation / MTTR (heures)** : `SUM(HeuresRéparation clôturées) / COUNT(InterventionID clôturées éligibles)` (interventions ouvertes reportées séparément ; cible indicative ≤ 4,0 h).
6. **KPI 6 — Couverture sous seuil de réapprovisionnement (%)** : `Nb articles actifs avec StockFin < SeuilRéapprovisionnement / Nb articles actifs avec seuil > 0 * 100` + suivi des ruptures (`StockFin <= 0`, cible 0 % rupture).
7. **KPI 7 — Rotation du stock (taux annuel)** : calculé par article/famille en quantité homogène (`Consommation annuelle / Stock moyen mensuel`) et en valeur globale TND (`Consommation annuelle TND / Stock moyen mensuel TND`) pour éviter d’additionner `kg`, `pièce` et `litre`.
8. **KPI 8 — Taux de lignes de commande reçues à temps (%)** : `Nb lignes échues entièrement reçues avec DateRéception <= DatePromesse / Nb lignes échues reçues (hors annulées) * 100` (cible ≥ 95 %).
9. **KPI 9 — Taux de service fournisseur complet et à temps / OTIF (%)** : `Nb lignes échues reçues intégralement à temps / Nb lignes échues non annulées * 100` (inclut retards non reçus et partielles au dénominateur ; cible ≥ 90 %).
10. **KPI 10 — Taux d’erreurs de données détectées (%)** : `Nb lignes avec ≥ 1 erreur bloquante / Nb lignes évaluées * 100` par table avant et après nettoyage (cible → 0 %).

---

## 5. Livrables Attendus (`TunisPack_BI/`)

* `00_Cadrage/` : `spec.md`, `plan.md`, `tasks.md`, `Hypotheses_et_perimetre.txt`, copies de référence.
* `01_Donnees_sources/` : `LISEZ_MOI_DONNEES.txt`, 5 CSV de faits + `Calendrier_Ouverture_Machines.csv` + `Cibles_KPI.csv` + `Dimensions/` (6 CSV).
* `02_Preparation/` : `generer_donnees.py`, `verifier_et_reconcilier.py`, `Journal_qualite_donnees.xlsx`, `Dictionnaire_donnees.xlsx`, `Donnees_nettoyees/` (CSV propres), `Resume_metriques_reconciliees.json`.
* `03_PowerBI/` : `Requetes_PowerQuery.m`, `Mesures_DAX.dax`, `Guide_assemblage_PBIX.md`, `Maquette_Tableau_de_Bord.html` (5 pages interactives avec graphiques & segments), captures PNG des 5 pages.
* `04_Rapport/` : `Rapport_TunisPack_BI.docx` et `Rapport_TunisPack_BI.pdf` (strictement **15 à 20 pages de contenu** hors page de garde, sommaire et annexes).
* `05_Presentation/` : `Soutenance_TunisPack.pptx` et `Soutenance_TunisPack.pdf` (oral 15 min, 3 membres × 4m30 + 1m30 démo/transitions).
* `06_Livrables_annexes/` : `Liste_KPI_et_formules.xlsx`, `Schema_flux_SI.png`, `Schema_modele_etoile.png`, `Contributions_membres.txt`.
