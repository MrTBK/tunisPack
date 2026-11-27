#!/usr/bin/env python3
"""
Générateur OpenXML (.docx) propre sans dépendance externe.
Supporte : page de garde, titres H1/H2/H3, paragraphes, listes, encadrés,
tableaux stylés, images PNG dimensionnées, sauts de page, en-têtes/pieds de page avec pagination.
"""

import os
import zipfile
from PIL import Image
from xml.sax.saxutils import escape


class DocxBuilder:
    def __init__(self, header_text="", footer_text=""):
        self.elements = []
        self.images = []  # list of (rid, filename_in_zip, bytes, w_emu, h_emu)
        self.header_text = header_text
        self.footer_text = footer_text

    def add_page_break(self):
        self.elements.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    def add_heading(self, text, level=1):
        sizes = {1: "32", 2: "24", 3: "20"}  # half-points (16pt, 12pt, 10pt)
        colors = {1: "1E3A5F", 2: "1D4ED8", 3: "0F172A"}
        space_b = {1: "240", 2: "180", 3: "120"}
        space_a = {1: "100", 2: "80", 3: "60"}
        sz = sizes.get(level, "22")
        col = colors.get(level, "1E3A5F")
        border = ""
        if level == 1:
            border = '<w:pBdr><w:bottom w:val="single" w:sz="8" w:space="4" w:color="1E3A5F"/></w:pBdr>'
        self.elements.append(
            f'<w:p><w:pPr><w:keepNext/>{border}<w:spacing w:before="{space_b[level]}" w:after="{space_a[level]}"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:color w:val="{col}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
        )

    def add_paragraph(self, text, bold_prefix="", italic=False, align="both", size_pt=10.5, color="1E293B", space_after=100):
        sz = str(int(size_pt * 2))
        jc = f'<w:jc w:val="{align}"/>' if align else ""
        r_prefix = ""
        if bold_prefix:
            r_prefix = (
                f'<w:r><w:rPr><w:b/><w:color w:val="{color}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(bold_prefix)}</w:t></w:r>'
            )
        it_xml = "<w:i/>" if italic else ""
        self.elements.append(
            f'<w:p><w:pPr>{jc}<w:spacing w:after="{space_after}" w:line="264" w:lineRule="auto"/></w:pPr>'
            f'{r_prefix}'
            f'<w:r><w:rPr>{it_xml}<w:color w:val="{color}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
        )

    def add_bullet(self, bold_prefix, text, size_pt=10.0):
        sz = str(int(size_pt * 2))
        r_pref = ""
        if bold_prefix:
            r_pref = f'<w:r><w:rPr><w:b/><w:color w:val="0F172A"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr><w:t xml:space="preserve">{escape(bold_prefix)}</w:t></w:r>'
        self.elements.append(
            f'<w:p><w:pPr><w:ind w:left="360" w:hanging="180"/><w:spacing w:after="60" w:line="252" w:lineRule="auto"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:color w:val="2563EB"/><w:sz w:val="{sz}"/></w:rPr><w:t xml:space="preserve">•  </w:t></w:r>'
            f'{r_pref}'
            f'<w:r><w:rPr><w:color w:val="1E293B"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
        )

    def add_callout(self, title, body, bg="EFF6FF", border_col="2563EB"):
        self.elements.append(
            f'<w:tbl><w:tblPr><w:tblW w:w="9360" w:type="dxa"/>'
            f'<w:tblBorders><w:left w:val="single" w:sz="24" w:space="0" w:color="{border_col}"/>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            f'<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/></w:tblBorders></w:tblPr>'
            f'<w:tr><w:tc><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="{bg}"/>'
            f'<w:tcMar><w:top w:w="100" w:type="dxa"/><w:bottom w:w="100" w:type="dxa"/><w:left w:w="160" w:type="dxa"/><w:right w:w="140" w:type="dxa"/></w:tcMar></w:tcPr>'
            f'<w:p><w:pPr><w:spacing w:after="40"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="1E3A5F"/><w:sz w:val="20"/></w:rPr><w:t>{escape(title)}</w:t></w:r></w:p>'
            f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr><w:r><w:rPr><w:color w:val="1E293B"/><w:sz w:val="19"/></w:rPr><w:t xml:space="preserve">{escape(body)}</w:t></w:r></w:p>'
            f'</w:tc></w:tr></w:tbl><w:p><w:pPr><w:spacing w:after="80"/></w:pPr></w:p>'
        )

    def add_table(self, headers, rows, col_widths_dxa=None, font_size_pt=8.5):
        ncols = len(headers)
        if not col_widths_dxa:
            w = int(9360 / ncols)
            col_widths_dxa = [w] * ncols
        sz = str(int(font_size_pt * 2))

        grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_widths_dxa)
        trs = []
        # Header
        h_cells = []
        for idx, h in enumerate(headers):
            h_cells.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{col_widths_dxa[idx]}" w:type="dxa"/>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="1E3A5F"/>'
                f'<w:tcMar><w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tcMar></w:tcPr>'
                f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="FFFFFF"/><w:sz w:val="{sz}"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(str(h))}</w:t></w:r></w:p></w:tc>'
            )
        trs.append(f'<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>{"".join(h_cells)}</w:tr>')

        for r_idx, row in enumerate(rows):
            fill = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
            cells = []
            for c_idx, val in enumerate(row):
                cells.append(
                    f'<w:tc><w:tcPr><w:tcW w:w="{col_widths_dxa[c_idx]}" w:type="dxa"/>'
                    f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>'
                    f'<w:tcMar><w:top w:w="55" w:type="dxa"/><w:bottom w:w="55" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tcMar></w:tcPr>'
                    f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr><w:r><w:rPr><w:color w:val="1E293B"/><w:sz w:val="{sz}"/></w:rPr>'
                    f'<w:t xml:space="preserve">{escape(str(val))}</w:t></w:r></w:p></w:tc>'
                )
            trs.append(f'<w:tr><w:trPr><w:cantSplit/></w:trPr>{"".join(cells)}</w:tr>')

        self.elements.append(
            f'<w:tbl><w:tblPr><w:tblW w:w="9360" w:type="dxa"/>'
            f'<w:tblBorders>'
            f'<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f'<w:left w:val="none"/><w:right w:val="none"/></w:tblBorders></w:tblPr>'
            f'<w:tblGrid>{grid}</w:tblGrid>{"".join(trs)}</w:tbl><w:p><w:pPr><w:spacing w:after="80"/></w:pPr></w:p>'
        )

    def add_image(self, img_path, caption="", width_inches=6.3):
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
            f'<w:p><w:pPr><w:jc w:val="center"/><w:keepNext/><w:spacing w:before="80" w:after="40"/></w:pPr>'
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
                f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="100"/></w:pPr>'
                f'<w:r><w:rPr><w:i/><w:color w:val="475569"/><w:sz w:val="17"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(caption)}</w:t></w:r></w:p>'
            )

    def add_cover_block(self, lines):
        """lines: list of (text, size_pt, bold, color, space_after)"""
        for txt, sz_pt, b, col, sa in lines:
            sz = str(int(sz_pt * 2))
            b_xml = "<w:b/>" if b else ""
            self.elements.append(
                f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="{sa}"/></w:pPr>'
                f'<w:r><w:rPr>{b_xml}<w:color w:val="{col}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(txt)}</w:t></w:r></w:p>'
            )

    def save(self, out_path):
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        rels_extra = "".join(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{fname}"/>'
            for rid, fname, _, _, _ in self.images
        )

        header_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p><w:pPr><w:jc w:val="right"/><w:pBdr><w:bottom w:val="single" w:sz="4" w:space="2" w:color="CBD5E1"/></w:pBdr></w:pPr>
  <w:r><w:rPr><w:color w:val="64748B"/><w:sz w:val="16"/></w:rPr><w:t>{escape(self.header_text)}</w:t></w:r></w:p>
</w:hdr>"""

        footer_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p><w:pPr><w:jc w:val="between"/><w:pBdr><w:top w:val="single" w:sz="4" w:space="2" w:color="CBD5E1"/></w:pBdr></w:pPr>
  <w:r><w:rPr><w:color w:val="64748B"/><w:sz w:val="16"/></w:rPr><w:t xml:space="preserve">{escape(self.footer_text)}   |   Page </w:t></w:r>
  <w:fldSimple w:instr="PAGE"/>
  <w:r><w:rPr><w:color w:val="64748B"/><w:sz w:val="16"/></w:rPr><w:t xml:space="preserve"> / </w:t></w:r>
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
      <w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080" w:header="560" w:footer="560"/>
    </w:sectPr>
  </w:body>
</w:document>"""

        styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="21"/></w:rPr></w:rPrDefault></w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
</w:styles>"""

        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
</Types>""")
            zf.writestr("_rels/.rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>""")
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
        print(f"DOCX généré -> {out_path}")
