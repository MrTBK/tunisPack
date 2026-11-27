# Guide d'Assemblage Power BI Desktop — `TunisPack_Pilotage_Industriel.pbix`

**Statut :** Cas fictif — données simulées (2025) | **Langue :** Français intégral  
Ce guide permet de reconstruire le fichier binaire `.pbix` sous Windows Power BI Desktop à partir des sources UTF-8 (`01_Donnees_sources/`), des requêtes Power Query (`Requetes_PowerQuery.m`) et des mesures DAX (`Mesures_DAX.dax`).

---

## 1. Paramétrage & Import Power Query
1. Ouvrir **Power BI Desktop** → *Transformer les données* (Éditeur Power Query).
2. Créer un paramètre texte nommé `pDossierSources` pointant vers le chemin absolu du dossier `01_Donnees_sources` (ex. `C:\TunisPack_BI\01_Donnees_sources`).
3. Coller chaque requête de `Requetes_PowerQuery.m` via *Nouvelle source → Requête vide → Éditeur avancé* :
   - **Dimensions (chargement activé)** : `DIM_DATE`, `DIM_PRODUIT`, `DIM_LIGNE`, `DIM_MACHINE`, `DIM_ARTICLE`, `DIM_FOURNISSEUR`.
   - **Requêtes intermédiaires (décocher *Activer le chargement*)** : `stg_Production_Brute`, `stg_Qualite_Brute`, `stg_Maintenance_Brute`, `stg_Mouvements_Bruts`, `stg_Commandes_Brutes`.
   - **Faits et contrôles (chargement activé)** : `FAIT_PRODUCTION`, `FAIT_QUALITÉ`, `FAIT_MAINTENANCE`, `FAIT_OUVERTURE_MACHINE`, `FAIT_STOCK_MOUVEMENT`, `FAIT_COMMANDE`, `TABLE_CIBLES_KPI`, `SYNTHÈSE_QUALITÉ_DONNÉES`.
4. Cliquer sur *Fermer et appliquer*. Vérifier les effectifs chargés : `4 167` lignes de faits nettoyées sur `4 195` brutes (`28` erreurs bloquantes écartées, `0` erreur résiduelle).

---

## 2. Schéma en Étoile & Relations
1. Marquer `DIM_DATE` comme **Table de dates** sur la colonne `Date` (menu *Outils de table → Marquer comme table de dates*).
2. Créer exclusivement des relations **Plusieurs-à-un (`* : 1`)**, **filtre à sens unique** (Dimension → Fait) :
   - `DIM_DATE[DateID]` → `FAIT_PRODUCTION[DateID]` (active)
   - `DIM_DATE[DateID]` → `FAIT_QUALITÉ[DateID]` (active)
   - `DIM_DATE[DateID]` → `FAIT_MAINTENANCE[DateOuvertureID]` (active)
   - `DIM_DATE[DateID]` → `FAIT_OUVERTURE_MACHINE[DateRéférenceID]` (active)
   - `DIM_DATE[DateID]` → `FAIT_STOCK_MOUVEMENT[DateID]` (active)
   - `DIM_DATE[DateID]` → `FAIT_COMMANDE[DatePromesseID]` (active — axe d'échéance pour KPI 8/9)
   - `DIM_PRODUIT[ProduitID]` → `FAIT_PRODUCTION[ProduitID]` et `FAIT_QUALITÉ[ProduitID]`
   - `DIM_LIGNE[LigneID]` → `FAIT_PRODUCTION[LigneID]`, `DIM_MACHINE[LigneID]` et `FAIT_OUVERTURE_MACHINE[LigneID]` *(ou relier via `DIM_MACHINE` uniquement pour éviter tout chemin ambigu ; privilégier `DIM_LIGNE` → `FAIT_PRODUCTION` et `DIM_LIGNE` → `DIM_MACHINE` → `FAIT_MAINTENANCE` / `FAIT_OUVERTURE_MACHINE`)*
   - `DIM_MACHINE[MachineID]` → `FAIT_MAINTENANCE[MachineID]` et `FAIT_OUVERTURE_MACHINE[MachineID]`
   - `DIM_ARTICLE[ArticleID]` → `FAIT_STOCK_MOUVEMENT[ArticleID]` et `FAIT_COMMANDE[ArticleID]`
   - `DIM_FOURNISSEUR[FournisseurID]` → `FAIT_COMMANDE[FournisseurID]`
3. **Important :** ne pas relier directement `FAIT_PRODUCTION` à `FAIT_QUALITÉ` en relation active pour éviter tout chemin filtrant ambigu ; analyser les deux faits via `DIM_DATE` et `DIM_PRODUIT`. Masquer les clés techniques (`*ID`) dans la vue Rapport.

---

## 3. Création des Mesures DAX & Vérification
1. Créer une table dédiée `_Mesures` (*Entrer des données*) et y copier toutes les mesures de `Mesures_DAX.dax`.
2. Formater les taux en `0,00 %`, les quantités en `#,##0`, le MTTR en `0,00 "h"` et les montants en `#,##0.00 "TND"`.
3. **Contrôle de réconciliation attendu (valeurs 2025 réconciliées)** :
   - Atteinte du plan : **95,98 %** (`27 700 444 / 28 859 400` pièces)
   - Taux de rebut : **2,62 %** (`726 040` pièces)
   - Non-conformité contrôle : **2,06 %** (`39 249 / 1 908 238` pièces)
   - Disponibilité machines : **96,71 %** (`1 042,89 h` d'arrêt non planifié sur `31 744 h`)
   - MTTR correctif : **3,96 h** (`194` clôturées, `2` en cours exclues)
   - Articles sous seuil : **13,33 %** (`2 / 15` dont `2` en rupture : `A02`, `A15`)
   - Rotation stock (valeur TND) : **2,56 tours/an**
   - Ponctualité / OTIF : **79,90 %** / **79,71 %** (`330` lignes conformes à temps)
   - Erreurs données avant PQ : **0,67 %** (`28 / 4 195` lignes bloquantes) → **0,00 %** après PQ.

---

## 4. Construction des 5 Pages du Rapport
Reproduire fidèlement la disposition présentée dans `Maquette_Tableau_de_Bord.html` :
1. **Page 1 — Synthèse Direction** : 5 cartes KPI + évolution mensuelle Planifié vs Fabriqué + évolution Taux de rebut + tableau alertes prioritaires + encadré constats.
2. **Page 2 — Production & Qualité** : Planifié vs Fabriqué par ligne/produit + Taux de rebut vs Non-conformité + Pareto des causes de défauts + tableau détaillé.
3. **Page 3 — Maintenance & Machines** : Incidents, arrêts, coût simulé, MTTR + classement machines (focus `M04`) + tendance mensuelle des arrêts.
4. **Page 4 — Stocks & Approvisionnement** : Articles sous seuil / en rupture + stock clôture vs seuil/cible + performance OTIF par fournisseur (`F04`, `F07`) + info-bulle dénominateur.
5. **Page 5 — Qualité des Données & Décisions** : Tableau avant/après Power Query (KPI 10) + matrice de recommandations priorisées + zone Limites & Hypothèses + date d'actualisation.
6. Sur toutes les pages : bandeau permanent **« Cas fictif — Données simulées 2025 »**, segments (Mois, Ligne, Produit, Machine, Fournisseur) et bouton **Effacer les filtres**.
