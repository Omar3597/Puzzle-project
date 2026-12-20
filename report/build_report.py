# report/build_report.py - builds REPORT.docx (the printed deliverable) from REPORT.md.
# Run from anywhere: python report/build_report.py
#
# 1. Copies the result tables from report/results/ into REPORT.md (between the
#    <!-- results: NAME --> and <!-- end results --> markers), so no number is typed by hand.
# 2. Writes the cover page, then turns REPORT.md into the body of the Word file.
#
# Supported Markdown: headings (#, ##, ###), paragraphs, **bold**, `inline code`, bullet lists,
# tables, ``` code blocks and images. The first # heading is the title: it goes on the cover only.
import csv
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

REPORT_DIR = Path(__file__).resolve().parent
SOURCE = REPORT_DIR / "REPORT.md"
OUTPUT = REPORT_DIR / "REPORT.docx"
RESULTS_DIR = REPORT_DIR / "results"

FONT = "Calibri"
ARABIC_FONT = "Arial"          # complex-script font for the Arabic names
CODE_FONT = "Consolas"
BODY_SIZE = Pt(11)
TABLE_SIZE = Pt(9.5)
CODE_SIZE = Pt(10)
CAPTION_SIZE = Pt(9.5)
MARGIN = Cm(2.54)
TEXT_WIDTH = Inches(6.27)      # A4 width (8.27 in) minus two 1-inch margins
CHAR_WIDTH_INCHES = 0.068     # average Calibri character at the table font size
CELL_PADDING_INCHES = 0.15    # left + right cell margins
CODE_CHAR_RATIO = 1.3         # a Consolas character is about this much wider
HEADER_SHADING = "D9D9D9"      # light grey: still visible in black-and-white print
CODE_SHADING = "F2F2F2"
HEADING_COLOR = RGBColor(0x1F, 0x3A, 0x5F)

COVER = {
    "university": "October 6 University",
    "faculty": "Faculty of Information Systems and Computer Science",
    "course": "Artificial Intelligence - Practical Project",
    "title": "N-Puzzle AI Solver",
    "year": "Academic Year 2026/2027",
    "members": [
        ("1", "عمر مصباح احمد متولي الجوهري", "CS", "24003289"),
        ("2", "عبدالرحمن صابر فتوح عطيه ديده", "CS", "24003409"),
    ],
}

warnings = []


def warn(message):
    warnings.append(message)
    print("WARNING:", message)


# ---------- step 1: copy the result tables into REPORT.md ----------

