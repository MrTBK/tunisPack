#!/usr/bin/env python3
"""
Générateur OpenXML (.pptx) 16:9 — THÈME CLAIR STRICT (Light Theme).
Fond #FFFFFF, sections #F8FAFC, bordures #E2E8F0, accents bleu #2563EB / #DBEAFE,
texte #172B4D / #64748B. Aucun fond sombre ou noir.
"""

import os
import zipfile
from PIL import Image
from xml.sax.saxutils import escape

EMU_INCH = 914400
SLIDE_W = int(13.333 * EMU_INCH)
SLIDE_H = int(7.5 * EMU_INCH)


class PptxLightBuilder:
    def __init__(self):
        self.slides = []
        self.media = []

    def _next_media(self, img_path):
        with open(img_path, "rb") as f:
            data = f.read()
        with Image.open(img_path) as im:
            pw, ph = im.size
        idx = len(self.media) + 1
        fname = f"image{idx}.png"
        self.media.append((fname, data))
        return fname, pw, ph

    def _rect(self, sp_id, x, y, w, h, fill_hex, line_hex=None, rounded=True):
        ln = f'<a:ln w="12700"><a:solidFill><a:srgbClr val="{line_hex}"/></a:solidFill></a:ln>' if line_hex else '<a:ln><a:noFill/></a:ln>'
        geom = '<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val 3500"/></a:avLst></a:prstGeom>' if rounded else '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        return (
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sp_id}" name="Rect{sp_id}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{int(x*EMU_INCH)}" y="{int(y*EMU_INCH)}"/><a:ext cx="{int(w*EMU_INCH)}" cy="{int(h*EMU_INCH)}"/></a:xfrm>'
            f'{geom}<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill>{ln}</p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'
        )

    def _textbox(self, sp_id, x, y, w, h, paras, valign="t"):
        p_xml = []
        for text, sz, b, col, al in paras:
            al_attr = f' algn="{al}"' if al else ""
            b_attr = ' b="1"' if b else ""
            p_xml.append(
                f'<a:p><a:pPr{al_attr}><a:spcAft><a:spcPts val="350"/></a:spcAft></a:pPr>'
                f'<a:r><a:rPr lang="fr-FR" sz="{int(sz*100)}"{b_attr}><a:solidFill><a:srgbClr val="{col}"/></a:solidFill>'
                f'<a:latin typeface="Calibri"/></a:rPr><a:t>{escape(str(text))}</a:t></a:r></a:p>'
            )
        return (
            f'<p:sp><p:nvSpPr><p:cNvPr id="{sp_id}" name="Text{sp_id}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{int(x*EMU_INCH)}" y="{int(y*EMU_INCH)}"/><a:ext cx="{int(w*EMU_INCH)}" cy="{int(h*EMU_INCH)}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" anchor="{valign}" lIns="60000" rIns="60000" tIns="40000" bIns="40000"/><a:lstStyle/>{"".join(p_xml)}</p:txBody></p:sp>'
        )

    def _table(self, sp_id, x, y, w, h, headers, rows, font_pt=10.0):
        ncols = len(headers)
        col_w = int(w * EMU_INCH / ncols)
        row_h = int(h * EMU_INCH / (len(rows) + 1))
        grid = "".join(f'<a:gridCol w="{col_w}"/>' for _ in range(ncols))

        def make_cell(txt, bg, fg, bold=False):
            b_attr = ' b="1"' if bold else ""
            return (
                f'<a:tc><a:txBody><a:bodyPr marL="60000" marR="60000" marT="35000" marB="35000" anchor="ctr"/>'
                f'<a:lstStyle/><a:p><a:r><a:rPr lang="fr-FR" sz="{int(font_pt*100)}"{b_attr}>'
                f'<a:solidFill><a:srgbClr val="{fg}"/></a:solidFill><a:latin typeface="Calibri"/></a:rPr>'
                f'<a:t>{escape(str(txt))}</a:t></a:r></a:p></a:txBody>'
                f'<a:tcPr><a:solidFill><a:srgbClr val="{bg}"/></a:solidFill>'
                f'<a:lnL w="6350"><a:solidFill><a:srgbClr val="E2E8F0"/></a:solidFill></a:lnL>'
                f'<a:lnR w="6350"><a:solidFill><a:srgbClr val="E2E8F0"/></a:solidFill></a:lnR>'
                f'<a:lnT w="6350"><a:solidFill><a:srgbClr val="E2E8F0"/></a:solidFill></a:lnT>'
                f'<a:lnB w="6350"><a:solidFill><a:srgbClr val="CBD5E1"/></a:solidFill></a:lnB></a:tcPr></a:tc>'
            )

        trs = [f'<a:tr h="{row_h}">' + "".join(make_cell(hd, "DBEAFE", "172B4D", True) for hd in headers) + "</a:tr>"]
        for r_i, row in enumerate(rows):
            bg = "F8FAFC" if r_i % 2 == 1 else "FFFFFF"
            trs.append(f'<a:tr h="{row_h}">' + "".join(make_cell(val, bg, "172B4D", False) for val in row) + "</a:tr>")

        return (
            f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="{sp_id}" name="Tbl{sp_id}"/>'
            f'<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{int(x*EMU_INCH)}" y="{int(y*EMU_INCH)}"/><a:ext cx="{int(w*EMU_INCH)}" cy="{int(h*EMU_INCH)}"/></p:xfrm>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl><a:tblPr firstRow="1" bandRow="1"/><a:tblGrid>{grid}</a:tblGrid>{"".join(trs)}</a:tbl>'
            f'</a:graphicData></a:graphic></p:graphicFrame>'
        )

    def add_slide(self, title, subtitle="", blocks=None, table=None, images=None, notes="", is_cover=False, footer="ESEN Manouba · TunisPack Industries · Cas fictif (données simulées 2025)"):
        shapes = []
        rels = []
        sp_id = 2

        if is_cover:
            shapes.append(self._rect(sp_id, 0, 0, 13.333, 7.5, "FFFFFF", None, False)); sp_id += 1
            shapes.append(self._rect(sp_id, 0, 0, 13.333, 0.12, "2563EB", None, False)); sp_id += 1
            shapes.append(self._rect(sp_id, 0.65, 0.55, 0.08, 2.2, "2563EB", None, False)); sp_id += 1
            shapes.append(self._textbox(sp_id, 0.9, 0.55, 11.7, 1.8, [
                (title, 31, True, "172B4D", "l"),
                (subtitle, 15, False, "2563EB", "l")
            ]))
            sp_id += 1
        else:
            shapes.append(self._rect(sp_id, 0, 0, 13.333, 7.5, "FFFFFF", None, False)); sp_id += 1
            shapes.append(self._rect(sp_id, 0, 0, 13.333, 0.08, "2563EB", None, False)); sp_id += 1
            shapes.append(self._rect(sp_id, 0, 0.08, 13.333, 0.96, "F8FAFC", "E2E8F0", False)); sp_id += 1
            shapes.append(self._textbox(sp_id, 0.5, 0.14, 10.1, 0.85, [
                (title, 20.5, True, "172B4D", "l"),
                (subtitle, 11, False, "64748B", "l")
            ]))
            sp_id += 1
            shapes.append(self._rect(sp_id, 10.65, 0.30, 2.25, 0.38, "FEF3C7", "FCD34D")); sp_id += 1
            shapes.append(self._textbox(sp_id, 10.65, 0.31, 2.25, 0.36, [("CAS FICTIF · SIMULÉ 2025", 9.5, True, "92400E", "ctr")], "ctr")); sp_id += 1

        if blocks:
            for bx, by, bw, bh, bg, paras in blocks:
                if bg:
                    shapes.append(self._rect(sp_id, bx, by, bw, bh, bg, "E2E8F0")); sp_id += 1
                shapes.append(self._textbox(sp_id, bx + 0.12, by + 0.07, bw - 0.24, bh - 0.14, paras)); sp_id += 1

        if table:
            tx, ty, tw, th, headers, rows, fpt = table
            shapes.append(self._table(sp_id, tx, ty, tw, th, headers, rows, fpt)); sp_id += 1

        if images:
            for ix, iy, max_w, max_h, img_path in images:
                fname, pw, ph = self._next_media(img_path)
                rid = f"rIdImg{len(rels)+1}"
                rels.append((rid, f"../media/{fname}"))
                ratio = min((max_w * EMU_INCH) / pw, (max_h * EMU_INCH) / ph)
                ew, eh = int(pw * ratio), int(ph * ratio)
                shapes.append(
                    f'<p:pic><p:nvPicPr><p:cNvPr id="{sp_id}" name="Pic{sp_id}"/><p:cNvPicPr/><p:nvPr/></p:nvPicPr>'
                    f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
                    f'<p:spPr><a:xfrm><a:off x="{int(ix*EMU_INCH)}" y="{int(iy*EMU_INCH)}"/><a:ext cx="{ew}" cy="{eh}"/></a:xfrm>'
                    f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
                )
                sp_id += 1

        if not is_cover:
            slide_num = len(self.slides) + 1
            shapes.append(self._rect(sp_id, 0.5, 7.04, 12.33, 0.02, "E2E8F0", None, False)); sp_id += 1
            shapes.append(self._textbox(sp_id, 0.5, 7.08, 12.33, 0.34, [(f"{footer}   |   Diapositive {slide_num} / 15", 9.5, False, "64748B", "r")]))

        self.slides.append((shapes, rels, notes))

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
            for i, (shapes, rels, notes) in enumerate(self.slides, start=1):
                ct_overrides.append(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>')
                ct_overrides.append(f'<Override PartName="/ppt/notesSlides/notesSlide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/>')
                pres_rels.append(f'<Relationship Id="rIdS{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>')
                sld_ids.append(f'<p:sldId id="{255+i}" r:id="rIdS{i}"/>')

                s_rels = [
                    '<Relationship Id="rIdL1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>',
                    f'<Relationship Id="rIdN1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="../notesSlides/notesSlide{i}.xml"/>',
                ]
                for rid, target in rels:
                    s_rels.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{target}"/>')

                slide_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:spTree>
    <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
    <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
    {"".join(shapes)}
  </p:spTree></p:cSld>
</p:sld>"""
                zf.writestr(f"ppt/slides/slide{i}.xml", slide_xml)
                zf.writestr(f"ppt/slides/_rels/slide{i}.xml.rels", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{"".join(s_rels)}</Relationships>')
                notes_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:notes xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>
    <p:sp><p:nvSpPr><p:cNvPr id="2" name="Notes"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>
    <p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:t>{escape(notes)}</a:t></a:r></a:p></p:txBody></p:sp>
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
            zf.writestr("ppt/slideMasters/slideMaster1.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></p:bgPr></p:bg><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/><p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rIdL1"/></p:sldLayoutIdLst></p:sldMaster>')
            zf.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdL1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/><Relationship Id="rIdT1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/></Relationships>')
            zf.writestr("ppt/slideLayouts/slideLayout1.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank"><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld></p:sldLayout>')
            zf.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdM1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/></Relationships>')
            zf.writestr("ppt/theme/theme1.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="TunisPackLight"><a:themeElements><a:clrScheme name="Light"><a:dk1><a:srgbClr val="172B4D"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1><a:dk2><a:srgbClr val="64748B"/></a:dk2><a:lt2><a:srgbClr val="F8FAFC"/></a:lt2><a:accent1><a:srgbClr val="2563EB"/></a:accent1><a:accent2><a:srgbClr val="60A5FA"/></a:accent2><a:accent3><a:srgbClr val="16A34A"/></a:accent3><a:accent4><a:srgbClr val="D97706"/></a:accent4><a:accent5><a:srgbClr val="DC2626"/></a:accent5><a:accent6><a:srgbClr val="DBEAFE"/></a:accent6><a:hlink><a:srgbClr val="2563EB"/></a:hlink><a:folHlink><a:srgbClr val="172B4D"/></a:folHlink></a:clrScheme><a:fontScheme name="Calibri"><a:majorFont><a:latin typeface="Calibri"/></a:majorFont><a:minorFont><a:latin typeface="Calibri"/></a:minorFont></a:fontScheme><a:fmtScheme name="Basic"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>')
        print(f"PPTX Light-Theme généré -> {out_path}")
