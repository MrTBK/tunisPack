// ============================================================================
// REQUÊTES POWER QUERY (M) — TUNISPACK INDUSTRIES (CAS FICTIF — DONNÉES SIMULÉES)
// Période : 01/01/2025 au 31/12/2025 | Devise : TND
// Paramètre requis dans Power BI Desktop : pDossierSources (texte)
// Exemple : "C:\TunisPack_BI\01_Donnees_sources"
// ============================================================================

// ----------------------------------------------------------------------------
// 0. PARAMÈTRE : pDossierSources
// ----------------------------------------------------------------------------
// "C:\TunisPack_BI\01_Donnees_sources" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// ----------------------------------------------------------------------------
// 1. DIMENSIONS (chargement activé)
// ----------------------------------------------------------------------------

// Requête : DIM_DATE
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Dimensions\DIM_DATE.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"DateID", type text}, {"Date", type date}, {"Année", Int64.Type}, {"Trimestre", type text},
        {"MoisNo", Int64.Type}, {"Mois", type text}, {"AnnéeMois", type text}, {"Semaine", Int64.Type},
        {"Jour", Int64.Type}, {"EstOuvré", type text}
    }, "fr-TN")
in
    Types

// Requête : DIM_PRODUIT
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Dimensions\DIM_PRODUIT.csv"), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"ProduitID", type text}, {"Référence", type text}, {"LibelléProduit", type text},
        {"Catégorie", type text}, {"Unité", type text}, {"LignePrincipale", type text}, {"SeuilQualitéCible", type number}
    }, "en-US"),
    NettoyageCles = Table.TransformColumns(Types, {{"ProduitID", each Text.Upper(Text.Trim(_)), type text}}),
    SansDoublons = Table.Distinct(NettoyageCles, {"ProduitID"})
in
    SansDoublons

// Requête : DIM_LIGNE
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Dimensions\DIM_LIGNE.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"LigneID", type text}, {"LibelléLigne", type text}, {"Site", type text}, {"CapacitéThéoriqueParHeure", Int64.Type}
    }, "en-US"),
    SansDoublons = Table.Distinct(Table.TransformColumns(Types, {{"LigneID", each Text.Upper(Text.Trim(_)), type text}}), {"LigneID"})
in
    SansDoublons

// Requête : DIM_MACHINE
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Dimensions\DIM_MACHINE.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"MachineID", type text}, {"LibelléMachine", type text}, {"LigneID", type text},
        {"TypeMachine", type text}, {"DateMiseEnService", type date}
    }, "en-US"),
    SansDoublons = Table.Distinct(Table.TransformColumns(Types, {{"MachineID", each Text.Upper(Text.Trim(_)), type text}, {"LigneID", each Text.Upper(Text.Trim(_)), type text}}), {"MachineID"})
in
    SansDoublons

// Requête : DIM_ARTICLE
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Dimensions\DIM_ARTICLE.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"ArticleID", type text}, {"RéférenceArticle", type text}, {"LibelléArticle", type text},
        {"Famille", type text}, {"UnitéStock", type text}, {"StockInitial", type number},
        {"SeuilRéapprovisionnement", type number}, {"StockCible", type number},
        {"CoûtUnitaireMoyenTND", Currency.Type}, {"StatutArticle", type text}
    }, "en-US"),
    SansDoublons = Table.Distinct(Table.TransformColumns(Types, {{"ArticleID", each Text.Upper(Text.Trim(_)), type text}}), {"ArticleID"})
in
    SansDoublons

// Requête : DIM_FOURNISSEUR
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Dimensions\DIM_FOURNISSEUR.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"FournisseurID", type text}, {"NomFournisseurFictif", type text}, {"Région", type text},
        {"CatégorieAchat", type text}, {"DélaiContractuelJours", Int64.Type}
    }, "en-US"),
    SansDoublons = Table.Distinct(Table.TransformColumns(Types, {{"FournisseurID", each Text.Upper(Text.Trim(_)), type text}}), {"FournisseurID"})
in
    SansDoublons

