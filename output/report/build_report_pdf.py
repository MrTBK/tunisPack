#!/usr/bin/env python3
"""
Génère le PDF compilé de repli (output/report/report.pdf) fidèle au projet LaTeX
output/report/main.tex (structure 6 chapitres, pages préliminaires, table des matières,
liste des figures/tableaux, abréviations, symboles, annexes et bibliographie IEEE),
en utilisant ReportLab et les polices TrueType DejaVu.
"""

import json
import os
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPORT_DIR = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(REPORT_DIR, "figures")
JSON_PATH = os.path.join(BASE, "04_Donnees", "Resume_metriques_reconciliees.json")
OUT_PDF = os.path.join(REPORT_DIR, "report.pdf")

with open(JSON_PATH, "r", encoding="utf-8") as f:
    D = json.load(f)

# Enregistrement polices DejaVu (support complet français)
FONT_DIR = "/usr/share/fonts/TTF"
pdfmetrics.registerFont(TTFont("DVSerif", os.path.join(FONT_DIR, "DejaVuSerif.ttf")))
pdfmetrics.registerFont(TTFont("DVSerif-B", os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DVSerif-I", os.path.join(FONT_DIR, "DejaVuSerif-Italic.ttf")))
pdfmetrics.registerFont(TTFont("DVSerif-BI", os.path.join(FONT_DIR, "DejaVuSerif-BoldItalic.ttf")))
pdfmetrics.registerFontFamily("DVSerif", normal="DVSerif", bold="DVSerif-B", italic="DVSerif-I", boldItalic="DVSerif-BI")

pdfmetrics.registerFont(TTFont("DVSans", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVSans-B", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DVSans-I", os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFontFamily("DVSans", normal="DVSans", bold="DVSans-B", italic="DVSans-I")

pdfmetrics.registerFont(TTFont("DVMono", os.path.join(FONT_DIR, "DejaVuSansMono.ttf")))
pdfmetrics.registerFont(TTFont("DVMono-B", os.path.join(FONT_DIR, "DejaVuSansMono-Bold.ttf")))

NAVY = colors.HexColor("#0F294A")
BLUE = colors.HexColor("#2563EB")
LIGHT_BLUE = colors.HexColor("#EFF6FF")
PILL_BLUE = colors.HexColor("#DBEAFE")
SLATE = colors.HexColor("#475569")
BORDER = colors.HexColor("#CBD5E1")
AMBER = colors.HexColor("#D97706")
LIGHT_AMBER = colors.HexColor("#FEF3C7")
TEAL = colors.HexColor("#0D9488")
RED = colors.HexColor("#DC2626")
WHITE = colors.white

W, H = A4
CONTENT_W = W - 4.7 * cm


def fmt_int(v):
    return f"{int(round(v)):,}".replace(",", "\u00a0")


def fmt_dec(v, d=2):
    return f"{v:,.{d}f}".replace(",", "\u00a0").replace(".", ",")


def roman(num):
    vals = [(1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"),
            (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]
    res = ""
    for v, s in vals:
        while num >= v:
            res += s
            num -= v
    return res


class TrackedDoc(BaseDocTemplate):
    def __init__(self, filename, pass_state, **kwargs):
        super().__init__(filename, **kwargs)
        self.pass_state = pass_state
        self.current_chapter = ""
        self.front_start_page = None
        self.main_start_page = None

    def handle_flowable(self, flowables):
        super().handle_flowable(flowables)

    def afterFlowable(self, flowable):
        tag = getattr(flowable, "_meta_tag", None)
        if not tag:
            return
        kind, label, text = tag
        if self.pageTemplate.id == "front" and self.front_start_page is None:
            self.front_start_page = self.page
        if self.pageTemplate.id == "main" and self.main_start_page is None:
            self.main_start_page = self.page

        if self.pageTemplate.id == "main":
            pstr = str(self.page - (self.main_start_page or self.page) + 1)
        elif self.pageTemplate.id == "front":
            pstr = roman(self.page - (self.front_start_page or self.page) + 1)
        else:
            pstr = str(self.page)

        if kind == "chap":
            self.current_chapter = text
            self.pass_state["toc"].append((0, label, text, pstr))
        elif kind == "sec":
            self.pass_state["toc"].append((1, label, text, pstr))
        elif kind == "subsec":
            self.pass_state["toc"].append((2, label, text, pstr))
        elif kind == "fig":
            self.pass_state["lof"].append((label, text, pstr))
        elif kind == "tab":
            self.pass_state["lot"].append((label, text, pstr))


def make_styles():
    s = {}
    s["body"] = ParagraphStyle("body", fontName="DVSerif", fontSize=10.2, leading=15.3, textColor=NAVY, alignment=TA_JUSTIFY, spaceAfter=6)
    s["bullet"] = ParagraphStyle("bullet", parent=s["body"], leftIndent=16, firstLineIndent=-10, spaceAfter=4)
    s["chap_kicker"] = ParagraphStyle("chap_kicker", fontName="DVSans-B", fontSize=10, leading=13, textColor=BLUE, alignment=TA_RIGHT, spaceAfter=2)
    s["chap_title"] = ParagraphStyle("chap_title", fontName="DVSans-B", fontSize=20, leading=25, textColor=NAVY, alignment=TA_LEFT, spaceBefore=2, spaceAfter=10)
    s["sec"] = ParagraphStyle("sec", fontName="DVSans-B", fontSize=13, leading=17, textColor=NAVY, spaceBefore=12, spaceAfter=5, keepWithNext=True)
    s["subsec"] = ParagraphStyle("subsec", fontName="DVSans-B", fontSize=11, leading=15, textColor=BLUE, spaceBefore=9, spaceAfter=4, keepWithNext=True)
    s["cap"] = ParagraphStyle("cap", fontName="DVSans", fontSize=8.7, leading=12, textColor=SLATE, alignment=TA_CENTER, spaceBefore=3, spaceAfter=9)
    s["tab_cap"] = ParagraphStyle("tab_cap", fontName="DVSans-B", fontSize=9.0, leading=12, textColor=NAVY, alignment=TA_CENTER, spaceBefore=6, spaceAfter=4, keepWithNext=True)
    s["th"] = ParagraphStyle("th", fontName="DVSans-B", fontSize=8.0, leading=10.5, textColor=NAVY)
    s["td"] = ParagraphStyle("td", fontName="DVSans", fontSize=7.8, leading=10.5, textColor=NAVY)
    s["td_r"] = ParagraphStyle("td_r", parent=s["td"], alignment=TA_RIGHT)
    s["code"] = ParagraphStyle("code", fontName="DVMono", fontSize=7.4, leading=10.2, textColor=NAVY)
    s["box_title"] = ParagraphStyle("box_title", fontName="DVSans-B", fontSize=9.4, leading=12.5, textColor=WHITE)
    s["box_body"] = ParagraphStyle("box_body", fontName="DVSerif", fontSize=9.6, leading=14.0, textColor=NAVY, alignment=TA_JUSTIFY)
    s["toc0"] = ParagraphStyle("toc0", fontName="DVSans-B", fontSize=9.6, leading=13.5, textColor=NAVY, spaceBefore=4, spaceAfter=2)
    s["toc1"] = ParagraphStyle("toc1", fontName="DVSans", fontSize=9.0, leading=12.5, textColor=SLATE, leftIndent=14, spaceAfter=1)
    s["toc2"] = ParagraphStyle("toc2", fontName="DVSans", fontSize=8.5, leading=11.5, textColor=SLATE, leftIndent=26, spaceAfter=1)
    s["bib"] = ParagraphStyle("bib", fontName="DVSerif", fontSize=9.2, leading=13.2, textColor=NAVY, leftIndent=22, firstLineIndent=-22, spaceAfter=5, alignment=TA_JUSTIFY)
    return s


ST = make_styles()


def draw_cover_bg(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, H - 0.35 * cm, W, 0.35 * cm, stroke=0, fill=1)
    canvas.setFillColor(BLUE)
    canvas.rect(0, 0, W, 0.25 * cm, stroke=0, fill=1)
    canvas.restoreState()


def draw_front_bg(canvas, doc):
    canvas.saveState()
    wm = os.path.join(FIG_DIR, "ESEN_Watermark.png")
    if os.path.exists(wm):
        canvas.drawImage(wm, (W - 9 * cm) / 2, (H - 9 * cm) / 2, width=9 * cm, height=9 * cm, mask="auto")
    if doc.front_start_page is None:
        doc.front_start_page = doc.page
    pnum = roman(doc.page - doc.front_start_page + 1)
    canvas.setFont("DVSans", 8.5)
    canvas.setFillColor(SLATE)
    canvas.drawCentredString(W / 2, 1.45 * cm, pnum)
    canvas.restoreState()


def draw_main_bg(canvas, doc):
    canvas.saveState()
    wm = os.path.join(FIG_DIR, "ESEN_Watermark.png")
    if os.path.exists(wm):
        canvas.drawImage(wm, (W - 9 * cm) / 2, (H - 9 * cm) / 2, width=9 * cm, height=9 * cm, mask="auto")
    if doc.main_start_page is None:
        doc.main_start_page = doc.page
    pnum = str(doc.page - doc.main_start_page + 1)

    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(2.5 * cm, H - 1.85 * cm, W - 2.2 * cm, H - 1.85 * cm)
    canvas.setFont("DVSans-I", 7.8)
    canvas.setFillColor(SLATE)
    canvas.drawString(2.5 * cm, H - 1.68 * cm, "TunisPack Industries — Pilotage BI (Cas fictif 2025)")
    canvas.setFont("DVSans-B", 7.8)
    canvas.setFillColor(NAVY)
    hdr_chap = doc.current_chapter if len(doc.current_chapter) <= 44 else doc.current_chapter[:41] + "..."
    canvas.drawRightString(W - 2.2 * cm, H - 1.68 * cm, hdr_chap)

    canvas.setFont("DVSans", 8.0)
    canvas.setFillColor(SLATE)
    canvas.drawString(2.5 * cm, 1.45 * cm, "ESEN Manouba · 2026–2027")
    canvas.setFont("DVSans-B", 8.5)
    canvas.setFillColor(NAVY)
    canvas.drawRightString(W - 2.2 * cm, 1.45 * cm, pnum)
    canvas.restoreState()


def add_chapter(story, kicker, title, is_appendix=False):
    story.append(PageBreak())
    p_k = Paragraph(kicker.upper(), ST["chap_kicker"])
    p_t = Paragraph(title, ST["chap_title"])
    p_t._meta_tag = ("chap", kicker, f"{kicker} — {title}" if not is_appendix else f"Annexe — {title}")
    rule = Table([[""]], colWidths=[CONTENT_W], rowHeights=[2])
    rule.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), BLUE), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    story.extend([p_k, p_t, rule, Spacer(1, 0.35 * cm)])


def add_unnumbered_chapter(story, title):
    story.append(PageBreak())
    p_t = Paragraph(title, ST["chap_title"])
    p_t._meta_tag = ("chap", "", title)
    rule = Table([[""]], colWidths=[CONTENT_W], rowHeights=[1.5])
    rule.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), BLUE), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    story.extend([p_t, rule, Spacer(1, 0.3 * cm)])


def add_sec(story, num, title):
    p = Paragraph(f"{num}&nbsp;&nbsp;{title}", ST["sec"])
    p._meta_tag = ("sec", num, f"{num} {title}")
    story.append(p)


def add_fig(story, fname, num_str, caption_text, width_cm=15.6, max_h_cm=10.2):
    path = os.path.join(FIG_DIR, fname)
    with PILImage.open(path) as im:
        iw, ih = im.size
    w_pt = width_cm * cm
    h_pt = w_pt * (ih / iw)
    if h_pt > max_h_cm * cm:
        h_pt = max_h_cm * cm
        w_pt = h_pt * (iw / ih)
    img = Image(path, width=w_pt, height=h_pt)
    img.hAlign = "CENTER"
    cap = Paragraph(f"<b>Figure {num_str} :</b> {caption_text}", ST["cap"])
    cap._meta_tag = ("fig", f"Figure {num_str}", caption_text)
    story.append(KeepTogether([Spacer(1, 0.12 * cm), img, cap]))


def add_table(story, num_str, caption_text, headers, rows, col_widths_cm, right_cols=None):
    right_cols = right_cols or set()
    cap = Paragraph(f"Tableau {num_str} : {caption_text}", ST["tab_cap"])
    cap._meta_tag = ("tab", f"Tableau {num_str}", caption_text)
    data = [[Paragraph(h, ST["th"]) for h in headers]]
    for r in rows:
        data.append([
            Paragraph(str(c), ST["td_r"] if idx in right_cols else ST["td"])
            for idx, c in enumerate(r)
        ])
    t = Table(data, colWidths=[w * cm for w in col_widths_cm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PILL_BLUE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, colors.HexColor("#F8FAFC")]),
        ("LINEABOVE", (0, 0), (-1, 0), 1.0, NAVY),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, BLUE),
        ("LINEBELOW", (0, -1), (-1, -1), 1.0, NAVY),
        ("GRID", (0, 1), (-1, -1), 0.25, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(KeepTogether([cap, t, Spacer(1, 0.25 * cm)]))


def add_box(story, title, body_html, accent=BLUE):
    t = Table(
        [
            [Paragraph(title, ST["box_title"])],
            [Paragraph(body_html, ST["box_body"])],
        ],
        colWidths=[CONTENT_W],
    )
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), accent),
        ("BACKGROUND", (0, 1), (-1, 1), LIGHT_BLUE if accent != AMBER else LIGHT_AMBER),
        ("BOX", (0, 0), (-1, -1), 0.8, accent),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(KeepTogether([Spacer(1, 0.1 * cm), t, Spacer(1, 0.22 * cm)]))


