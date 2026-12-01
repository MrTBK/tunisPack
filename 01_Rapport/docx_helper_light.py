#!/usr/bin/env python3
"""
Générateur OpenXML (.docx) — Thème Clair Exécutif unifié (Navy/Blue/Teal).
Palette : Navy #17365D, Blue #2878B5 (#EAF3F8), Teal #168A83 (#E5F4F1),
Orange #D97706 (#FFF2DF), Purple #7651A8 (#F1ECF8), Red #DC2626 (#FEE2E2),
Surface #F8FAFC, Bordures #DCE3EC. Zéro fond sombre.
"""

import os
import zipfile
from PIL import Image
from xml.sax.saxutils import escape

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
    "light_gray": "F2F4F7",
    "surface": "F8FAFC",
    "border": "DCE3EC",
    "white": "FFFFFF",
}

BOX_STYLES = {
    "objectif": ("EAF3F8", "2878B5", "17365D"),
    "idee": ("E5F4F1", "168A83", "115E59"),
    "attention": ("FFF2DF", "D97706", "92400E"),
    "alerte": ("FEE2E2", "DC2626", "991B1B"),
    "definition": ("F2F4F7", "17365D", "17365D"),
    "exemple": ("F1ECF8", "7651A8", "5B21B6"),
}

TOTAL_W = 9360  # 6.5 in useful width on A4 with 1080 dxa margins


