#!/usr/bin/env python3
"""
Générateur OpenXML (.pptx) 16:9 — Design Exécutif Clair Modernisé (refonte complète).
Palette : Canvas #FAFBFD, Card #FFFFFF, Navy #17365D, Blue #2878B5 (#EAF3F8),
Teal #168A83 (#E5F4F1), Orange #D97706 (#FFF2DF), Purple #7651A8 (#F1ECF8),
Red #DC2626 (#FEE2E2), Slate #586174, Bordures #DCE3EC.
"""

import os
import zipfile
from PIL import Image
from xml.sax.saxutils import escape

EMU_INCH = 914400
SLIDE_W = int(13.333 * EMU_INCH)
SLIDE_H = int(7.5 * EMU_INCH)
FONT_FACE = "DejaVu Sans"

PALETTE = {
    "navy": "17365D",
    "blue": "2878B5",
    "light_blue": "EAF3F8",
    "teal": "168A83",
    "light_teal": "E5F4F1",
    "orange": "D97706",
    "light_orange": "FFF2DF",
    "amber_ink": "92400E",
    "purple": "7651A8",
    "light_purple": "F1ECF8",
    "red": "DC2626",
    "light_red": "FEE2E2",
    "gray": "586174",
    "light_gray": "F1F5F9",
    "canvas": "FAFBFD",
    "surface": "F4F7FA",
    "border": "DCE3EC",
    "white": "FFFFFF",
}

PHASES = [
    ("01", "Contexte"),
    ("02", "Audit SI"),
    ("03", "Données & Modèle"),
    ("04", "Résultats"),
    ("05", "Plan d'action"),
]