// ----------------------------------------------------------------------------
// 2. FAITS BRUTS INTERMÉDIAIRES (désactiver le chargement vers le modèle)
//    + FAITS NETTOYÉS (chargement activé)
// ----------------------------------------------------------------------------

// Requête intermédiaire : stg_Production_Brute (Load disabled)
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Production.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    NormaliserTexte = Table.TransformColumns(EnTetes, {
        {"ProductionID", each Text.Trim(_), type text},
        {"ProduitID", each Text.Upper(Text.Trim(_)), type text},
        {"LigneID", each Text.Upper(Text.Trim(_)), type text},
        {"Poste", each let t = Text.Lower(Text.Trim(_)) in if t = "" then "Non renseigné" else if t = "matin" then "Matin" else if Text.Contains(t, "apres") or Text.Contains(t, "après") then "Après-midi" else Text.Trim(_), type text},
        {"DateID", each let d = Text.Trim(_) in if Text.Length(d) = 10 and Text.Middle(d, 2, 1) = "/" then Text.End(d, 4) & "-" & Text.Middle(d, 3, 2) & "-" & Text.Start(d, 2) else d, type text}
    }),
    Types = Table.TransformColumnTypes(NormaliserTexte, {
        {"QuantitéPlanifiée", Int64.Type}, {"QuantitéFabriquée", Int64.Type}, {"QuantitéRebut", Int64.Type},
        {"HeuresPlanifiées", type number}, {"HeuresFonctionnement", type number}
    }, "en-US")
in
    Types

// Requête chargée : FAIT_PRODUCTION
let
    Source = stg_Production_Brute,
    SansDoublons = Table.Distinct(Source, {"ProductionID"}),
    JointProduit = Table.NestedJoin(SansDoublons, {"ProduitID"}, DIM_PRODUIT, {"ProduitID"}, "P", JoinKind.Inner),
    JointLigne = Table.NestedJoin(Table.RemoveColumns(JointProduit, {"P"}), {"LigneID"}, DIM_LIGNE, {"LigneID"}, "L", JoinKind.Inner),
    SansOrphelins = Table.RemoveColumns(JointLigne, {"L"}),
    ReglesMetier = Table.SelectRows(SansOrphelins, each
        [DateID] >= "2025-01-01" and [DateID] <= "2025-12-31" and
        [QuantitéPlanifiée] > 0 and [QuantitéFabriquée] >= 0 and
        [QuantitéRebut] >= 0 and [QuantitéRebut] <= [QuantitéFabriquée]
    )
in
    ReglesMetier

// Requête intermédiaire : stg_Qualite_Brute (Load disabled)
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Qualite.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    NormaliserTexte = Table.TransformColumns(EnTetes, {
        {"ControleID", each Text.Trim(_), type text},
        {"ProductionID", each Text.Trim(_), type text},
        {"ProduitID", each Text.Upper(Text.Trim(_)), type text},
        {"DateID", each Text.Trim(_), type text},
        {"RésultatContrôle", each let r = Text.Lower(Text.Trim(_)) in if r = "conforme" then "Conforme" else if r = "non conforme" then "Non conforme" else "Sous réserve", type text}
    }),
    Types = Table.TransformColumnTypes(NormaliserTexte, {{"QuantitéContrôlée", Int64.Type}, {"QuantitéDéfectueuse", Int64.Type}}, "en-US"),
    RemplirCause = Table.ReplaceValue(Types, "", each if [QuantitéDéfectueuse] > 0 then "Non renseigné" else "Aucune", Replacer.ReplaceValue, {"CauseDéfaut"})
in
    RemplirCause