def boards_table():
    """The start board of every benchmark case, read from results.csv."""
    seen = {}
    with open(RESULTS_DIR / "results.csv", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            seen.setdefault(row["board"], row["start_state"])
    lines = ["| Board | Start state (row by row, 0 = blank) |", "|---|---|"]
    lines += [f"| {board} | `{state}` |" for board, state in seen.items()]
    return "\n".join(lines) + "\n"


def result_block(name):
    if name == "boards":
        return boards_table()
    return (RESULTS_DIR / name).read_text(encoding="utf-8")


def sync_results(text):
    pattern = re.compile(r"(<!-- results: (\S+) -->\n)(.*?)(<!-- end results -->)", re.S)
    return pattern.sub(lambda m: m.group(1) + result_block(m.group(2)) + m.group(4), text)


# ---------- step 2: read the Markdown into blocks ----------

def parse_markdown(text):
    """Return a list of (kind, data) blocks."""
    blocks, lines, index = [], text.splitlines(), 0
    while index < len(lines):
        line = lines[index]
        if not line.strip() or line.startswith("<!--"):
            index += 1
        elif line.startswith("```"):
            end = lines.index("```", index + 1)
            blocks.append(("code", lines[index + 1:end]))
            index = end + 1
        elif line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            blocks.append((f"h{level}", line[level:].strip()))
            index += 1
        elif line.startswith("!["):
            match = re.match(r"!\[(.*)\]\((.*)\)", line)
            blocks.append(("image", (match.group(1), match.group(2))))
            index += 1
        elif line.startswith("|"):
            rows = []
            while index < len(lines) and lines[index].startswith("|"):
                if not re.match(r"^\|[-| :]+\|$", lines[index]):
                    rows.append([cell.strip() for cell in lines[index].strip("|").split(" | ")])
                index += 1
            blocks.append(("table", rows))
        elif line.startswith("- "):
            items = []
            while index < len(lines) and lines[index].startswith("- "):
                items.append(lines[index][2:])
                index += 1
            blocks.append(("bullets", items))
        else:
            paragraph = []
            while index < len(lines) and lines[index].strip() and not lines[index].startswith(("|", "- ", "#", "```", "![", "<!--")):
                paragraph.append(lines[index])
                index += 1
            blocks.append(("paragraph", " ".join(paragraph)))
    return blocks


# ---------- small Word helpers ----------

def set_cell_shading(cell, color):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:color"), "auto")
    shading.set(qn("w:fill"), color)
    cell._tc.get_or_add_tcPr().append(shading)


def set_paragraph_shading(paragraph, color):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:color"), "auto")
    shading.set(qn("w:fill"), color)
    paragraph._p.get_or_add_pPr().append(shading)


def set_row_cant_split(row, repeat_header=False):
    properties = row._tr.get_or_add_trPr()
    properties.append(OxmlElement("w:cantSplit"))
    if repeat_header:
        properties.append(OxmlElement("w:tblHeader"))


def add_inline(paragraph, text, size=None, bold=False):
    """Add text with **bold**, `code` and \\* escapes as separate runs."""
    for part in re.split(r"(\*\*.+?\*\*|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            add_inline(paragraph, part[2:-2], size, bold=True)
            continue
        is_code = part.startswith("`") and part.endswith("`")
        run = paragraph.add_run(part[1:-1] if is_code else part.replace("\\*", "*"))
        run.bold = bold or None
        if is_code:
            run.font.name = CODE_FONT
            run.font.size = Pt(size.pt - 1) if size else Pt(BODY_SIZE.pt - 1)
        elif size:
            run.font.size = size


def add_page_number_field(paragraph):
    run = paragraph.add_run()
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            element = OxmlElement("w:fldChar")
            element.set(qn("w:fldCharType"), kind)
        else:
            element = OxmlElement("w:instrText")
            element.set(qn("xml:space"), "preserve")
            element.text = text
        run._r.append(element)


def plain(text):
    """Cell text as it will be printed (no Markdown marks)."""
    return text.replace("**", "").replace("`", "").replace("\\*", "*")


def column_widths(rows):
    """Column widths the way an auto-sized table chooses them.

    Every column gets at least its longest word (so no word is broken). If the
    longest cells fit side by side, columns are as wide as their longest cell;
    otherwise the space left over is shared by how much wider each column wants to be.
    Lengths are in characters, then scaled to the text width.
    """
    columns = range(len(rows[0]))
    texts = [[plain(row[col]) for row in rows] for col in columns]
    # Code is set in Consolas, which is wider than Calibri.
    code = [any("`" in row[col] for row in rows) for col in columns]
    scale = [CODE_CHAR_RATIO if is_code else 1 for is_code in code]
    shortest = [(max(len(word) for text in column for word in text.split() or [""]) + 1) * factor
                for column, factor in zip(texts, scale)]
    longest = [(max(len(text) for text in column) + 1) * factor
               for column, factor in zip(texts, scale)]
    capacity = (TEXT_WIDTH.inches - CELL_PADDING_INCHES * len(rows[0])) / CHAR_WIDTH_INCHES
    if sum(longest) <= capacity:
        wanted = longest
    else:
        spare = max(capacity - sum(shortest), 0)
        extra = [high - low for low, high in zip(shortest, longest)]
        wanted = [low + spare * more / (sum(extra) or 1) for low, more in zip(shortest, extra)]
    return [int(TEXT_WIDTH * share / sum(wanted)) for share in wanted]


def add_spacer(document):
    """A small gap after a table or code block (a full empty line wastes space)."""
    spacer = document.add_paragraph()
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = 1.0
    spacer.add_run().font.size = Pt(4)


# ---------- the document ----------

def setup_styles(document):
    normal = document.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = BODY_SIZE
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.08
    for name, size, before in (("Heading 1", 14, 14), ("Heading 2", 12, 8)):
        style = document.styles[name]
        style.font.name = FONT
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = HEADING_COLOR
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.keep_with_next = True
        # Built-in headings point at the theme font; name the font directly instead.
        fonts = style.element.rPr.rFonts
        for attribute in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            fonts.attrib.pop(qn(attribute), None)
        fonts.set(qn("w:ascii"), FONT)
        fonts.set(qn("w:hAnsi"), FONT)


def add_cover(document):
    def line(text, size, bold=False, before=0, after=6):
        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_before = Pt(before)
        paragraph.paragraph_format.space_after = Pt(after)
        run = paragraph.add_run(text)
        run.font.size = Pt(size)
        run.bold = bold
        return paragraph

    line(COVER["university"], 22, bold=True, before=36)
    line(COVER["faculty"], 16, bold=True)
    line(COVER["course"], 12)
    line(COVER["title"], 34, bold=True, before=120, after=0)
    line("Team Members", 12, bold=True, before=120)
    add_members_table(document)
    line(COVER["year"], 12, before=90)


def add_members_table(document):
    header = ("No.", "Name", "Department", "ID")
    widths = [Inches(0.6), Inches(3.4), Inches(1.2), Inches(1.2)]
    table = document.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    rows = [header] + COVER["members"]
    for row_index, values in enumerate(rows):
        cells = table.rows[0].cells if row_index == 0 else table.add_row().cells
        for col, (cell, value) in enumerate(zip(cells, values)):
            cell.width = widths[col]
            paragraph = cell.paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.space_after = Pt(2)
            run = paragraph.add_run(value)
            run.bold = row_index == 0
            if row_index > 0 and col == 1:
                make_arabic(paragraph, run)


def make_arabic(paragraph, run):
    """Right-to-left run with an Arabic-capable font, so Word keeps the letters in order."""
    paragraph._p.get_or_add_pPr().append(OxmlElement("w:bidi"))
    properties = run._r.get_or_add_rPr()
    fonts = properties.get_or_add_rFonts()
    fonts.set(qn("w:cs"), ARABIC_FONT)
    properties.append(OxmlElement("w:rtl"))
    size = OxmlElement("w:szCs")
    size.set(qn("w:val"), "24")  # 12 pt, in half-points
    properties.append(size)


def start_body_section(document):
    """New page, page numbers in the footer starting from 1. The cover has no footer."""
    section = document.add_section(WD_SECTION.NEW_PAGE)
    section.footer.is_linked_to_previous = False
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number_field(footer)
    numbering = OxmlElement("w:pgNumType")
    numbering.set(qn("w:start"), "1")
    section._sectPr.append(numbering)


def add_table(document, rows):
    table = document.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = column_widths(rows)
    for col, width in enumerate(widths):
        table.columns[col].width = width
    for row_index, values in enumerate(rows):
        row = table.rows[row_index]
        set_row_cant_split(row, repeat_header=row_index == 0)
        for col, value in enumerate(values):
            cell = row.cells[col]
            cell.width = widths[col]
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            # Keep a table on one page: every row stays with the next one.
            paragraph.paragraph_format.keep_with_next = row_index < len(rows) - 1
            add_inline(paragraph, value, TABLE_SIZE, bold=row_index == 0)
            if row_index == 0:
                set_cell_shading(cell, HEADER_SHADING)
    add_spacer(document)


def add_code(document, lines):
    for position, text in enumerate(lines):
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.left_indent = Cm(0.5)
        paragraph.paragraph_format.keep_with_next = position < len(lines) - 1
        set_paragraph_shading(paragraph, CODE_SHADING)
        run = paragraph.add_run(text if text else " ")
        run.font.name = CODE_FONT
        run.font.size = CODE_SIZE
    add_spacer(document)


def add_image(document, caption, relative_path):
    path = REPORT_DIR / relative_path
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.keep_with_next = True  # the caption stays under the picture
    if path.exists():
        width = TEXT_WIDTH if "screenshots" in relative_path else Inches(5.6)
        paragraph.add_run().add_picture(str(path), width=width)
    else:
        warn(f"missing image {relative_path}: a placeholder was put in the report")
        run = paragraph.add_run(f"[Screenshot {path.name} missing]")
        run.bold = True
        run.font.size = Pt(16)
    caption_paragraph = document.add_paragraph()
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_inline(caption_paragraph, caption, CAPTION_SIZE)
    for run in caption_paragraph.runs:
        run.italic = True


def add_body(document, blocks):
    title_seen = False
    for position, (kind, data) in enumerate(blocks):
        next_kind = blocks[position + 1][0] if position + 1 < len(blocks) else None
        if kind == "h1" and not title_seen:
            title_seen = True  # the title is on the cover
        elif kind in ("h2", "h3"):
            document.add_heading(data, level=1 if kind == "h2" else 2)
        elif kind == "paragraph":
            paragraph = document.add_paragraph()
            add_inline(paragraph, data)
            # A sentence that introduces a table, a list or code stays with it. Pictures have
            # their own caption, so the text before one may stay on the previous page.
            paragraph.paragraph_format.keep_with_next = next_kind in ("table", "bullets", "code")
        elif kind == "bullets":
            for item_index, item in enumerate(data):
                paragraph = document.add_paragraph(style="List Bullet")
                last = item_index == len(data) - 1
                paragraph.paragraph_format.space_after = Pt(6 if last else 2)
                paragraph.paragraph_format.keep_with_next = not last
                add_inline(paragraph, item)
        elif kind == "table":
            add_table(document, data)
        elif kind == "code":
            add_code(document, data)
        elif kind == "image":
            add_image(document, *data)
        else:
            warn(f"unsupported block {kind!r}")


def main():
    text = SOURCE.read_text(encoding="utf-8")
    synced = sync_results(text)
    if synced != text:
        SOURCE.write_text(synced, encoding="utf-8", newline="\n")
        print("REPORT.md: result tables updated from report/results/")

    document = Document()
    section = document.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)  # A4
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(section, side, MARGIN)
    setup_styles(document)
    add_cover(document)
    start_body_section(document)
    add_body(document, parse_markdown(synced))
    document.save(OUTPUT)
    print(f"Wrote {OUTPUT}")
    if warnings:
        print(f"{len(warnings)} warning(s): fix them before handing in the report.")
        sys.exit(1)


if __name__ == "__main__":
    main()