class SlideCanvas:
    """Constructeur graphique modulaire d'une diapositive 16:9 en thème clair."""

    def __init__(self, builder, slide_num, total_slides, section="", title="", subtitle="", is_cover=False, speaker="", active_phase="01"):
        self.builder = builder
        self.slide_num = slide_num
        self.total_slides = total_slides
        self.shapes = []
        self.rels = []
        self.sp_id = 2
        self.notes = ""

        if is_cover:
            self.rect(0, 0, 13.333, 7.5, PALETTE["canvas"])
            # Barre supérieure bicolore Navy + Teal
            self.rect(0, 0, 8.35, 0.12, PALETTE["navy"])
            self.rect(8.35, 0, 4.983, 0.12, PALETTE["teal"])
            # Panneau droit de synthèse KPI
            self.rect(8.35, 0.12, 4.983, 7.38, PALETTE["surface"], PALETTE["border"])
        else:
            self.rect(0, 0, 13.333, 7.5, PALETTE["canvas"])
            # Top accent rule
            self.rect(0, 0, 9.4, 0.07, PALETTE["navy"])
            self.rect(9.4, 0, 3.933, 0.07, PALETTE["teal"])
            # En-tête blanc pur séparé par filet
            self.rect(0, 0.07, 13.333, 1.06, PALETTE["white"], PALETTE["border"])

            # Stepper 5 phases aligné proprement à gauche du badge CAS FICTIF
            step_widths = []
            for p_code, p_lbl in PHASES:
                is_cur = (p_code == active_phase)
                lbl_txt = f"{p_code} · {p_lbl}" if is_cur else p_code
                pw = (max(1.22, 0.42 + 0.082 * len(lbl_txt))) if is_cur else 0.46
                step_widths.append((p_code, lbl_txt, is_cur, pw))
            total_sw = sum(x[3] for x in step_widths) + 0.06 * (len(step_widths) - 1)
            step_x = 10.64 - total_sw
            for _, lbl_txt, is_cur, pw in step_widths:
                bg_s = PALETTE["navy"] if is_cur else PALETTE["light_gray"]
                fg_s = PALETTE["white"] if is_cur else PALETTE["gray"]
                self.round_rect(step_x, 0.14, pw, 0.24, bg_s, None, adj=50000)
                self.textbox(step_x, 0.14, pw, 0.24, [([(lbl_txt, is_cur, fg_s)], 7.4, "ctr")], valign="ctr", pad=(0.02, 0.02, 0, 0))
                step_x += pw + 0.06

            # Badge "CAS FICTIF · SIMULÉ 2025"
            self.round_rect(10.88, 0.13, 2.00, 0.26, PALETTE["light_orange"], PALETTE["orange"], adj=50000, line_w_pt=0.75)
            self.textbox(10.88, 0.13, 2.00, 0.26, [([("CAS FICTIF · SIMULÉ 2025", True, PALETTE["amber_ink"])], 7.8, "ctr")], valign="ctr", pad=(0.02, 0.02, 0, 0))

            # Pilule section + Titre + Sous-titre
            if section:
                self.round_rect(0.45, 0.15, 2.15, 0.23, PALETTE["light_blue"], PALETTE["blue"], adj=50000, line_w_pt=0.7)
                self.textbox(0.45, 0.15, 2.15, 0.23, [([(section, True, PALETTE["navy"])], 8.0, "ctr")], valign="ctr", pad=(0.04, 0.04, 0, 0))
                title_y = 0.43
                sub_y = 0.80
            else:
                title_y = 0.18
                sub_y = 0.62

            self.textbox(0.45, title_y, 12.40, 0.38, [([(title, True, PALETTE["navy"])], 18.5, "l")], pad=(0, 0.04, 0, 0), line_spc=105)
            if subtitle:
                self.textbox(0.45, sub_y, 12.40, 0.28, [([(subtitle, False, PALETTE["gray"])], 10.0, "l")], pad=(0, 0.04, 0, 0), line_spc=105)

            # Pied de page épuré + barre de progression
            self.rect(0.45, 7.06, 12.43, 0.015, PALETTE["border"])
            prog_w = 12.43 * (slide_num / total_slides)
            self.rect(0.45, 7.055, prog_w, 0.025, PALETTE["teal"])
            left_foot = "ESEN Manouba · TunisPack Industries (Données simulées 2025)"
            if speaker:
                left_foot += f"   |   Orateur : {speaker}"
            self.textbox(0.45, 7.10, 9.2, 0.30, [([(left_foot, False, PALETTE["gray"])], 8.5, "l")], valign="ctr", pad=(0, 0, 0, 0))
            self.textbox(10.0, 7.10, 2.88, 0.30, [([(f"{slide_num} / {total_slides}", True, PALETTE["navy"])], 8.8, "r")], valign="ctr", pad=(0, 0, 0, 0))

    def _nid(self):
        i = self.sp_id
        self.sp_id += 1
        return i

    def rect(self, x, y, w, h, fill_hex, line_hex=None, line_w_pt=0.75):
        sid = self._nid()
        ln = f'<a:ln w="{int(line_w_pt*12700)}"><a:solidFill><a:srgbClr val="{line_hex}"/></a:solidFill></a:ln>' if line_hex else '<a:ln><a:noFill/></a:ln>'
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="R{sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{int(x*EMU_INCH)}" y="{int(y*EMU_INCH)}"/><a:ext cx="{int(w*EMU_INCH)}" cy="{int(h*EMU_INCH)}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>{ln}</p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'
        )

    def round_rect(self, x, y, w, h, fill_hex, line_hex=None, adj=3200, line_w_pt=0.85):
        sid = self._nid()
        ln = f'<a:ln w="{int(line_w_pt*12700)}"><a:solidFill><a:srgbClr val="{line_hex}"/></a:solidFill></a:ln>' if line_hex else '<a:ln><a:noFill/></a:ln>'
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="RR{sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{int(x*EMU_INCH)}" y="{int(y*EMU_INCH)}"/><a:ext cx="{int(w*EMU_INCH)}" cy="{int(h*EMU_INCH)}"/></a:xfrm>'
            f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {adj}"/></a:avLst></a:prstGeom>'
            f'<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>{ln}</p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'
        )

    def circle_badge(self, x, y, d, fill_hex, text, text_hex="FFFFFF", sz=10.5):
        sid = self._nid()
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="C{sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{int(x*EMU_INCH)}" y="{int(y*EMU_INCH)}"/><a:ext cx="{int(d*EMU_INCH)}" cy="{int(d*EMU_INCH)}"/></a:xfrm>'
            f'<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="none" anchor="ctr" lIns="0" rIns="0" tIns="0" bIns="0"/><a:lstStyle/>'
            f'<a:p><a:pPr algn="ctr"/><a:r><a:rPr lang="fr-FR" sz="{int(sz*100)}" b="1"><a:solidFill><a:srgbClr val="{text_hex}"/></a:solidFill><a:latin typeface="{FONT_FACE}"/></a:rPr><a:t>{escape(str(text))}</a:t></a:r></a:p></p:txBody></p:sp>'
        )

    def textbox(self, x, y, w, h, paras, valign="t", pad=(0.06, 0.06, 0.04, 0.04), spc_aft_pt=3.0, line_spc=114):
        sid = self._nid()
        l_ins, r_ins, t_ins, b_ins = [int(v * EMU_INCH) for v in pad]
        p_xml = []
        for item in paras:
            if len(item) == 5:
                txt, sz, b, col, al = item
                runs = [(txt, b, col)]
            else:
                runs, sz, al = item
            al_attr = f' algn="{al}"' if al else ""
            r_xml = []
            for txt, b, col in runs:
                b_attr = ' b="1"' if b else ""
                r_xml.append(
                    f'<a:r><a:rPr lang="fr-FR" sz="{int(sz*100)}"{b_attr}>'
                    f'<a:solidFill><a:srgbClr val="{col}"/></a:solidFill>'
                    f'<a:latin typeface="{FONT_FACE}"/></a:rPr><a:t>{escape(str(txt))}</a:t></a:r>'
                )
            p_xml.append(
                f'<a:p><a:pPr{al_attr}><a:lnSpc><a:spcPct val="{int(line_spc*1000)}"/></a:lnSpc>'
                f'<a:spcAft><a:spcPts val="{int(spc_aft_pt*100)}"/></a:spcAft></a:pPr>{"".join(r_xml)}</a:p>'
            )
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="T{sid}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{int(x*EMU_INCH)}" y="{int(y*EMU_INCH)}"/><a:ext cx="{int(w*EMU_INCH)}" cy="{int(h*EMU_INCH)}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" anchor="{valign}" lIns="{l_ins}" rIns="{r_ins}" tIns="{t_ins}" bIns="{b_ins}"/><a:lstStyle/>{"".join(p_xml)}</p:txBody></p:sp>'
        )

    def card(self, x, y, w, h, title="", paras=None, fill="FFFFFF", border="DCE3EC", accent=None, accent_pos="top", pill=None, pill_bg=None, pill_fg=None, title_sz=11.5, title_col=None, spc_aft=3.0, line_spc=113):
        self.round_rect(x, y, w, h, fill, border, adj=2600)
        pad_l = 0.14
        pad_t = 0.10
        if accent:
            if accent_pos == "top":
                self.rect(x + 0.04, y, w - 0.08, 0.055, accent)
                pad_t = 0.13
            elif accent_pos == "left":
                self.rect(x, y + 0.05, 0.075, h - 0.10, accent)
                pad_l = 0.18

        cur_y = y + pad_t
        if title:
            t_col = title_col or PALETTE["navy"]
            title_w = w - pad_l - (1.42 if pill else 0.10)
            self.textbox(x + pad_l, cur_y, title_w, 0.32, [([(title, True, t_col)], title_sz, "l")], pad=(0, 0.04, 0, 0), spc_aft_pt=0, line_spc=108)
            if pill:
                pbg = pill_bg or PALETTE["light_blue"]
                pfg = pill_fg or PALETTE["navy"]
                self.round_rect(x + w - 1.38, cur_y - 0.01, 1.24, 0.24, pbg, pfg, adj=50000, line_w_pt=0.6)
                self.textbox(x + w - 1.38, cur_y - 0.01, 1.24, 0.24, [([(pill, True, pfg)], 7.8, "ctr")], valign="ctr", pad=(0.02, 0.02, 0, 0))
            cur_y += 0.32

        if paras:
            self.textbox(x + pad_l, cur_y, w - pad_l - 0.10, (y + h) - cur_y - 0.06, paras, pad=(0, 0.02, 0.01, 0.01), spc_aft_pt=spc_aft, line_spc=line_spc)

    def kpi_tile(self, x, y, w, h, label, value, sub, badge, accent, badge_bg, badge_fg, fill="FFFFFF"):
        self.round_rect(x, y, w, h, fill, PALETTE["border"], adj=2800)
        self.rect(x + 0.04, y, w - 0.08, 0.06, accent)
        self.textbox(x + 0.12, y + 0.10, w - 0.24, 0.22, [([(label.upper(), True, PALETTE["gray"])], 8.0, "l")], pad=(0, 0, 0, 0), spc_aft_pt=0)
        self.textbox(x + 0.12, y + 0.33, w - 0.24, 0.42, [([(value, True, accent)], 19.5, "l")], pad=(0, 0, 0, 0), spc_aft_pt=0, line_spc=100)
        self.textbox(x + 0.12, y + 0.76, w - 0.24, 0.22, [([(sub, False, PALETTE["gray"])], 8.2, "l")], pad=(0, 0, 0, 0), spc_aft_pt=0)
        if badge:
            self.round_rect(x + 0.12, y + h - 0.31, w - 0.24, 0.22, badge_bg, None, adj=50000)
            self.textbox(x + 0.12, y + h - 0.31, w - 0.24, 0.22, [([(badge, True, badge_fg)], 7.8, "ctr")], valign="ctr", pad=(0, 0, 0, 0))

    def callout(self, x, y, w, h, title, body, bg, accent, title_col=None):
        self.round_rect(x, y, w, h, bg, PALETTE["border"], adj=2000)
        self.rect(x, y + 0.04, 0.08, h - 0.08, accent)
        t_col = title_col or PALETTE["navy"]
        self.textbox(
            x + 0.18, y + 0.06, w - 0.28, h - 0.12,
            [([(title, True, t_col)], 10.5, "l"), ([(body, False, PALETTE["navy"])], 9.4, "l")],
            valign="ctr", pad=(0, 0, 0, 0), spc_aft_pt=2.0, line_spc=112
        )

    def image(self, x, y, max_w, max_h, img_path, frame=False, border="DCE3EC"):
        if frame:
            self.round_rect(x - 0.03, y - 0.03, max_w + 0.06, max_h + 0.06, "FFFFFF", border, adj=1800)
        fname, pw, ph = self.builder._next_media(img_path)
        rid = f"rIdImg{len(self.rels)+1}"
        self.rels.append((rid, f"../media/{fname}"))
        ratio = min((max_w * EMU_INCH) / pw, (max_h * EMU_INCH) / ph)
        ew, eh = int(pw * ratio), int(ph * ratio)
        ox = int(x * EMU_INCH + (max_w * EMU_INCH - ew) / 2)
        oy = int(y * EMU_INCH + (max_h * EMU_INCH - eh) / 2)
        sid = self._nid()
        self.shapes.append(
            f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="Img{sid}"/><p:cNvPicPr/><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{ox}" y="{oy}"/><a:ext cx="{ew}" cy="{eh}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
        )

    def table(self, x, y, w, h, headers, rows, col_widths=None, font_pt=9.2, header_bg="17365D", header_fg="FFFFFF", row_highlights=None):
        sid = self._nid()
        ncols = len(headers)
        if col_widths:
            total = sum(col_widths)
            col_emus = [int((cw / total) * w * EMU_INCH) for cw in col_widths]
        else:
            col_emus = [int(w * EMU_INCH / ncols)] * ncols
        row_h = int(h * EMU_INCH / (len(rows) + 1))
        grid = "".join(f'<a:gridCol w="{cw}"/>' for cw in col_emus)
        row_highlights = row_highlights or {}

        def make_cell(txt, bg, fg, bold=False, align="l"):
            b_attr = ' b="1"' if bold else ""
            return (
                f'<a:tc><a:txBody><a:bodyPr marL="70000" marR="70000" marT="35000" marB="35000" anchor="ctr"/>'
                f'<a:lstStyle/><a:p><a:pPr algn="{align}"/><a:r><a:rPr lang="fr-FR" sz="{int(font_pt*100)}"{b_attr}>'
                f'<a:solidFill><a:srgbClr val="{fg}"/></a:solidFill><a:latin typeface="{FONT_FACE}"/></a:rPr>'
                f'<a:t>{escape(str(txt))}</a:t></a:r></a:p></a:txBody>'
                f'<a:tcPr><a:solidFill><a:srgbClr val="{bg}"/></a:solidFill>'
                f'<a:lnL w="6350"><a:solidFill><a:srgbClr val="DCE3EC"/></a:solidFill></a:lnL>'
                f'<a:lnR w="6350"><a:solidFill><a:srgbClr val="DCE3EC"/></a:solidFill></a:lnR>'
                f'<a:lnT w="6350"><a:solidFill><a:srgbClr val="DCE3EC"/></a:solidFill></a:lnT>'
                f'<a:lnB w="6350"><a:solidFill><a:srgbClr val="CBD5E1"/></a:solidFill></a:lnB></a:tcPr></a:tc>'
            )

        trs = [f'<a:tr h="{row_h}">' + "".join(make_cell(hd, header_bg, header_fg, True) for hd in headers) + "</a:tr>"]
        for r_i, row in enumerate(rows):
            bg, fg0 = row_highlights.get(r_i, (PALETTE["surface"] if r_i % 2 == 1 else "FFFFFF", PALETTE["navy"]))
            cells = [make_cell(val, bg, fg0 if c_i == 0 else PALETTE["navy"], bold=(c_i == 0)) for c_i, val in enumerate(row)]
            trs.append(f'<a:tr h="{row_h}">' + "".join(cells) + "</a:tr>")

        self.shapes.append(
            f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="{sid}" name="Tbl{sid}"/>'
            f'<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{int(x*EMU_INCH)}" y="{int(y*EMU_INCH)}"/><a:ext cx="{int(w*EMU_INCH)}" cy="{int(h*EMU_INCH)}"/></p:xfrm>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl><a:tblPr firstRow="1" bandRow="1"/><a:tblGrid>{grid}</a:tblGrid>{"".join(trs)}</a:tbl>'
            f'</a:graphicData></a:graphic></p:graphicFrame>'
        )