// Requête chargée : FAIT_QUALITÉ
let
    Source = stg_Qualite_Brute,
    SansDoublons = Table.Distinct(Source, {"ControleID"}),
    JointOF = Table.NestedJoin(SansDoublons, {"ProductionID"}, FAIT_PRODUCTION, {"ProductionID"}, "OF", JoinKind.Inner),
    JointProd = Table.NestedJoin(Table.RemoveColumns(JointOF, {"OF"}), {"ProduitID"}, DIM_PRODUIT, {"ProduitID"}, "P", JoinKind.Inner),
    SansOrphelins = Table.RemoveColumns(JointProd, {"P"}),
    ReglesMetier = Table.SelectRows(SansOrphelins, each
        [DateID] >= "2025-01-01" and [DateID] <= "2025-12-31" and
        [QuantitéContrôlée] > 0 and [QuantitéDéfectueuse] >= 0 and [QuantitéDéfectueuse] <= [QuantitéContrôlée]
    )
in
    ReglesMetier

// Requête intermédiaire : stg_Maintenance_Brute (Load disabled)
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Maintenance.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Normaliser = Table.TransformColumns(EnTetes, {
        {"InterventionID", each Text.Trim(_), type text},
        {"MachineID", each Text.Upper(Text.Trim(_)), type text},
        {"TypeIntervention", each let t = Text.Lower(Text.Trim(_)) in if Text.StartsWith(t, "corr") then "Corrective" else "Préventive", type text},
        {"Statut", each let s = Text.Lower(Text.Trim(_)) in if Text.StartsWith(s, "cl") then "Clôturée" else "En cours", type text},
        {"CausePanne", each let c = Text.Trim(_) in if c = "" then "Non renseigné" else c, type text}
    }),
    Types = Table.TransformColumnTypes(Normaliser, {
        {"DateOuvertureID", type text}, {"DateClotureID", type text},
        {"HeuresArrêt", type number}, {"HeuresRéparation", type number}, {"CoûtTND", Currency.Type}
    }, "en-US")
in
    Types

// Requête chargée : FAIT_MAINTENANCE
let
    Source = stg_Maintenance_Brute,
    SansDoublons = Table.Distinct(Source, {"InterventionID"}),
    JointMachine = Table.NestedJoin(SansDoublons, {"MachineID"}, DIM_MACHINE, {"MachineID"}, "M", JoinKind.Inner),
    SansOrphelins = Table.RemoveColumns(JointMachine, {"M"}),
    ReglesMetier = Table.SelectRows(SansOrphelins, each
        [DateOuvertureID] >= "2025-01-01" and [DateOuvertureID] <= "2025-12-31" and
        [HeuresArrêt] >= 0 and [HeuresRéparation] >= 0 and [CoûtTND] >= 0 and
        ([Statut] <> "Clôturée" or [DateClotureID] = "" or [DateClotureID] >= [DateOuvertureID])
    )
in
    ReglesMetier

// Requête chargée : FAIT_OUVERTURE_MACHINE
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Calendrier_Ouverture_Machines.csv"), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(EnTetes, {
        {"CalendrierID", type text}, {"DateRéférenceID", type text}, {"AnnéeMois", type text},
        {"MachineID", type text}, {"LigneID", type text}, {"JoursOuvrés", Int64.Type}, {"HeuresPlanifiéesOuverture", type number}
    }, "en-US")
in
    Types

// Requête intermédiaire : stg_Mouvements_Bruts (Load disabled)
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Mouvements_Stock.csv"), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Normaliser = Table.TransformColumns(EnTetes, {
        {"MouvementID", each Text.Trim(_), type text},
        {"ArticleID", each Text.Upper(Text.Trim(_)), type text},
        {"TypeMouvement", each let t = Text.Lower(Text.Trim(_)) in if Text.StartsWith(t, "entr") then "Entrée" else if t = "sortie" then "Sortie" else "Ajustement", type text}
    }),
    Types = Table.TransformColumnTypes(Normaliser, {{"Quantité", type number}, {"Sens", Int64.Type}}, "en-US")
in
    Types

// Requête chargée : FAIT_STOCK_MOUVEMENT
let
    Source = stg_Mouvements_Bruts,
    SansDoublons = Table.Distinct(Source, {"MouvementID"}),
    JointArticle = Table.NestedJoin(SansDoublons, {"ArticleID"}, DIM_ARTICLE, {"ArticleID"}, "A", JoinKind.Inner),
    SansOrphelins = Table.RemoveColumns(JointArticle, {"A"}),
    ReglesMetier = Table.SelectRows(SansOrphelins, each
        [DateID] >= "2025-01-01" and [DateID] <= "2025-12-31" and
        [Quantité] > 0 and ([Sens] = 1 or [Sens] = -1)
    ),
    AjoutSigne = Table.AddColumn(ReglesMetier, "QuantitéSignée", each [Quantité] * [Sens], type number)
