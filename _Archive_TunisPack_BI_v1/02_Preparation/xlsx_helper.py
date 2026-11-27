#!/usr/bin/env python3
"""
Générateur léger de classeurs Excel (.xlsx) OpenXML sans dépendance externe.
Gère plusieurs feuilles, en-têtes stylés, largeurs automatiques et figeage de la ligne d'en-tête.
"""

import html
import os
import zipfile
from xml.sax.saxutils import escape


def _col_letter(idx):
    res = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        res = chr(65 + rem) + res
    return res


def _is_number(val):
    if isinstance(val, bool) or val is None:
        return False
    return isinstance(val, (int, float))


def write_xlsx(path, sheets):
    """
    sheets: list of (sheet_name, headers, rows)
    rows: list of lists/tuples aligned with headers
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)

    # Styles XML :
    # 0 = normal text, 1 = header (navy bg, white bold), 2 = normal wrap, 3 = numeric right-aligned
    styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="2">
    <font><sz val="10"/><color rgb="FF1E293B"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
  </fonts>
  <fills count="4">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1E3A5F"/><bgColor indexed="64"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF8FAFC"/><bgColor indexed="64"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFCBD5E1"/></left>
      <right style="thin"><color rgb="FFCBD5E1"/></right>
      <top style="thin"><color rgb="FFCBD5E1"/></top>
      <bottom style="thin"><color rgb="FFCBD5E1"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="4">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="left" vertical="center" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="right" vertical="top"/></xf>
  </cellXfs>
  <cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>"""

    content_types_sheets = []
    workbook_sheets = []
    workbook_rels = []

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for i, (name, headers, rows) in enumerate(sheets, start=1):
            safe_name = name[:31].replace("/", "-").replace("\\", "-").replace("?", "").replace("*", "").replace("[", "").replace("]", "").replace(":", "-")
            content_types_sheets.append(
                f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            )
            workbook_sheets.append(f'<sheet name="{escape(safe_name)}" sheetId="{i}" r:id="rId{i}"/>')
            workbook_rels.append(
                f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
            )

            # Calculate column widths
            col_widths = [max(len(str(h)) + 4, 12) for h in headers]
            for r in rows:
                for c_idx, val in enumerate(r):
                    if c_idx < len(col_widths):
                        line_len = max((len(x) for x in str(val).splitlines()), default=0)
                        col_widths[c_idx] = min(max(col_widths[c_idx], line_len + 3), 52)

            cols_xml = "<cols>" + "".join(
                f'<col min="{c+1}" max="{c+1}" width="{w:.1f}" customWidth="1"/>'
                for c, w in enumerate(col_widths)
            ) + "</cols>"

            rows_xml = []
            # Header row
            h_cells = []
            for c_idx, h in enumerate(headers, start=1):
                ref = f"{_col_letter(c_idx)}1"
                h_cells.append(f'<c r="{ref}" t="inlineStr" s="1"><is><t>{escape(str(h))}</t></is></c>')
            rows_xml.append(f'<row r="1" ht="24" customHeight="1">{"".join(h_cells)}</row>')

            # Data rows
            for r_idx, row in enumerate(rows, start=2):
                cells = []
                alt_style = "2" if r_idx % 2 == 1 else "0"
                for c_idx, val in enumerate(row, start=1):
                    ref = f"{_col_letter(c_idx)}{r_idx}"
                    if val is None:
                        val_str = ""
                        cells.append(f'<c r="{ref}" t="inlineStr" s="{alt_style}"><is><t>{val_str}</t></is></c>')
                    elif _is_number(val):
                        cells.append(f'<c r="{ref}" s="3"><v>{val}</v></c>')
                    else:
                        cells.append(f'<c r="{ref}" t="inlineStr" s="{alt_style}"><is><t xml:space="preserve">{escape(str(val))}</t></is></c>')
                rows_xml.append(f'<row r="{r_idx}">{"".join(cells)}</row>')

            sheet_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetViews><sheetView tabSelected="{1 if i == 1 else 0}" workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>
  <sheetFormatPr defaultRowHeight="16"/>
  {cols_xml}
  <sheetData>{"".join(rows_xml)}</sheetData>
</worksheet>"""
            zf.writestr(f"xl/worksheets/sheet{i}.xml", sheet_xml)

        styles_rel_id = len(sheets) + 1
        workbook_rels.append(
            f'<Relationship Id="rId{styles_rel_id}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        )

        zf.writestr("[Content_Types].xml", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
  {"".join(content_types_sheets)}
</Types>""")

        zf.writestr("_rels/.rels", """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>""")

        zf.writestr("xl/workbook.xml", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>{"".join(workbook_sheets)}</sheets>
</workbook>""")

        zf.writestr("xl/_rels/workbook.xml.rels", f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  {"".join(workbook_rels)}
</Relationships>""")

        zf.writestr("xl/styles.xml", styles_xml)
    print(f"Classeur XLSX écrit -> {path}")