class DocxLightBuilder:
    def __init__(self, header_text="", footer_text=""):
        self.elements = []
        self.images = []
        self.header_text = header_text
        self.footer_text = footer_text

    def add_page_break(self):
        self.elements.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    def add_spacer(self, pt=4):
        sa = str(int(pt * 20))
        self.elements.append(f'<w:p><w:pPr><w:spacing w:before="0" w:after="{sa}"/></w:pPr></w:p>')

    def add_chapter_banner(self, tag, title, subtitle=""):
        """Bannière de chapitre épurée en thème clair avec liseré Navy/Teal."""
        sub_xml = ""
        if subtitle:
            sub_xml = (
                f'<w:p><w:pPr><w:spacing w:before="20" w:after="0"/></w:pPr>'
                f'<w:r><w:rPr><w:color w:val="{PALETTE["gray"]}"/><w:sz w:val="19"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(subtitle)}</w:t></w:r></w:p>'
            )
        self.elements.append(
            f'<w:tbl><w:tblPr><w:tblW w:w="{TOTAL_W}" w:type="dxa"/>'
            f'<w:tblBorders>'
            f'<w:top w:val="single" w:sz="18" w:space="0" w:color="{PALETTE["navy"]}"/>'
            f'<w:bottom w:val="single" w:sz="10" w:space="0" w:color="{PALETTE["teal"]}"/>'
            f'<w:left w:val="none"/><w:right w:val="none"/></w:tblBorders></w:tblPr>'
            f'<w:tr><w:tc><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="{PALETTE["surface"]}"/>'
            f'<w:tcMar><w:top w:w="110" w:type="dxa"/><w:bottom w:w="110" w:type="dxa"/>'
            f'<w:left w:w="140" w:type="dxa"/><w:right w:w="140" w:type="dxa"/></w:tcMar></w:tcPr>'
            f'<w:p><w:pPr><w:keepNext/><w:spacing w:after="25"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:color w:val="{PALETTE["blue"]}"/><w:sz w:val="17"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(tag.upper())}</w:t></w:r></w:p>'
            f'<w:p><w:pPr><w:keepNext/><w:spacing w:after="0"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:color w:val="{PALETTE["navy"]}"/><w:sz w:val="30"/><w:szCs w:val="30"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(title)}</w:t></w:r></w:p>'
            f'{sub_xml}'
            f'</w:tc></w:tr></w:tbl><w:p><w:pPr><w:keepNext/><w:spacing w:after="75"/></w:pPr></w:p>'
        )

    def add_heading(self, text, level=1):
        sizes = {1: "28", 2: "22", 3: "19"}
        colors = {1: PALETTE["navy"], 2: PALETTE["blue"], 3: PALETTE["teal"]}
        space_b = {1: "170", 2: "135", 3: "95"}
        space_a = {1: "80", 2: "55", 3: "40"}
        sz = sizes.get(level, "22")
        col = colors.get(level, PALETTE["navy"])
        border = ""
        if level == 1:
            border = f'<w:pBdr><w:bottom w:val="single" w:sz="12" w:space="4" w:color="{PALETTE["blue"]}"/></w:pBdr>'
        elif level == 2:
            border = f'<w:pBdr><w:bottom w:val="single" w:sz="4" w:space="2" w:color="{PALETTE["border"]}"/></w:pBdr>'
        self.elements.append(
            f'<w:p><w:pPr><w:keepNext/>{border}<w:spacing w:before="{space_b[level]}" w:after="{space_a[level]}"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:color w:val="{col}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
        )

    def add_paragraph(self, text, bold_prefix="", italic=False, align="both", size_pt=10.0, color=None, space_after=80):
        col = color or PALETTE["navy"]
        sz = str(int(size_pt * 2))
        jc = f'<w:jc w:val="{align}"/>' if align else ""
        r_prefix = ""
        if bold_prefix:
            r_prefix = (
                f'<w:r><w:rPr><w:b/><w:color w:val="{col}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(bold_prefix)}</w:t></w:r>'
            )
        it_xml = "<w:i/>" if italic else ""
        self.elements.append(
            f'<w:p><w:pPr>{jc}<w:spacing w:after="{space_after}" w:line="256" w:lineRule="auto"/></w:pPr>'
            f'{r_prefix}'
            f'<w:r><w:rPr>{it_xml}<w:color w:val="{col}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
        )

    def add_bullet(self, bold_prefix, text, size_pt=9.6, bullet_color=None):
        bcol = bullet_color or PALETTE["blue"]
        sz = str(int(size_pt * 2))
        r_pref = ""
        if bold_prefix:
            r_pref = (
                f'<w:r><w:rPr><w:b/><w:color w:val="{PALETTE["navy"]}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(bold_prefix)}</w:t></w:r>'
            )
        self.elements.append(
            f'<w:p><w:pPr><w:ind w:left="320" w:hanging="160"/><w:spacing w:after="45" w:line="246" w:lineRule="auto"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:color w:val="{bcol}"/><w:sz w:val="{sz}"/></w:rPr><w:t xml:space="preserve">▸  </w:t></w:r>'
            f'{r_pref}'
            f'<w:r><w:rPr><w:color w:val="{PALETTE["navy"]}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
        )

    def add_box(self, kind, title, body):
        """Encadré sémantique (objectif, idee, attention, alerte, definition, exemple)."""
        bg, border_col, title_col = BOX_STYLES.get(kind, BOX_STYLES["objectif"])
        paras = body if isinstance(body, (list, tuple)) else [body]
        body_xml = "".join(
            f'<w:p><w:pPr><w:spacing w:after="{0 if idx == len(paras)-1 else 35}" w:line="242" w:lineRule="auto"/></w:pPr>'
            f'<w:r><w:rPr><w:color w:val="{PALETTE["navy"]}"/><w:sz w:val="18"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(p)}</w:t></w:r></w:p>'
            for idx, p in enumerate(paras)
        )
        self.elements.append(
            f'<w:tbl><w:tblPr><w:tblW w:w="{TOTAL_W}" w:type="dxa"/>'
            f'<w:tblBorders>'
            f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_col}"/>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{PALETTE["border"]}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{PALETTE["border"]}"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{PALETTE["border"]}"/>'
            f'</w:tblBorders></w:tblPr>'
            f'<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="{bg}"/>'
            f'<w:tcMar><w:top w:w="85" w:type="dxa"/><w:bottom w:w="85" w:type="dxa"/><w:left w:w="140" w:type="dxa"/><w:right w:w="120" w:type="dxa"/></w:tcMar></w:tcPr>'
            f'<w:p><w:pPr><w:spacing w:after="30"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:color w:val="{title_col}"/><w:sz w:val="19"/></w:rPr><w:t>{escape(title)}</w:t></w:r></w:p>'
            f'{body_xml}</w:tc></w:tr></w:tbl><w:p><w:pPr><w:spacing w:after="65"/></w:pPr></w:p>'
        )

    def add_callout(self, title, body, bg=None, border_col=None):
        kind = "attention" if border_col == "D97706" else "objectif"
        if bg and border_col:
            self.elements.append(
                f'<w:tbl><w:tblPr><w:tblW w:w="{TOTAL_W}" w:type="dxa"/>'
                f'<w:tblBorders><w:left w:val="single" w:sz="24" w:space="0" w:color="{border_col}"/>'
                f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{PALETTE["border"]}"/>'
                f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{PALETTE["border"]}"/>'
                f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{PALETTE["border"]}"/></w:tblBorders></w:tblPr>'
                f'<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="{bg}"/>'
                f'<w:tcMar><w:top w:w="85" w:type="dxa"/><w:bottom w:w="85" w:type="dxa"/><w:left w:w="140" w:type="dxa"/><w:right w:w="120" w:type="dxa"/></w:tcMar></w:tcPr>'
                f'<w:p><w:pPr><w:spacing w:after="30"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="{PALETTE["navy"]}"/><w:sz w:val="19"/></w:rPr><w:t>{escape(title)}</w:t></w:r></w:p>'
                f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr><w:r><w:rPr><w:color w:val="{PALETTE["navy"]}"/><w:sz w:val="18"/></w:rPr><w:t xml:space="preserve">{escape(body)}</w:t></w:r></w:p>'
                f'</w:tc></w:tr></w:tbl><w:p><w:pPr><w:spacing w:after="65"/></w:pPr></w:p>'
            )
            return
        self.add_box(kind, title, body)

    def add_kpi_strip(self, cards):
        """Bande horizontale de 4 cartes KPI avec barre d'accent colorée."""
        n = len(cards)
        w = int(TOTAL_W / n)
        grid = "".join(f'<w:gridCol w:w="{w}"/>' for _ in range(n))
        cells = []
        for label, value, sub, accent in cards:
            cells.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="{PALETTE["surface"]}"/>'
                f'<w:tcBorders>'
                f'<w:top w:val="single" w:sz="20" w:space="0" w:color="{accent}"/>'
                f'<w:left w:val="single" w:sz="6" w:space="0" w:color="{PALETTE["border"]}"/>'
                f'<w:right w:val="single" w:sz="6" w:space="0" w:color="{PALETTE["border"]}"/>'
                f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{PALETTE["border"]}"/>'
                f'</w:tcBorders>'
                f'<w:tcMar><w:top w:w="75" w:type="dxa"/><w:bottom w:w="75" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tcMar></w:tcPr>'
                f'<w:p><w:pPr><w:spacing w:after="20"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="{PALETTE["gray"]}"/><w:sz w:val="15"/></w:rPr><w:t>{escape(label.upper())}</w:t></w:r></w:p>'
                f'<w:p><w:pPr><w:spacing w:after="20"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="{accent}"/><w:sz w:val="28"/></w:rPr><w:t>{escape(value)}</w:t></w:r></w:p>'
                f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr><w:r><w:rPr><w:color w:val="{PALETTE["gray"]}"/><w:sz w:val="15"/></w:rPr><w:t>{escape(sub)}</w:t></w:r></w:p>'
                f'</w:tc>'
            )
        self.elements.append(
            f'<w:tbl><w:tblPr><w:tblW w:w="{TOTAL_W}" w:type="dxa"/></w:tblPr>'
            f'<w:tblGrid>{grid}</w:tblGrid>'
            f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{"".join(cells)}</w:tr></w:tbl>'
            f'<w:p><w:pPr><w:spacing w:after="65"/></w:pPr></w:p>'
        )

    def add_code_block(self, title, code_lines, accent=None):
        """Bloc monospace propre pour extraits Power Query (M) ou DAX."""
        acc = accent or PALETTE["navy"]
        lines_xml = "".join(
            f'<w:p><w:pPr><w:spacing w:after="10" w:line="220" w:lineRule="auto"/></w:pPr>'
            f'<w:r><w:rPr><w:rFonts w:ascii="DejaVu Sans Mono" w:hAnsi="DejaVu Sans Mono"/><w:color w:val="{PALETTE["navy"]}"/><w:sz w:val="15"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(ln)}</w:t></w:r></w:p>'
            for ln in code_lines
        )
        self.elements.append(
            f'<w:tbl><w:tblPr><w:tblW w:w="{TOTAL_W}" w:type="dxa"/>'
            f'<w:tblBorders>'
            f'<w:left w:val="single" w:sz="18" w:space="0" w:color="{acc}"/>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{PALETTE["border"]}"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{PALETTE["border"]}"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{PALETTE["border"]}"/>'
            f'</w:tblBorders></w:tblPr>'
            f'<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="{PALETTE["surface"]}"/>'
            f'<w:tcMar><w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/><w:left w:w="120" w:type="dxa"/><w:right w:w="110" w:type="dxa"/></w:tcMar></w:tcPr>'
            f'<w:p><w:pPr><w:spacing w:after="30"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:color w:val="{acc}"/><w:sz w:val="17"/></w:rPr><w:t>{escape(title)}</w:t></w:r></w:p>'
            f'{lines_xml}</w:tc></w:tr></w:tbl><w:p><w:pPr><w:spacing w:after="65"/></w:pPr></w:p>'
        )

    def _cell_style(self, raw_val, default_fill):
        """Permet d'encoder un style optionnel (texte, fg_hex, bg_hex, bold) ou une chaîne simple."""
        if isinstance(raw_val, tuple):
            txt, fg, bg, is_b = raw_val
            return str(txt), fg or PALETTE["navy"], bg or default_fill, bool(is_b)
        return str(raw_val), PALETTE["navy"], default_fill, False

    def add_table(self, headers, rows, col_widths_dxa=None, font_size_pt=8.1):
        ncols = len(headers)
        if not col_widths_dxa:
            w = int(TOTAL_W / ncols)
            col_widths_dxa = [w] * ncols
        sz = str(int(font_size_pt * 2))

        grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_widths_dxa)
        trs = []
        h_cells = []
        for idx, h in enumerate(headers):
            h_cells.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{col_widths_dxa[idx]}" w:type="dxa"/>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="{PALETTE["light_blue"]}"/>'
                f'<w:tcMar><w:top w:w="60" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tcMar></w:tcPr>'
                f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="{PALETTE["navy"]}"/><w:sz w:val="{sz}"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(str(h))}</w:t></w:r></w:p></w:tc>'
            )
        trs.append(f'<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>{"".join(h_cells)}</w:tr>')

        for r_idx, row in enumerate(rows):
            default_fill = PALETTE["surface"] if r_idx % 2 == 1 else PALETTE["white"]
            cells = []
            for c_idx, raw_val in enumerate(row):
                txt, fg, bg, is_b = self._cell_style(raw_val, default_fill)
                b_xml = "<w:b/>" if is_b else ""
                cells.append(
                    f'<w:tc><w:tcPr><w:tcW w:w="{col_widths_dxa[c_idx]}" w:type="dxa"/>'
                    f'<w:shd w:val="clear" w:color="auto" w:fill="{bg}"/>'
                    f'<w:tcMar><w:top w:w="48" w:type="dxa"/><w:bottom w:w="48" w:type="dxa"/><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tcMar></w:tcPr>'
                    f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr><w:r><w:rPr>{b_xml}<w:color w:val="{fg}"/><w:sz w:val="{sz}"/></w:rPr>'
                    f'<w:t xml:space="preserve">{escape(txt)}</w:t></w:r></w:p></w:tc>'
                )
            trs.append(f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{"".join(cells)}</w:tr>')

        self.elements.append(
            f'<w:tbl><w:tblPr><w:tblW w:w="{TOTAL_W}" w:type="dxa"/>'
            f'<w:tblBorders>'
            f'<w:top w:val="single" w:sz="14" w:space="0" w:color="{PALETTE["navy"]}"/>'
            f'<w:bottom w:val="single" w:sz="10" w:space="0" w:color="{PALETTE["blue"]}"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{PALETTE["border"]}"/>'
            f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{PALETTE["border"]}"/>'
            f'<w:left w:val="none"/><w:right w:val="none"/></w:tblBorders></w:tblPr>'
            f'<w:tblGrid>{grid}</w:tblGrid>{"".join(trs)}</w:tbl><w:p><w:pPr><w:spacing w:after="65"/></w:pPr></w:p>'
        )

    def add_image(self, img_path, caption="", width_inches=6.2):
        with Image.open(img_path) as im:
            px_w, px_h = im.size
        with open(img_path, "rb") as f:
            data = f.read()
        idx = len(self.images) + 1
        rid = f"rIdImg{idx}"
        fname = f"media/image{idx}.png"
        w_emu = int(width_inches * 914400)
        h_emu = int(w_emu * (px_h / px_w))
        self.images.append((rid, fname, data, w_emu, h_emu))

        self.elements.append(
            f'<w:p><w:pPr><w:jc w:val="center"/><w:keepNext/><w:spacing w:before="55" w:after="30"/></w:pPr>'
            f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{w_emu}" cy="{h_emu}"/>'
            f'<wp:docPr id="{idx}" name="Figure{idx}"/>'
            f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:nvPicPr><pic:cNvPr id="{idx}" name="Figure{idx}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{w_emu}" cy="{h_emu}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            f'</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
        )
        if caption:
            self.elements.append(
                f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="75"/></w:pPr>'
                f'<w:r><w:rPr><w:i/><w:color w:val="{PALETTE["gray"]}"/><w:sz w:val="16.5"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(caption)}</w:t></w:r></w:p>'
            )

    def add_cover_block(self, lines):
        for txt, sz_pt, b, col, sa in lines:
            sz = str(int(sz_pt * 2))
            b_xml = "<w:b/>" if b else ""
            self.elements.append(
                f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="{sa}"/></w:pPr>'
                f'<w:r><w:rPr>{b_xml}<w:color w:val="{col}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(txt)}</w:t></w:r></w:p>'
            )

    def add_cover_hero(self, institution, course, tag, title, subtitle):
        """Bloc titre de page de garde avec barre bicolore Navy/Teal."""
        self.elements.append(
            f'<w:tbl><w:tblPr><w:tblW w:w="{TOTAL_W}" w:type="dxa"/>'
            f'<w:tblBorders>'
            f'<w:top w:val="single" w:sz="24" w:space="0" w:color="{PALETTE["navy"]}"/>'
            f'<w:bottom w:val="single" w:sz="14" w:space="0" w:color="{PALETTE["teal"]}"/>'
            f'<w:left w:val="none"/><w:right w:val="none"/></w:tblBorders></w:tblPr>'
            f'<w:tr><w:tc><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="{PALETTE["surface"]}"/>'
            f'<w:tcMar><w:top w:w="130" w:type="dxa"/><w:bottom w:w="130" w:type="dxa"/><w:left w:w="150" w:type="dxa"/><w:right w:w="150" w:type="dxa"/></w:tcMar></w:tcPr>'
            f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="40"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="{PALETTE["gray"]}"/><w:sz w:val="17"/></w:rPr><w:t>{escape(institution)}</w:t></w:r></w:p>'
            f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="80"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="{PALETTE["blue"]}"/><w:sz w:val="20"/></w:rPr><w:t>{escape(course)}</w:t></w:r></w:p>'
            f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="70"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="{PALETTE["orange"]}"/><w:sz w:val="20"/></w:rPr><w:t>{escape(tag)}</w:t></w:r></w:p>'
            f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="70"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="{PALETTE["navy"]}"/><w:sz w:val="36"/><w:szCs w:val="36"/></w:rPr><w:t>{escape(title)}</w:t></w:r></w:p>'
            f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="0"/></w:pPr><w:r><w:rPr><w:color w:val="{PALETTE["teal"]}"/><w:sz w:val="21"/></w:rPr><w:t>{escape(subtitle)}</w:t></w:r></w:p>'
            f'</w:tc></w:tr></w:tbl><w:p><w:pPr><w:spacing w:after="90"/></w:pPr></w:p>'
        )

    def save(self, out_path):
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        rels_extra = "".join(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{fname}"/>'
            for rid, fname, _, _, _ in self.images
        )
        header_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p><w:pPr><w:jc w:val="right"/><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="2" w:color="{PALETTE["blue"]}"/></w:pBdr></w:pPr>
  <w:r><w:rPr><w:color w:val="{PALETTE["gray"]}"/><w:sz w:val="15"/></w:rPr><w:t>{escape(self.header_text)}</w:t></w:r></w:p>
</w:hdr>"""
        footer_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p><w:pPr><w:jc w:val="between"/><w:pBdr><w:top w:val="single" w:sz="6" w:space="2" w:color="{PALETTE["border"]}"/></w:pBdr></w:pPr>
  <w:r><w:rPr><w:color w:val="{PALETTE["gray"]}"/><w:sz w:val="15"/></w:rPr><w:t xml:space="preserve">{escape(self.footer_text)}   |   Page </w:t></w:r>
  <w:fldSimple w:instr="PAGE"/>
  <w:r><w:rPr><w:color w:val="{PALETTE["gray"]}"/><w:sz w:val="15"/></w:rPr><w:t xml:space="preserve"> / </w:t></w:r>
  <w:fldSimple w:instr="NUMPAGES"/>
  </w:p>
</w:ftr>"""
        doc_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
            xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">
  <w:body>
    {"".join(self.elements)}
    <w:sectPr>
      <w:headerReference w:type="default" r:id="rIdHdr"/>
      <w:footerReference w:type="default" r:id="rIdFtr"/>
      <w:titlePg/>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1020" w:right="1080" w:bottom="1020" w:left="1080" w:header="520" w:footer="520"/>
    </w:sectPr>
  </w:body>
</w:document>"""
        styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="DejaVu Sans" w:hAnsi="DejaVu Sans" w:cs="DejaVu Sans"/><w:sz w:val="20"/></w:rPr></w:rPrDefault></w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
</w:styles>"""
        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
</Types>""")
            zf.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
            zf.writestr("word/_rels/document.xml.rels", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rIdSty" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rIdHdr" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>
  <Relationship Id="rIdFtr" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
  {rels_extra}
</Relationships>""")
            zf.writestr("word/document.xml", doc_xml)
            zf.writestr("word/styles.xml", styles_xml)
            zf.writestr("word/header1.xml", header_xml)
            zf.writestr("word/footer1.xml", footer_xml)
            for _, fname, data, _, _ in self.images:
                zf.writestr(f"word/{fname}", data)
        print(f"DOCX Thème Clair Exécutif généré -> {out_path}")