in
    AjoutSigne

// Requête intermédiaire : stg_Commandes_Brutes (Load disabled)
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Commandes_Fournisseurs.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Normaliser = Table.TransformColumns(EnTetes, {
        {"LigneCommandeID", each Text.Trim(_), type text},
        {"FournisseurID", each Text.Upper(Text.Trim(_)), type text},
        {"ArticleID", each Text.Upper(Text.Trim(_)), type text},
        {"Statut", each let s = Text.Lower(Text.Trim(_)) in if Text.StartsWith(s, "re") then "Reçue" else if Text.StartsWith(s, "part") then "Partielle" else if Text.StartsWith(s, "ann") then "Annulée" else "En attente", type text}
    }),
    Types = Table.TransformColumnTypes(Normaliser, {
        {"QuantitéCommandée", Int64.Type}, {"QuantitéReçue", Int64.Type}, {"PrixUnitaireTND", Currency.Type}
    }, "en-US")
in
    Types

// Requête chargée : FAIT_COMMANDE
let
    Source = stg_Commandes_Brutes,
    SansDoublons = Table.Distinct(Source, {"LigneCommandeID"}),
    JointFourn = Table.NestedJoin(SansDoublons, {"FournisseurID"}, DIM_FOURNISSEUR, {"FournisseurID"}, "F", JoinKind.Inner),
    JointArt = Table.NestedJoin(Table.RemoveColumns(JointFourn, {"F"}), {"ArticleID"}, DIM_ARTICLE, {"ArticleID"}, "A", JoinKind.Inner),
    SansOrphelins = Table.RemoveColumns(JointArt, {"A"}),
    ReglesMetier = Table.SelectRows(SansOrphelins, each
        [QuantitéCommandée] > 0 and [QuantitéReçue] >= 0 and [PrixUnitaireTND] >= 0 and
        ([DateRéceptionID] = "" or [DateRéceptionID] >= [DateCommandeID])
    )
in
    ReglesMetier

// Requête chargée : TABLE_CIBLES_KPI
let
    Source = Csv.Document(File.Contents(pDossierSources & "\Cibles_KPI.csv"), [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    EnTetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(EnTetes, {{"ValeurCible", type number}, {"SeuilAlerte", type number}}, "en-US")
in
    Types

// Requête chargée : SYNTHÈSE_QUALITÉ_DONNÉES (KPI 10 dynamique à l'actualisation)
let
    Tableau = #table(
        {"TableSource", "LignesBrutes", "LignesNettoyees"},
        {
            {"Production.csv", Table.RowCount(stg_Production_Brute), Table.RowCount(FAIT_PRODUCTION)},
            {"Qualite.csv", Table.RowCount(stg_Qualite_Brute), Table.RowCount(FAIT_QUALITÉ)},
            {"Maintenance.csv", Table.RowCount(stg_Maintenance_Brute), Table.RowCount(FAIT_MAINTENANCE)},
            {"Commandes_Fournisseurs.csv", Table.RowCount(stg_Commandes_Brutes), Table.RowCount(FAIT_COMMANDE)},
            {"Mouvements_Stock.csv", Table.RowCount(stg_Mouvements_Bruts), Table.RowCount(FAIT_STOCK_MOUVEMENT)}
        }
    ),
    AjoutExclues = Table.AddColumn(Tableau, "LignesBloquantesExclues", each [LignesBrutes] - [LignesNettoyees], Int64.Type),
    AjoutTaux = Table.AddColumn(AjoutExclues, "TauxErreurBloquanteAvant", each [LignesBloquantesExclues] / [LignesBrutes], Percentage.Type)
in
    AjoutTaux