def add_code(story, caption_text, lines):
    code_html = "<br/>".join(
        l.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(" ", "&nbsp;")
        for l in lines
    )
    t = Table([[Paragraph(code_html, ST["code"])]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
        ("BOX", (0, 0), (-1, -1), 0.7, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    cap = Paragraph(f"<i>{caption_text}</i>", ST["cap"])
    story.append(KeepTogether([Spacer(1, 0.1 * cm), t, cap]))


def build_story(prev_meta):
    story = []
    k = D["kpi"]
    k10 = k["KPI10_Taux_erreurs_donnees_avant_pct"]
    dt = k10["detail_types"]
    mt = D["maintenance_totaux"]
    m04 = D["maintenance_par_machine"]["M04"]
    l1, l2, l3 = D["production_par_ligne"]["L1"], D["production_par_ligne"]["L2"], D["production_par_ligne"]["L3"]
    f04, f07 = D["fournisseurs_perf"]["F04"], D["fournisseurs_perf"]["F07"]

    # ------------------------------------------------------------------
    # PAGE DE GARDE (Cover)
    # ------------------------------------------------------------------
    story.append(NextPageTemplate("cover"))
    center_hdr = ParagraphStyle("ch", fontName="DVSans-B", fontSize=9.5, leading=13, textColor=SLATE, alignment=TA_CENTER)
    center_uni = ParagraphStyle("cu", fontName="DVSans-B", fontSize=14, leading=18, textColor=NAVY, alignment=TA_CENTER)
    center_sub = ParagraphStyle("cs", fontName="DVSans", fontSize=10.5, leading=14, textColor=BLUE, alignment=TA_CENTER)
    center_tit = ParagraphStyle("ct", fontName="DVSans-B", fontSize=19.5, leading=25, textColor=NAVY, alignment=TA_CENTER)
    center_subtit = ParagraphStyle("cst", fontName="DVSerif", fontSize=11.5, leading=16, textColor=SLATE, alignment=TA_CENTER)

    story.append(Paragraph("RÉPUBLIQUE TUNISIENNE · UNIVERSITÉ DE LA MANOUBA", center_hdr))
    story.append(Paragraph("ÉCOLE SUPÉRIEURE D'ÉCONOMIE NUMÉRIQUE (ESEN MANOUBA)", center_uni))
    story.append(Paragraph("Systèmes d'Information et Économie Numérique (SI &amp; BI)", center_sub))
    story.append(Spacer(1, 0.55 * cm))
    emblem = Image(os.path.join(FIG_DIR, "ESEN_Emblem.png"), width=3.2 * cm, height=3.2 * cm)
    emblem.hAlign = "CENTER"
    story.append(emblem)
    story.append(Spacer(1, 0.45 * cm))
    story.append(Paragraph("PROJET ACADÉMIQUE — ISDM-BI-2026", ParagraphStyle("tag", fontName="DVSans-B", fontSize=9.5, textColor=BLUE, alignment=TA_CENTER)))
    story.append(Spacer(1, 0.25 * cm))
    rule_c = Table([[""]], colWidths=[CONTENT_W], rowHeights=[1.8])
    rule_c.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY)]))
    story.append(rule_c)
    story.append(Spacer(1, 0.35 * cm))
    story.append(Paragraph("Système d'information pour le pilotage décisionnel d'une entreprise industrielle", center_tit))
    story.append(Spacer(1, 0.25 * cm))
    story.append(Paragraph("Cas TunisPack Industries (Données simulées 2025) : Audit SI, Qualité des Données et Pilotage Power BI", center_subtit))
    story.append(Spacer(1, 0.35 * cm))
    story.append(rule_c)
    story.append(Spacer(1, 0.55 * cm))
    story.append(Paragraph("<i>Rapport présenté en vue de la validation du module</i><br/><b>Information and Digital Systems Management</b>", ParagraphStyle("mod", fontName="DVSerif", fontSize=10.5, leading=15, textColor=NAVY, alignment=TA_CENTER)))
    story.append(Spacer(1, 0.55 * cm))

    team_tbl = Table(
        [
            [Paragraph("<b>Équipe de réalisation — Groupe TunisPack</b>", ParagraphStyle("tt", fontName="DVSans-B", fontSize=10, textColor=NAVY, alignment=TA_CENTER)), ""],
            [Paragraph("<b>Med Aziz Tabakh</b>", ST["td"]), Paragraph("Groupe TunisPack · Membre 1", ST["td"])],
            [Paragraph("<b>Wissal Jaafer</b>", ST["td"]), Paragraph("Groupe TunisPack · Membre 2", ST["td"])],
            [Paragraph("<b>Ikbel Matmati</b>", ST["td"]), Paragraph("Groupe TunisPack · Membre 3", ST["td"])],
        ],
        colWidths=[6.5 * cm, 6.5 * cm],
    )
    team_tbl.setStyle(TableStyle([
        ("SPAN", (0, 0), (1, 0)),
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
        ("BOX", (0, 0), (-1, -1), 0.9, BLUE),
        ("LINEBELOW", (0, 0), (1, 0), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ]))
    team_tbl.hAlign = "CENTER"
    story.append(team_tbl)
    story.append(Spacer(1, 0.55 * cm))
    story.append(Paragraph("<b>Encadrement académique :</b> Mme Ibtihel Jlassi — Enseignante encadrante, ESEN Manouba", ParagraphStyle("enc", fontName="DVSerif", fontSize=10.5, textColor=NAVY, alignment=TA_CENTER)))
    story.append(Spacer(1, 0.45 * cm))
    story.append(Paragraph("<b>Transparence : Cas fictif — Données synthétiques déterministes (Exercice 2025, graine 20250101).</b>", ParagraphStyle("tr", fontName="DVSans-B", fontSize=8.8, textColor=AMBER, alignment=TA_CENTER)))
    story.append(Spacer(1, 0.9 * cm))
    story.append(Paragraph("<b>Année universitaire : 2026–2027</b>", ParagraphStyle("yr", fontName="DVSans-B", fontSize=10.5, textColor=NAVY, alignment=TA_CENTER)))

    # ------------------------------------------------------------------
    # ATTESTATION & DÉCLARATION (Pages préliminaires type Main.tex)
    # ------------------------------------------------------------------
    story.append(NextPageTemplate("cover"))
    story.append(PageBreak())
    story.append(Paragraph("ÉCOLE SUPÉRIEURE D'ÉCONOMIE NUMÉRIQUE (ESEN MANOUBA)", center_uni))
    story.append(Spacer(1, 0.3 * cm))
    story.append(emblem)
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph("ATTESTATION D'ENCADREMENT", ParagraphStyle("at", fontName="DVSans-B", fontSize=14, textColor=NAVY, alignment=TA_CENTER)))
    story.append(Spacer(1, 0.6 * cm))
    story.append(Paragraph(
        "Le présent rapport intitulé <b>« Système d'information pour le pilotage décisionnel d'une entreprise industrielle »</b> (cas fictif <b>TunisPack Industries</b>, exercice simulé 2025) a été préparé et soumis par <b>Med Aziz Tabakh</b>, <b>Wissal Jaafer</b> et <b>Ikbel Matmati</b> dans le cadre du cours <b>Information and Digital Systems Management</b> à l'ESEN Manouba au titre de l'année universitaire 2026–2027.",
        ST["body"]
    ))
    story.append(Paragraph(
        "Ce travail respecte les exigences académiques et méthodologiques du module, notamment la traçabilité complète des données synthétiques (graine <font name='DVMono'>20250101</font>), l'audit des flux du système d'information et l'architecture décisionnelle Power BI en thème clair.",
        ST["body"]
    ))
    story.append(Spacer(1, 2.0 * cm))
    sig_tbl = Table(
        [
            [Paragraph("<b>Encadrante académique</b>", ST["td"]), Paragraph("<b>Validation du module</b>", ST["td"])],
            [Paragraph("Mme Ibtihel Jlassi<br/>Enseignante encadrante, ESEN Manouba", ST["td"]), Paragraph("Systèmes d'Information et Économie Numérique<br/>Année universitaire 2026–2027", ST["td"])],
            [Spacer(1, 1.4 * cm), Spacer(1, 1.4 * cm)],
            [Paragraph("______________________________<br/>Signature", ST["td"]), Paragraph("______________________________<br/>Signature", ST["td"])],
        ],
        colWidths=[8.0 * cm, 8.0 * cm],
    )
    story.append(sig_tbl)

    story.append(PageBreak())
    story.append(Paragraph("DÉCLARATION D'ORIGINALITÉ ET DE TRANSPARENCE", ParagraphStyle("dc", fontName="DVSans-B", fontSize=14, textColor=NAVY, alignment=TA_CENTER)))
    story.append(Spacer(1, 0.6 * cm))
    story.append(Paragraph(
        "Nous, membres du <b>Groupe TunisPack</b> (Med Aziz Tabakh, Wissal Jaafer et Ikbel Matmati), étudiants à l'ESEN Manouba, déclarons que ce rapport est le résultat original de nos travaux réalisés sous l'encadrement de Mme Ibtihel Jlassi au cours de l'année universitaire 2026–2027.",
        ST["body"]
    ))
    for item in [
        "1. L'organisation étudiée (TunisPack Industries, Ben Arous) et l'ensemble des données 2025 (4\u00a0195 lignes brutes, 10 fournisseurs, 15 articles, 6 produits, 8 machines) sont entièrement fictifs et générés de manière déterministe (graine 20250101).",
        "2. Aucune donnée personnelle ni donnée réelle d'entreprise n'a été exploitée, conformément à la loi organique tunisienne n° 2004-63 (INPDP).",
        "3. Tous les chiffres, taux et graphiques proviennent des scripts sources et du fichier réconcilié 04_Donnees/Resume_metriques_reconciliees.json.",
        "4. Les sources académiques et documentations techniques utilisées sont citées dans la bibliographie.",
    ]:
        story.append(Paragraph(item, ST["bullet"]))
    story.append(Spacer(1, 2.0 * cm))
    sig3 = Table(
        [
            [Paragraph("_____________________<br/>Med Aziz Tabakh", ST["td"]), Paragraph("_____________________<br/>Wissal Jaafer", ST["td"]), Paragraph("_____________________<br/>Ikbel Matmati", ST["td"])]
        ],
        colWidths=[5.4 * cm, 5.4 * cm, 5.4 * cm],
    )
    story.append(sig3)

    # ------------------------------------------------------------------
    # REMERCIEMENTS, RÉSUMÉ & ABSTRACT (Numérotation romaine via front)
    # ------------------------------------------------------------------
    story.append(NextPageTemplate("front"))
    add_unnumbered_chapter(story, "Remerciements")
    story.append(Paragraph(
        "Nous adressons nos sincères remerciements à Madame <b>Ibtihel Jlassi</b>, enseignante à l'École Supérieure d'Économie Numérique (ESEN Manouba), pour son encadrement rigoureux, ses orientations méthodologiques dans le cadre du cours <i>Information and Digital Systems Management</i> et l'exigence de cohérence qu'elle a insufflée à la démarche d'audit et de pilotage décisionnel.",
        ST["body"]
    ))
    story.append(Paragraph(
        "Nos remerciements vont également au corps professoral et à l'administration de l'ESEN Manouba pour la qualité de la formation dispensée, ainsi qu'aux membres du jury académique pour le temps consacré à l'évaluation de ce travail.",
        ST["body"]
    ))

    add_unnumbered_chapter(story, "Résumé et Abstract")
    add_sec(story, "", "Résumé (Français)")
    story.append(Paragraph(
        "Dans un environnement manufacturier soumis à de fortes contraintes de coûts et de délais, la fragmentation des systèmes d'information opérationnels compromet la réactivité des décisions. Ce projet académique, réalisé à l'ESEN Manouba (2026–2027), audite le système d'information d'une PME industrielle tunisienne fictive de plasturgie, <b>TunisPack Industries</b> (~80 salariés, 3 lignes, 8 machines, 6 produits finis, 15 articles en stock et 10 fournisseurs sur l'exercice simulé 2025, graine 20250101).",
        ST["body"]
    ))
    story.append(Paragraph(
        "L'analyse révèle cinq silos bureautiques générant ressaisies manuelles, casses mixtes et absence de traçabilité transversale. Une chaîne décisionnelle en quatre couches a été conçue et implémentée : extraction CSV UTF-8, préparation et mise en quarantaine sous Power Query (M), modélisation en étoile préservant six grains distincts, et calcul de douze KPI normalisés en DAX via DIVIDE(). Sur 4\u00a0195 lignes brutes, Power Query écarte 28 erreurs bloquantes et normalise 20 anomalies mineures, portant la qualité des données chargées à 100,00\u00a0% (4\u00a0167 lignes).",
        ST["body"]
    ))
    story.append(Paragraph(
        "La restitution en thème clair sur cinq pages démontre le piège des moyennes globales : alors que la réalisation usine (95,98\u00a0%), la conformité (97,94\u00a0%) et la disponibilité (96,71\u00a0%) respectent les cibles consolidées, la désagrégation isole la souffleuse <b>M04</b> (523,38\u00a0h d'arrêt, 50,2\u00a0% du parc, dispo 86,81\u00a0%), la ligne <b>L2</b> (92,75\u00a0% de réalisation, 3,79\u00a0% de rebut) et les fournisseurs <b>F04</b> (44,68\u00a0% OTIF) et <b>F07</b> (53,33\u00a0% OTIF) responsables des ruptures fin décembre (<b>A02</b> et <b>A15</b>).",
        ST["body"]
    ))
    story.append(Paragraph("<b>Mots-clés :</b> Business Intelligence, Audit SI, Qualité des données, Power Query (M), Modèle en étoile, DAX, Power BI, PDCA.", ST["body"]))

    add_sec(story, "", "Abstract (English)")
    story.append(Paragraph(
        "This academic project, carried out at ESEN Manouba (2026–2027), audits the operational information system of a fictional Tunisian plastics manufacturing SME, <b>TunisPack Industries</b> (~80 employees, 3 production lines, 8 machines, 6 finished products, 15 stock items, and 10 suppliers over the deterministically simulated 2025 fiscal year, seed 20250101). Initial operations rely on five isolated spreadsheets causing shadow IT and blind spots between equipment failures, scrap, and stockouts.",
        ST["body"]
    ))
    story.append(Paragraph(
        "We designed and implemented a four-layer BI pipeline using UTF-8 CSV sources, Power Query (M) staging with automated quarantine, a multi-fact star/snowflake dimensional model preserving six distinct grains, and twelve normalized DAX indicators using safe DIVIDE() ratios. Power Query intercepts 28 blocking errors and normalizes 20 minor anomalies across 4,195 raw records, achieving 100.00% data validity on 4,167 loaded rows, while the five-page light-theme dashboard exposes local bottlenecks on M04, L2, F04/F07, and stockouts A02/A15.",
        ST["body"]
    ))
    story.append(Paragraph("<b>Keywords:</b> Business Intelligence, Information Systems Audit, Data Quality, Power Query M, Star Schema, DAX, Power BI, PDCA.", ST["body"]))

    # ------------------------------------------------------------------
    # TABLE DES MATIÈRES, FIGURES, TABLEAUX, ABRÉVIATIONS & SYMBOLES
    # ------------------------------------------------------------------
    add_unnumbered_chapter(story, "Table des matières")
    if prev_meta["toc"]:
        for lvl, _, txt, pg in prev_meta["toc"]:
            st_use = ST[f"toc{min(lvl, 2)}"]
            row = Table([[Paragraph(txt, st_use), Paragraph(pg, ParagraphStyle("tp", parent=st_use, alignment=TA_RIGHT))]], colWidths=[CONTENT_W - 1.5 * cm, 1.5 * cm])
            row.setStyle(TableStyle([("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
            story.append(row)
    else:
        story.append(Paragraph("<i>Génération de la table des matières lors de la seconde passe...</i>", ST["body"]))

    add_unnumbered_chapter(story, "Liste des figures")
    for lbl, txt, pg in prev_meta["lof"]:
        row = Table([[Paragraph(f"<b>{lbl}</b> — {txt}", ST["toc1"]), Paragraph(pg, ParagraphStyle("tp", parent=ST["toc1"], alignment=TA_RIGHT))]], colWidths=[CONTENT_W - 1.4 * cm, 1.4 * cm])
        row.setStyle(TableStyle([("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5)]))
        story.append(row)

    add_unnumbered_chapter(story, "Liste des tableaux")
    for lbl, txt, pg in prev_meta["lot"]:
        row = Table([[Paragraph(f"<b>{lbl}</b> — {txt}", ST["toc1"]), Paragraph(pg, ParagraphStyle("tp", parent=ST["toc1"], alignment=TA_RIGHT))]], colWidths=[CONTENT_W - 1.4 * cm, 1.4 * cm])
        row.setStyle(TableStyle([("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5)]))
        story.append(row)

    add_unnumbered_chapter(story, "Liste des abréviations et symboles")
    abbrevs = [
        ["BFR", "Besoin en Fonds de Roulement", "MTTR", "Mean Time To Repair (Temps moyen de réparation)"],
        ["BI", "Business Intelligence (Informatique décisionnelle)", "NC", "Non-Conformité"],
        ["CSV", "Comma-Separated Values", "OF", "Ordre de Fabrication"],
        ["DAX", "Data Analysis Expressions", "OTIF", "On-Time In-Full (Livraison complète et à temps)"],
        ["ESEN", "École Supérieure d'Économie Numérique", "PBIX", "Power BI Desktop Project File"],
        ["ETL", "Extract, Transform, Load", "PDCA", "Plan–Do–Check–Act (Roue de Deming)"],
        ["FK / PK", "Foreign Key / Primary Key", "PQ", "Power Query (Langage M)"],
        ["HDPE / PET", "Polyéthylène haute densité / Polytéréphtalate d'éthylène", "ROI / VAN", "Retour sur Investissement / Valeur Actuelle Nette"],
        ["INPDP", "Instance Nationale de Protection des Données Personnelles", "SI / TND", "Système d'Information / Dinar Tunisien"],
    ]
    add_table(story, "0.1", "Principales abréviations utilisées dans le rapport", ["Sigle", "Signification", "Sigle", "Signification"], abbrevs, [2.0, 6.1, 2.0, 6.2])
    syms = [
        ["Q_plan / Q_fab / Q_reb", "Quantités planifiée, fabriquée et rebutée sur ligne (pièces)"],
        ["Q_ctrl / Q_déf", "Quantités inspectée et défectueuse au contrôle lot (pièces)"],
        ["H_ouv / H_arrêt", "Heures d'ouverture planifiées (31 744 h) et d'arrêt non planifié (h)"],
        ["MTTR / R_val / OTIF", "Temps moyen de réparation (h), rotation en valeur (tours/an) et taux OTIF (%)"],
    ]
    add_table(story, "0.2", "Liste des principaux symboles", ["Symbole", "Définition et unité"], syms, [4.5, 11.8])

    # ------------------------------------------------------------------
    # CORPS PRINCIPAL (Chapitres 1 à 6, numérotation arabe)
    # ------------------------------------------------------------------
    story.append(NextPageTemplate("main"))

    # CHAPITRE 1
    add_chapter(story, "Chapitre 1", "Introduction générale")
    add_sec(story, "1.1", "Contexte du projet")
    story.append(Paragraph(
        "La performance opérationnelle d'une PME industrielle repose sur la coordination continue entre la planification de l'atelier, le contrôle qualité, la maintenance du parc machines, la gestion des stocks et les approvisionnements fournisseurs. Lorsque ces cinq fonctions tiennent leurs enregistrements dans des tableurs isolés, la direction ne dispose ni d'une vue consolidée fiable, ni d'un lien analytique entre un incident mécanique, une dérive de rebut et une rupture de matière première.",
        ST["body"]
    ))
    story.append(Paragraph(
        "Réalisé à l'ESEN Manouba durant l'année universitaire 2026–2027 dans le cadre du module <i>Information and Digital Systems Management</i>, ce projet examine le cas pédagogique de <b>TunisPack Industries</b>, une entreprise industrielle tunisienne fictive de plasturgie implantée par hypothèse à Ben Arous (~80 salariés) [7]. L'exercice étudié couvre l'année civile 2025 (<font name='DVMono'>01/01/2025</font> au <font name='DVMono'>31/12/2025</font>), avec une valorisation en dinars tunisiens (TND) et un jeu de données synthétiques généré de manière déterministe sous graine fixe (<font name='DVMono'>20250101</font>).",
        ST["body"]
    ))

    add_sec(story, "1.2", "Problématique")
    story.append(Paragraph(
        "Dans la configuration initiale auditée, les cinq services opérationnels consignent leurs activités quotidiennes dans des fichiers bureautiques distincts, sans identifiant maître unifié ni règle de validation automatisée. Cette fragmentation engendre des fichiers parallèles (<i>shadow IT</i>), des saisies manuelles répétitives, des casses et formats hétérogènes, ainsi qu'une incapacité à diagnostiquer les causes croisées des écarts.",
        ST["body"]
    ))
    add_box(
        story,
        "Problématique centrale retenue",
        "<i>« Comment un système de pilotage décisionnel fondé sur des données cohérentes peut-il aider TunisPack Industries à suivre sa production, la qualité, la disponibilité des machines, les stocks et la fiabilité des fournisseurs, à repérer les écarts opérationnels et à prioriser des actions d'amélioration ? »</i>",
    )

    add_sec(story, "1.3", "Motivation et six décisions managériales à soutenir")
    story.append(Paragraph(
        "Une lecture limitée aux moyennes globales d'usine masque les dérives locales critiques. Un taux de réalisation consolidé supérieur à 95\u00a0% ou une disponibilité globale supérieure à 96\u00a0% peuvent coexister avec l'effondrement d'une ligne spécifique ou d'un équipement goulot. L'enjeu consiste à éclairer six décisions managériales concrètes :",
        ST["body"]
    ))
    for d in [
        "1. Rééquilibrer la charge et la productivité entre les lignes L1, L2 et L3.",
        "2. Cibler la maintenance préventive sur les équipements concentrant les arrêts et un MTTR élevé.",
        "3. Standardiser les paramètres de moulage sur les produits dépassant les seuils de rebut ou de non-conformité.",
        "4. Recalibrer les seuils de réapprovisionnement pour éliminer les ruptures tout en réduisant le BFR immobilisé.",
        "5. Réallouer les commandes fournisseurs selon le taux de service OTIF mesuré.",
        "6. Verrouiller les saisies à la source afin d'éviter la propagation d'erreurs décisionnelles [11].",
    ]:
        story.append(Paragraph(d, ST["bullet"]))

    add_sec(story, "1.4", "Objectifs du projet et périmètre technique")
    story.append(Paragraph(
        "L'objectif général est de concevoir, documenter et démontrer une chaîne de BI industrielle complète, conforme au périmètre Power BI du cours, transformant des journaux multi-services bruts en indicateurs normalisés et en un tableau de bord exploitable. Quatre objectifs spécifiques en découlent : (1) auditer le SI existant et les six flux dans le respect de la loi organique 2004-63 [6] ; (2) fiabiliser les données par Power Query M [4] ; (3) modéliser en étoile sur six grains distincts avec douze KPI DAX équilibrés [1, 2, 9] ; (4) restituer en thème clair sur cinq pages et formuler un plan d'action PDCA [8].",
        ST["body"]
    ))
    story.append(Paragraph(
        "Par transparence technique, les scripts Power Query M, les formules DAX, le JSON réconcilié, la maquette HTML interactive et les captures HD ont été générés et vérifiés sous Linux, tandis que l'assemblage final en binaire <font name='DVMono'>.pbix</font> s'exécute sous Windows Power BI Desktop via <font name='DVMono'>05_Documentation/Guide_Installation.pdf</font>.",
        ST["body"]
    ))

    # CHAPITRE 2
    add_chapter(story, "Chapitre 2", "Contexte et analyse des besoins")
    add_sec(story, "2.1", "Environnement du projet et profil industriel")
    story.append(Paragraph(
        "TunisPack Industries est modélisée comme une PME tunisienne fictive de plasturgie employant environ 80 salariés sur un site unique à Ben Arous. Elle transforme des résines polymères (PET, HDPE, PP, PS, rPET) en emballages rigides pour les secteurs agroalimentaire et des boissons. La Figure 2.1 présente l'organigramme fonctionnel et la Figure 2.2 la cartographie des processus opérationnels.",
        ST["body"]
    ))
    add_fig(story, "fig01_organigramme.png", "2.1", "Organigramme fonctionnel fictif de TunisPack Industries (cinq services et cellule BI).", width_cm=15.4, max_h_cm=6.8)
    add_fig(story, "fig02_processus.png", "2.2", "Cartographie des processus industriels et flux physiques de TunisPack Industries.", width_cm=15.8, max_h_cm=5.8)

    parc_rows = [
        ["P01", "EMB-PET-150 (L2)", "Bouteille PET 1,5 L Eau", "Boissons (pièce)", "Seuil NC : 2,5 %"],
        ["P02", "EMB-PET-050 (L2)", "Bouteille PET 0,5 L Jus", "Boissons (pièce)", "Seuil NC : 2,5 %"],
        ["P03", "EMB-HDPE-100 (L2)", "Flacon HDPE 1 L Lait", "Produits laitiers (pièce)", "Seuil NC : 3,0 %"],
        ["P04", "EMB-PP-500 (L1)", "Barquette PP 500 g", "Agroalimentaire (pièce)", "Seuil NC : 3,0 %"],
        ["P05", "EMB-PS-125 (L1)", "Pot Yaourt PS 125 g", "Produits laitiers (pièce)", "Seuil NC : 2,5 %"],
        ["P06", "EMB-BOU-28 (L3)", "Bouchon PEHD 28 mm", "Fermetures (pièce)", "Seuil NC : 2,0 %"],
        ["M01", "L1 (4 200 pcs/h th.)", "Extrudeuse E1", "Extrusion feuille", "15/03/2019"],
        ["M02", "L1 (4 200 pcs/h th.)", "Thermoformeuse T1", "Thermoformage", "10/06/2020"],
        ["M03", "L1 (4 200 pcs/h th.)", "Thermoformeuse T2", "Thermoformage", "05/11/2021"],
        ["M04", "L2 (3 600 pcs/h th.)", "Souffleuse S1 (ancienne)", "Soufflage PET/HDPE", "20/02/2016"],
        ["M05", "L2 (3 600 pcs/h th.)", "Souffleuse S2", "Soufflage PET/HDPE", "12/04/2022"],
        ["M06", "L2 (3 600 pcs/h th.)", "Presse Injection Préformes I1", "Injection", "01/09/2020"],
        ["M07", "L3 (5 500 pcs/h th.)", "Presse Bouchons B1", "Injection rapide", "18/01/2021"],
        ["M08", "L3 (5 500 pcs/h th.)", "Empileuse & Contrôle C1", "Finition", "22/05/2023"],
    ]
    add_table(story, "2.1", "Référentiel des produits finis (DIM_PRODUIT) et du parc machines (DIM_MACHINE)", ["ID", "Référence / Ligne", "Libellé", "Catégorie / Type", "Seuil / Service"], parc_rows, [1.4, 3.2, 4.9, 3.6, 3.2])

    add_sec(story, "2.2", "Audit des quatre familles de dysfonctionnements et solutions comparées")
    dysf = [
        ["1. SI contournés (Shadow IT)", "Tableurs parallèles ; écarts sorties stock vs conso", "Pas de formulaire unifié", "Aucune source de vérité", "Habitudes Excel locales"],
        ["2. Mauvaise intégration", "Aucun lien Achats–Stocks ; casses mixtes (l2, p03)", "Pas de clé maître partagée", "Référentiels non partagés", "Ressaisies répétées"],
        ["3. Complexité perçue", "Clôtures mensuelles lentes ; unités mixtes (kg, l, pcs)", "Formats de dates locaux", "Procédure imprécise", "Surcharge fin de mois"],
        ["4. Défaut d'appropriation", "Champs vides (Poste, CauseDéfaut, CausePanne)", "Aucun contrôle bloquant", "Pas de data owner", "Utilité non perçue"],
    ]
    add_table(story, "2.2", "Diagnostic des quatre familles de dysfonctionnements du SI initial", ["Famille", "Symptôme observé", "Cause technique", "Cause organisationnelle", "Cause humaine"], dysf, [3.1, 4.0, 3.1, 3.1, 3.0])

    add_sec(story, "2.3", "Acteurs, cas d'utilisation UML, exigences et conformité INPDP")
    story.append(Paragraph(
        "Sept acteurs interagissent avec le système cible (Figure 2.3) : cinq acteurs de saisie terrain, l'Analyste BI garant du pipeline Power Query / DAX, et le binôme Direction / Chefs de service qui pilote les actions PDCA. Les exigences fonctionnelles couvrent l'ingestion des cinq journaux, le contrôle qualité automatisé, le calcul des douze KPI, la navigation synchronisée sur cinq pages et le suivi des alertes ; les exigences non fonctionnelles garantissent la reproductibilité déterministe, la sûreté des dénominateurs, la lisibilité en thème clair et le respect strict de la loi organique tunisienne n° 2004-63 (aucune donnée nominative individuelle) [6].",
        ST["body"]
    ))
    add_fig(story, "fig03_use_cases.png", "2.3", "Diagramme de cas d'utilisation UML du système décisionnel TunisPack BI.", width_cm=15.8, max_h_cm=7.2)

    # CHAPITRE 3
    add_chapter(story, "Chapitre 3", "Conception et architecture")
    add_sec(story, "3.1", "Architecture décisionnelle en quatre couches et six flux d'information")
    story.append(Paragraph(
        "L'architecture cible sépare quatre couches (Figure 3.1) : Sources CSV UTF-8, Préparation ETL Power Query (M) avec requêtes de staging non chargées, Modèle dimensionnel & DAX, et Restitution Power BI en cinq pages. La circulation de l'information suit six flux F1 à F6 (Figure 3.2) incluant la boucle de rétroaction corrective PDCA vers la source.",
        ST["body"]
    ))
    add_fig(story, "fig05_architecture_bi.png", "3.1", "Architecture décisionnelle en quatre couches retenue pour TunisPack Industries.", width_cm=15.8, max_h_cm=5.2)
    add_fig(story, "fig04_flux_information.png", "3.2", "Cartographie des six flux d'information et boucle corrective PDCA.", width_cm=15.8, max_h_cm=6.8)

    add_sec(story, "3.2", "Conception du modèle dimensionnel et séparation des grains")
    story.append(Paragraph(
        "Conformément aux principes de modélisation dimensionnelle de Kimball [1] et aux bonnes pratiques Microsoft Power BI [3], les six tables de faits ne sont jamais fusionnées en table plate afin d'éviter tout produit cartésien. Chaque fait conserve son grain atomique : 1\u00a0239 OF journaliers (FAIT_PRODUCTION), 615 contrôles de lots (FAIT_QUALITÉ), 227 interventions (FAIT_MAINTENANCE), 96 capacités mensuelles machine (FAIT_OUVERTURE_MACHINE = 31\u00a0744\u00a0h), 1\u00a0657 mouvements signés (FAIT_STOCK_MOUVEMENT) et 429 lignes de commande (FAIT_COMMANDE). Les Figures 3.3 et 3.4 détaillent les cardinalités 1:* unidirectionnelles et les clés primaires/étrangères.",
        ST["body"]
    ))
    add_fig(story, "fig06_modele_etoile.png", "3.3", "Schéma en étoile/flocon Power BI : six dimensions partagées et six tables de faits.", width_cm=15.8, max_h_cm=7.2)
    add_fig(story, "fig07_modele_dimensionnel.png", "3.4", "Modèle dimensionnel détaillé (PK, FK et attributs).", width_cm=15.8, max_h_cm=6.8)

    add_sec(story, "3.3", "Justification des choix technologiques")
    tech_rows = [
        ["Stockage brut", "CSV UTF-8 (virgule, point)", "Format universel lisible par Power Query (code page 65001) et versionnable."],
        ["Préparation ETL", "Power Query (langage M)", "Intégré à Power BI Desktop, traçable par étapes nommées, sans serveur tiers."],
        ["Modélisation", "Schéma en étoile multi-faits (1:*)", "Sépare les six grains, évite le filtrage bidirectionnel et stabilise les sommes DAX."],
        ["Calculs KPI", "DAX avec DIVIDE(..., BLANK())", "Évite les divisions par zéro et maintient l'homogénéité des unités (pièce, TND)."],
        ["Validation", "Python 3, JSON, HTML & captures", "Assure la génération déterministe (graine 20250101) et le contrôle hors Windows."],
    ]
    add_table(story, "3.1", "Choix technologiques et justifications méthodologiques", ["Composant", "Technologie retenue", "Justification technique et académique"], tech_rows, [3.0, 4.3, 9.0])

    # CHAPITRE 4
    add_chapter(story, "Chapitre 4", "Implémentation")
    add_sec(story, "4.1", "Pipeline ETL Power Query (M) et règle 1-10-100")
    story.append(Paragraph(
        "En application de la règle 1-10-100 [11], le pipeline Power Query (Figure 4.1) passe chaque source par une requête intermédiaire <font name='DVMono'>stg_*</font> (chargement désactivé) qui normalise textes, casses et dates ISO sans modifier silencieusement aucune valeur métier substantielle. Ensuite, <font name='DVMono'>Table.Distinct</font> élimine 9 doublons exacts, les jointures internes (<font name='DVMono'>JoinKind.Inner</font>) écartent les clés orphelines, et <font name='DVMono'>Table.SelectRows</font> met en quarantaine 19 violations de règles métier.",
        ST["body"]
    ))
    add_fig(story, "fig08_etl_pipeline.png", "4.1", "Pipeline ETL Power Query (M) : de l'extraction brute au chargement en étoile.", width_cm=15.8, max_h_cm=4.2)
    add_code(story, "Extrait vérifié de FAIT_PRODUCTION dans 03_Dashboard/Power_Query_Scripts.txt", [
        'let Source = stg_Production_Brute,',
        '    SansDoublons = Table.Distinct(Source, {"ProductionID"}),',
        '    JointProduit = Table.NestedJoin(SansDoublons, {"ProduitID"}, DIM_PRODUIT, {"ProduitID"}, "P", JoinKind.Inner),',
        '    JointLigne   = Table.NestedJoin(Table.RemoveColumns(JointProduit, {"P"}), {"LigneID"}, DIM_LIGNE, {"LigneID"}, "L", JoinKind.Inner),',
        '    ReglesMetier = Table.SelectRows(Table.RemoveColumns(JointLigne, {"L"}), each',
        '        [DateID] >= "2025-01-01" and [DateID] <= "2025-12-31" and',
        '        [QuantitéPlanifiée] > 0 and [QuantitéFabriquée] >= 0 and',
        '        [QuantitéRebut] >= 0 and [QuantitéRebut] <= [QuantitéFabriquée])',
        'in ReglesMetier',
    ])

    add_sec(story, "4.2", "Mesures DAX, principe d'équilibre et catalogue des KPI")
    story.append(Paragraph(
        "Toutes les mesures DAX (<font name='DVMono'>03_Dashboard/DAX_Measures.txt</font>) protègent leurs ratios via <font name='DVMono'>DIVIDE()</font> [5] et appaient chaque indicateur de vitesse ou de volume à un indicateur de maîtrise pour prévenir l'effet Goodhart [9] : Productivité vs Taux de défauts, MTTR vs Disponibilité, Rotation stock (valorisée en TND pour ne pas additionner kg, litres et pièces) vs Ruptures. Le Tableau 4.1 détaille les douze KPI et leurs exclusions.",
        ST["body"]
    ))
    add_code(story, "Extrait vérifié des mesures DAX MTTR et OTIF dans 03_Dashboard/DAX_Measures.txt", [
        'MTTR (heures) = DIVIDE(',
        '    CALCULATE(SUM(FAIT_MAINTENANCE[HeuresRéparation]),',
        '        FAIT_MAINTENANCE[TypeIntervention] = "Corrective",',
        '        FAIT_MAINTENANCE[Statut] = "Clôturée", FAIT_MAINTENANCE[HeuresRéparation] > 0),',
        '    [Nb pannes clôturées], BLANK())',
        'Taux de service fournisseur (OTIF) = DIVIDE([Lignes complètes à temps], [Lignes échues non annulées], BLANK())',
    ])
    kpi_rows = [
        ["Production", "KPI01 Réalisation", "Q_fab / Q_plan", ">= 95,0 %", "Ordres avec Q_plan > 0 (1 239 OF)"],
        ["Production", "KPI01b Productivité", "Q_fab / H_fonct", "3 500 pcs/h", "H_fonct > 0 ; comparaison L1/L2/L3"],
        ["Production", "KPI02 Rebut ligne", "Q_reb / Q_fab", "<= 3,0 %", "Rebut atelier distinct du contrôle lot"],
        ["Qualité", "KPI03 Non-conformité", "Q_déf / Q_ctrl", "<= 2,5 %", "Échantillon inspecté > 0 (615 lots)"],
        ["Qualité", "KPI03b Conformité", "(Q_ctrl - Q_déf) / Q_ctrl", ">= 97,5 %", "Complément exact à 100 % du KPI03"],
        ["Maintenance", "KPI04 Disponibilité", "(H_ouv - H_arrêt) / H_ouv", ">= 90,0 %", "Base calendrier 31 744 h (8 × 3 968 h)"],
        ["Maintenance", "KPI05 MTTR", "Somme H_rép / Nb clôturées", "<= 4,0 h", "194 clôturées ; 2 en cours exclues"],
        ["Stocks", "KPI06 Sous seuil", "Nb sous seuil / 15", "<= 10,0 %", "État au 31/12/2025 (cible 0 rupture)"],
        ["Stocks", "KPI07 Rotation", "Conso TND / Stock moy TND", "6,0 /an", "Valorisation TND (zone cible 4 à 10)"],
        ["Achats", "KPI08 Ponctualité", "Lignes OTIF / Réceptionnées", ">= 95,0 %", "413 lignes échues réceptionnées"],
        ["Achats", "KPI09 Service OTIF", "Lignes OTIF / Échues", ">= 90,0 %", "Exclut 12 annulées et 3 prom. janv. 26"],
        ["Données", "KPI10 Qualité data", "(Brutes - Bloq.) / Brutes", "0,0 % err.", "28 bloquantes écartées par PQ"],
    ]
    add_table(story, "4.1", "Catalogue des douze KPI implémentés, formules DAX et règles d'exclusion", ["Domaine", "KPI", "Formule DAX", "Cible", "Règle de dénominateur & exclusions"], kpi_rows, [2.1, 3.0, 3.8, 2.0, 5.4])

    add_sec(story, "4.3", "Restitution Power BI en thème clair (Page 1)")
    story.append(Paragraph(
        "Le tableau de bord articule cinq pages interconnectées par cinq segments synchronisés : Synthèse Direction (Figure 4.2), Production & Qualité, Maintenance & Machines, Stocks & Approvisionnement, et Qualité des Données & Décisions (Pages 2 à 5 en Annexe A).",
        ST["body"]
    ))
    add_fig(story, "Dashboard_Page1_Synthese_Direction.png", "4.2", "Page 1 du tableau de bord Power BI (Thème Clair) : Synthèse Direction.", width_cm=15.8, max_h_cm=9.2)

    # CHAPITRE 5
    add_chapter(story, "Chapitre 5", "Résultats, tests et évaluation")
    add_sec(story, "5.1", "Résultats des tests qualité des données (KPI 10)")
    story.append(Paragraph(
        "L'exécution de <font name='DVMono'>04_Donnees/reconcilier_et_exporter.py</font> vérifie les règles Power Query sur 4\u00a0195 enregistrements bruts : 28 erreurs bloquantes sont écartées (0,67\u00a0% : 9 doublons et 19 violations métier/orphelines) et 20 anomalies mineures sont normalisées, portant la validité à 100,00\u00a0% sur 4\u00a0167 lignes chargées (Figure 5.1 et Tableau 5.1).",
        ST["body"]
    ))
    add_fig(story, "fig09_qualite_donnees.png", "5.1", "Résultats de l'audit qualité (KPI 10) et répartition des 48 anomalies.", width_cm=15.8, max_h_cm=6.2)
    dq_rows = [
        [x["Table"], fmt_int(x["LignesBrutes"]), str(x["Doublons"]), str(x["ValeursManquantes"]), str(x["ValeursInvalides"]), str(x["NormalisationsFormat"]), fmt_int(x["LignesNettoyees"]), f"{fmt_dec(x['TauxQualiteAvantPct'])} %", "100,00 %"]
        for x in D["qualite_donnees_synthese"]
    ]
    dq_rows.append(["TOTAL FAITS", fmt_int(k10["brutes"]), str(dt["doublons"]), str(dt["manquantes"]), str(dt["invalides_bloquantes"]), str(dt["format_casse"]), fmt_int(k10["nettoyees"]), f"{fmt_dec(k10['qualite_avant_pct'])} %", "100,00 %"])
    add_table(story, "5.1", "Bilan quantitatif du nettoyage par table source", ["Table source", "Brutes", "Dbl.", "Manq.", "Inval.", "Fmt.", "Nettoyées", "Qual. Avant", "Qual. Après"], dq_rows, [4.2, 1.4, 1.0, 1.1, 1.1, 1.0, 1.9, 2.3, 2.3], right_cols={1, 2, 3, 4, 5, 6, 7, 8})

    add_sec(story, "5.2", "Synthèse consolidée et désagrégation Production / Qualité")
    story.append(Paragraph(
        "La Figure 5.2 montre que les taux usine (95,98\u00a0% réalisation, 97,94\u00a0% conformité, 96,71\u00a0% disponibilité) atteignent les cibles. Toutefois, la désagrégation Production (Figure 5.3, Tableau 5.2) révèle une fracture nette : L1 (97,54\u00a0%, 3\u00a0063 pcs/h) et L3 (97,40\u00a0%, 4\u00a0152 pcs/h) dépassent 95\u00a0%, tandis que L2 tombe à 92,75\u00a0% (2\u00a0396 pcs/h, 3,79\u00a0% rebut) avec quatre mois sous cible de juin à septembre (94,20\u00a0% en septembre).",
        ST["body"]
    ))
    add_fig(story, "fig10_catalogue_kpi.png", "5.2", "Synthèse des KPI en pourcentage : réalisé 2025 vs cibles pédagogiques.", width_cm=15.2, max_h_cm=6.2)
    add_fig(story, "fig11_perf_production.png", "5.3", "Performance Production : volumes mensuels et comparaison des lignes L1, L2, L3.", width_cm=15.8, max_h_cm=6.2)

    prod_tbl = []
    lib_p = {
        "P01": "Bouteille PET 1,5 L Eau", "P02": "Bouteille PET 0,5 L Jus", "P03": "Flacon HDPE 1 L Lait",
        "P04": "Barquette PP 500 g", "P05": "Pot Yaourt PS 125 g", "P06": "Bouchon PEHD 28 mm",
    }
    line_p = {"P01": "L2", "P02": "L2", "P03": "L2", "P04": "L1", "P05": "L1", "P06": "L3"}
    for pid in ["P01", "P02", "P03", "P04", "P05", "P06"]:
        pr, qu = D["production_par_produit"][pid], D["qualite_par_produit"][pid]
        prod_tbl.append([
            f"{pid} ({line_p[pid]})", lib_p[pid], fmt_int(pr["plan"]), fmt_int(pr["fab"]),
            f"{fmt_dec(pr['atteinte_pct'])} %", fmt_int(pr["productivite_pcs_h"]), f"{fmt_dec(pr['rebut_pct'])} %",
            fmt_int(qu["ctrl"]), f"{fmt_dec(qu['nc_pct'])} %",
        ])
    add_table(story, "5.2", "Performance Production et Qualité désagrégée par produit fini", ["Produit", "Libellé", "Planifié", "Fabriqué", "Réal.", "Pcs/h", "Rebut", "Inspecté", "Défauts"], prod_tbl, [1.5, 3.6, 1.9, 1.9, 1.4, 1.3, 1.4, 1.8, 1.5], right_cols={2, 3, 4, 5, 6, 7, 8})

    story.append(Paragraph(
        "En Qualité, 1\u00a0908\u00a0238 pièces inspectées sur 615 lots comptent 39\u00a0249 défauts (2,06\u00a0% NC). Les produits L2 dépassent le seuil d'alerte de 2,5\u00a0% : P03 (3,44\u00a0%) et P01 (3,05\u00a0%). Le Pareto (Figure 5.4) isole trois causes cumulant 78,9\u00a0% des défauts : bavure de moulage (37,4\u00a0%), épaisseur irrégulière (26,7\u00a0%) et déformation thermique (14,8\u00a0%).",
        ST["body"]
    ))
    add_fig(story, "fig12_perf_qualite.png", "5.4", "Performance Qualité : comparaison rebut/défauts par produit et Pareto des causes.", width_cm=15.8, max_h_cm=6.2)

    add_sec(story, "5.3", "Maintenance, Stocks et Fournisseurs")
    story.append(Paragraph(
        "Les 227 interventions (196 correctives, 31 préventives) cumulent 1\u00a0042,89\u00a0h d'arrêt sur 31\u00a0744\u00a0h d'ouverture (disponibilité 96,71\u00a0%), un MTTR de 3,96\u00a0h (194 clôturées ; 2 en cours exclues) et 216\u00a0785,24\u00a0TND. La souffleuse M04 (2016) concentre à elle seule 61 pannes, 523,38\u00a0h (50,2\u00a0% des arrêts usine), une disponibilité de 86,81\u00a0%, un MTTR de 6,21\u00a0h et 105\u00a0751,11\u00a0TND, avec un pic en juillet (176,83\u00a0h) et août (162,69\u00a0h) (Figure 5.5, Tableau 5.3).",
        ST["body"]
    ))
    add_fig(story, "fig13_perf_maintenance.png", "5.5", "Performance Maintenance : concentration des arrêts sur M04 et dégradation estivale.", width_cm=15.8, max_h_cm=6.2)
    mach_tbl = []
    for mid, m in sorted(D["maintenance_par_machine"].items(), key=lambda kv: kv[1]["HeuresArretNonPlan"], reverse=True):
        mach_tbl.append([
            mid, f"{m['LibelléMachine']} ({m['LigneID']})", str(m["NbIncidentsCorrectifs"]),
            fmt_dec(m["HeuresArretNonPlan"]), f"{fmt_dec(m['DisponibilitePct'])} %",
            f"{fmt_dec(m['MTTRCorrectifHeures'])} h", f"{fmt_dec(m['CoutTotalTND'])} TND",
        ])
    add_table(story, "5.3", "Criticité maintenance par machine classée par heures d'arrêt", ["ID", "Machine (Ligne)", "Pannes", "Arrêts (h)", "Dispo.", "MTTR", "Coût simulé"], mach_tbl, [1.2, 5.2, 1.5, 1.9, 1.8, 1.7, 3.0], right_cols={2, 3, 4, 5, 6})

    story.append(Paragraph(
        "Au 31/12/2025, la valeur de clôture des stocks atteint 984\u00a0281,85\u00a0TND (rotation globale 2,56\u00a0tours/an pour une cible de 6,0). Deux références critiques sont en rupture totale (stock = 0) : A02 Résine HDPE et A15 Joint haute pression buse (13,33\u00a0% sous seuil), pendant que A06 rPET (0,94/an) et A04 PS choc (1,36/an) immobilisent le BFR. Côté achats, sur 414 lignes échues (12 annulées et 3 promises en janv. 2026 exclues), la ponctualité atteint 79,90\u00a0% (330/413) et l'OTIF 79,71\u00a0% (330/414), pénalisés par F04 (44,68\u00a0%) et F07 (53,33\u00a0%) (Figure 5.6).",
        ST["body"]
    ))
    add_fig(story, "fig14_perf_stocks_otif.png", "5.6", "Couverture des articles critiques au 31/12/2025 et taux OTIF des 10 fournisseurs.", width_cm=15.8, max_h_cm=6.2)

    add_sec(story, "5.4", "Discussion transversale et limites")
    add_box(
        story,
        "Prudence analytique : corrélation vs causalité et limites assumées",
        "La concomitance estivale entre la chaleur ambiante, les pannes de M04 (2016) et les défauts thermiques de L2 constitue une corrélation forte, non une preuve causale définitive. Limites assumées : (1) données, tarifs et cibles 100 % synthétiques (graine 20250101) ; (2) réception finale unique modélisée par ligne de commande ; (3) assemblage binaire .pbix à exécuter sous Windows Power BI Desktop.",
        accent=AMBER,
    )

    # CHAPITRE 6
    add_chapter(story, "Chapitre 6", "Conclusion et perspectives")
    add_sec(story, "6.1", "Synthèse des réalisations et atteinte des objectifs")
    story.append(Paragraph(
        "Ce projet démontre qu'une chaîne décisionnelle légère — associant Power Query M, modèle dimensionnel à grains séparés et mesures DAX protégées par DIVIDE() — transforme cinq tableurs cloisonnés en un pilotage industriel fiable. Les quatre objectifs spécifiques sont atteints : audit SI conforme à la loi 2004-63, qualité des données portée de 99,33\u00a0% à 100,00\u00a0% (28 erreurs bloquantes isolées), modèle multi-faits sans duplication de sommes, et dépassement du biais des moyennes consolidées sur cinq pages en thème clair.",
        ST["body"]
    ))

    add_sec(story, "6.2", "Plan d'action priorisé PDCA et estimation financière indicative")
    add_fig(story, "fig15_matrice_priorisation.png", "6.1", "Matrice de priorisation Effort / Impact des cinq recommandations TunisPack.", width_cm=14.8, max_h_cm=6.8)
    rec_rows = [
        ["P1 · Quick Win", "Qualité brute 99,33 % (28 bloq.)", "Listes contrôlées Excel, dates ISO & règles PQ", "BI & Services (M1)", "Qualité = 100 %"],
        ["P1 · Urgent", "Ruptures A02/A15 ; F04/F07", "Stock sécurité A02/A15 + réalloc. 40 % F01/F03/F06", "Achats & Mag. (M1–M2)", "0 rupture ; OTIF >= 90 %"],
        ["P2 · Structurant", "M04 = 523,4 h (Dispo 86,81 %)", "Préventif mensuel M04 + kit joints A15", "Maintenance (M3)", "Dispo >= 92 % ; MTTR <= 4 h"],
        ["P2 · Qualité", "Rebut L2 3,79 % (Pareto 78,9 %)", "Standardiser T°/pression moules & 1re pièce", "Qualité & L2 (M2–M4)", "Rebut <= 2,8 % ; NC <= 2,5 %"],
        ["P3 · Gouvernance", "Surstocks A04/A06 ; silos", "Plafonds A04/A06, 1 data owner/service, PDCA", "Direction (M3–M6)", "Rot. 4–6/an ; adopt. >= 90 %"],
    ]
    add_table(story, "6.1", "Plan d'action priorisé, responsables, délais et KPI cibles", ["Priorité", "Constat mesuré", "Action corrective", "Resp. / Délai", "KPI cible"], rec_rows, [2.3, 3.2, 5.2, 2.7, 2.9])

    roi_rows = [
        ["Investissement initial (Année 0)", "38 500 TND", "Gabarits/formation (3 500) + révision M04 & kit A15 (28 000) + outillage L2 (7 000)"],
        ["Coût annuel récurrent", "6 000 TND/an", "Pièces d'usure et main-d'œuvre préventive mensuelle sur M04"],
        ["Gains bruts annuels estimés", "65 500 TND/an", "Baisse simulée 45 % arrêts M04 (~47 500) + réduction rebuts L2 (~18 000)"],
        ["Gain net / Payback / ROI 3 ans / VAN", "59 500 TND/an · 0,65 an", "ROI 3 ans : 363,6 % · VAN (10 %) : +109 471 TND (hypothèses pédagogiques)"],
    ]
    add_table(story, "6.2", "Chiffrage financier indicatif du plan d'action (hypothèses pédagogiques)", ["Poste financier", "Montant simulé", "Hypothèse retenue"], roi_rows, [4.5, 3.2, 8.6])

    add_sec(story, "6.3", "Difficultés rencontrées, leçons apprises et perspectives")
    story.append(Paragraph(
        "La séparation des granularités entre six faits incompatibles et la modélisation explicite du calendrier d'ouverture machine (31\u00a0744\u00a0h) ont constitué les défis structurants. En perspective, l'équipe recommande d'assembler le fichier <font name='DVMono'>.pbix</font> sous Windows Power BI Desktop, de conduire un pilote PDCA de trois mois sur L2/M04 avec données réelles, et d'étendre le modèle achats aux livraisons partielles multiples.",
        ST["body"]
    ))

    # ANNEXES
    add_chapter(story, "Annexe A", "Captures complémentaires et référentiels détaillés", is_appendix=True)
    add_sec(story, "A.1", "Pages 2 à 5 du tableau de bord Power BI (Thème Clair)")
    add_fig(story, "Dashboard_Page2_Production_Qualite.png", "A.1", "Page 2 du tableau de bord : Production & Qualité.", width_cm=14.6, max_h_cm=8.5)
    add_fig(story, "Dashboard_Page3_Maintenance_Machines.png", "A.2", "Page 3 du tableau de bord : Maintenance & Machines.", width_cm=14.6, max_h_cm=8.5)
    add_fig(story, "Dashboard_Page4_Stocks_Approvisionnement.png", "A.3", "Page 4 du tableau de bord : Stocks & Approvisionnement.", width_cm=14.6, max_h_cm=8.5)
    add_fig(story, "Dashboard_Page5_Qualite_Decisions.png", "A.4", "Page 5 du tableau de bord : Qualité des Données & Décisions.", width_cm=14.6, max_h_cm=8.5)

    add_sec(story, "A.2", "État détaillé des 15 articles en stock au 31/12/2025")
    art_rows = []
    for aid, a in D["stock_par_article"].items():
        st_txt = "RUPTURE" if a["EnRupture"] else ("Sous seuil" if a["SousSeuil"] else ("Surstock" if a["Surstock"] else "Conforme"))
        art_rows.append([aid, a["LibelléArticle"], a["UnitéStock"], fmt_dec(a["StockCloture"], 0), fmt_dec(a["SeuilRéappro"], 0), fmt_dec(a["RotationAnnuelle"], 2), st_txt])
    add_table(story, "A.1", "État détaillé des 15 articles en stock au 31/12/2025", ["Code", "Article", "Unité", "Clôture", "Seuil", "Rot./an", "Statut"], art_rows, [1.2, 5.6, 1.7, 2.0, 1.8, 1.8, 2.2], right_cols={3, 4, 5})

    add_sec(story, "A.3", "Performance des 10 fournisseurs et contributions du groupe")
    f_rows = [
        [fid, f["NomFournisseurFictif"], f["CatégorieAchat"], str(f["LignesEchues"]), str(f["LignesOTIF"]), str(f["LignesPartielles"]), str(f["LignesEnRetard"]), f"{fmt_dec(f['TauxOTIFPct'])} %"]
        for fid, f in D["fournisseurs_perf"].items()
    ]
    add_table(story, "A.2", "Performance des 10 fournisseurs fictifs sur les 414 lignes échues (2025)", ["ID", "Fournisseur fictif", "Catégorie", "Échues", "OTIF", "Part.", "Retard", "OTIF %"], f_rows, [1.0, 4.9, 3.0, 1.4, 1.2, 1.2, 1.4, 2.2], right_cols={3, 4, 5, 6, 7})

    eq_rows = [
        ["Med Aziz Tabakh", "Cadrage, audit SI, exigences UML, scripts Power Query M, architecture BI et LaTeX.", "~5 min (Diapos 1–6)"],
        ["Wissal Jaafer", "Dictionnaire, audit qualité (KPI 10), modèle en étoile, mesures DAX et réconciliation.", "~5 min (Diapos 7–11)"],
        ["Ikbel Matmati", "Design thème clair du dashboard, analyse résultats, recommandations PDCA et slides.", "~5 min (Diapos 12–16)"],
    ]
    add_table(story, "A.3", "Répartition des contributions et temps de parole du groupe TunisPack", ["Membre", "Contributions principales", "Soutenance (15 min)"], eq_rows, [3.4, 9.7, 3.2])

    # BIBLIOGRAPHIE (Style IEEE numéroté)
    add_unnumbered_chapter(story, "Bibliographie")
    bibs = [
        "[1] R. Kimball and M. Ross, <i>The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling</i>, 3rd ed. Indianapolis, IN: John Wiley &amp; Sons, 2013.",
        "[2] M. Russo and A. Ferrari, <i>The Definitive Guide to DAX: Business Intelligence for Microsoft Power BI, SQL Server Analysis Services, and Excel</i>, 2nd ed. Microsoft Press, 2019.",
        "[3] Microsoft Learn, « Understand star schema and the importance for Power BI », 2025. Disponible sur : https://learn.microsoft.com/en-us/power-bi/guidance/star-schema.",
        "[4] Microsoft Learn, « Power Query M formula language reference », 2025. Disponible sur : https://learn.microsoft.com/en-us/powerquery-m/.",
        "[5] Microsoft Learn, « Data Analysis Expressions (DAX) Reference: DIVIDE, CALCULATE, SUMX », 2025. Disponible sur : https://learn.microsoft.com/en-us/dax/.",
        "[6] République Tunisienne, « Loi organique n° 2004-63 du 27 juillet 2004 portant sur la protection des données à caractère personnel », <i>JORT</i>, n° 61, 2004.",
        "[7] I. Jlassi, « Supports de cours : Information and Digital Systems Management (Chapitres 1 à 6) », ESEN Manouba, Université de la Manouba, 2026.",
        "[8] W. E. Deming, <i>Out of the Crisis</i>. Cambridge, MA: MIT Press, 1986.",
        "[9] C. A. E. Goodhart, « Problems of Monetary Management: The UK Experience », <i>Monetary Theory and Practice</i>, pp. 91–121, 1984.",
        "[10] International Organization for Standardization, « ISO 22400-2: Automation systems and integration — Key performance indicators (KPIs) for manufacturing operations management », 2014.",
        "[11] T. C. Redman, <i>Data Quality for the Information Age</i>. Boston, MA: Artech House, 1996.",
    ]
    for b in bibs:
        story.append(Paragraph(b, ST["bib"]))

    return story


def compile_two_passes():
    pass_meta = {"toc": [], "lof": [], "lot": []}
    for pass_num in (1, 2):
        curr_meta = {"toc": [], "lof": [], "lot": []}
        doc = TrackedDoc(
            OUT_PDF,
            curr_meta,
            pagesize=A4,
            leftMargin=2.5 * cm,
            rightMargin=2.2 * cm,
            topMargin=2.4 * cm,
            bottomMargin=2.3 * cm,
            title="Rapport TunisPack Industries — ESEN Manouba",
            author="Groupe TunisPack",
        )
        frame = Frame(2.5 * cm, 2.3 * cm, CONTENT_W, H - 4.7 * cm, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        doc.addPageTemplates([
            PageTemplate(id="cover", frames=[frame], onPage=draw_cover_bg),
            PageTemplate(id="front", frames=[frame], onPageEnd=draw_front_bg),
            PageTemplate(id="main", frames=[frame], onPageEnd=draw_main_bg),
        ])
        story = build_story(pass_meta)
        doc.build(story)
        pass_meta = curr_meta
    print(f"Rapport PDF compilé (2 passes TOC/LOF/LOT) -> {OUT_PDF}")


if __name__ == "__main__":
    compile_two_passes()