class PptxLightBuilder:
    def __init__(self, total_slides=15):
        self.canvases = []
        self.media = []
        self.total_slides = total_slides

    def _next_media(self, img_path):
        with open(img_path, "rb") as f:
            data = f.read()
        with Image.open(img_path) as im:
            pw, ph = im.size
        idx = len(self.media) + 1
        fname = f"image{idx}.png"
        self.media.append((fname, data))
        return fname, pw, ph

    def new_slide(self, section="", title="", subtitle="", is_cover=False, speaker="", active_phase="01", notes=""):
        canvas = SlideCanvas(
            self,
            slide_num=len(self.canvases) + 1,
            total_slides=self.total_slides,
            section=section,
            title=title,
            subtitle=subtitle,
            is_cover=is_cover,
            speaker=speaker,
            active_phase=active_phase,
        )
        canvas.notes = notes
        self.canvases.append(canvas)
        return canvas

    def save(self, out_path):
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
            ct_overrides = [
                '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
                '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>',
                '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>',
                '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>',
            ]
            pres_rels = [
                '<Relationship Id="rIdM1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>',
                '<Relationship Id="rIdT1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>',
            ]
            sld_ids = []
            for i, canvas in enumerate(self.canvases, start=1):
                ct_overrides.append(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>')
                ct_overrides.append(f'<Override PartName="/ppt/notesSlides/notesSlide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/>')
                pres_rels.append(f'<Relationship Id="rIdS{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>')
                sld_ids.append(f'<p:sldId id="{255+i}" r:id="rIdS{i}"/>')

                s_rels = [
                    '<Relationship Id="rIdL1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>',
                    f'<Relationship Id="rIdN1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="../notesSlides/notesSlide{i}.xml"/>',
                ]
                for rid, target in canvas.rels:
                    s_rels.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{target}"/>')

                slide_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:spTree>
    <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
    <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
    {"".join(canvas.shapes)}
  </p:spTree></p:cSld>
</p:sld>"""
                zf.writestr(f"ppt/slides/slide{i}.xml", slide_xml)
                zf.writestr(f"ppt/slides/_rels/slide{i}.xml.rels", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{"".join(s_rels)}</Relationships>')
                notes_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:notes xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>
    <p:sp><p:nvSpPr><p:cNvPr id="2" name="Notes"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>
    <p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:t>{escape(canvas.notes)}</a:t></a:r></a:p></p:txBody></p:sp>
  </p:spTree></p:cSld>
</p:notes>"""
                zf.writestr(f"ppt/notesSlides/notesSlide{i}.xml", notes_xml)
                zf.writestr(f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="../slides/slide{i}.xml"/></Relationships>')

            for fname, data in self.media:
                zf.writestr(f"ppt/media/{fname}", data)
            zf.writestr("[Content_Types].xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>{"".join(ct_overrides)}</Types>')
            zf.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/></Relationships>')
            zf.writestr("ppt/presentation.xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rIdM1"/></p:sldMasterIdLst><p:sldIdLst>{"".join(sld_ids)}</p:sldIdLst><p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
            zf.writestr("ppt/_rels/presentation.xml.rels", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{"".join(pres_rels)}</Relationships>')
            zf.writestr("ppt/slideMasters/slideMaster1.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FAFBFD"/></a:solidFill></p:bgPr></p:bg><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/><p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rIdL1"/></p:sldLayoutIdLst></p:sldMaster>')
            zf.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdL1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/><Relationship Id="rIdT1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/></Relationships>')
            zf.writestr("ppt/slideLayouts/slideLayout1.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank"><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld></p:sldLayout>')
            zf.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdM1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/></Relationships>')
            zf.writestr("ppt/theme/theme1.xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="TunisPackExecutive"><a:themeElements><a:clrScheme name="TunisPack"><a:dk1><a:srgbClr val="17365D"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1><a:dk2><a:srgbClr val="586174"/></a:dk2><a:lt2><a:srgbClr val="F4F7FA"/></a:lt2><a:accent1><a:srgbClr val="2878B5"/></a:accent1><a:accent2><a:srgbClr val="168A83"/></a:accent2><a:accent3><a:srgbClr val="D97706"/></a:accent3><a:accent4><a:srgbClr val="7651A8"/></a:accent4><a:accent5><a:srgbClr val="DC2626"/></a:accent5><a:accent6><a:srgbClr val="EAF3F8"/></a:accent6><a:hlink><a:srgbClr val="2878B5"/></a:hlink><a:folHlink><a:srgbClr val="17365D"/></a:folHlink></a:clrScheme><a:fontScheme name="DejaVu"><a:majorFont><a:latin typeface="{FONT_FACE}"/></a:majorFont><a:minorFont><a:latin typeface="{FONT_FACE}"/></a:minorFont></a:fontScheme><a:fmtScheme name="Basic"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>')
        print(f"PPTX Exécutif Clair modernisé généré -> {out_path}")
