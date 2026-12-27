"""Build the CFO memo and final report PDFs. Run: python -m reports.build_pdf"""
import html
import re
from pathlib import Path

import matplotlib
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle)

from analysis.decision import cities

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/arpit-k16/zippto-night-owl"
LIVE = "https://zippto-night-owl-q54b.onrender.com"
NAVY = colors.HexColor("#112844")
WIDTH = A4[0] - 36 * mm

fonts = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
for name, file in [("Body", "DejaVuSans"), ("Bold", "DejaVuSans-Bold"),
                   ("Italic", "DejaVuSans-Oblique"), ("BoldItalic", "DejaVuSans-BoldOblique")]:
    pdfmetrics.registerFont(TTFont(name, str(fonts / f"{file}.ttf")))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Bold", italic="Italic",
                              boldItalic="BoldItalic")


def styles(size):
    base = dict(fontName="Body", fontSize=size, leading=size * 1.36, spaceAfter=4)
    return {
        "p": ParagraphStyle("p", **base),
        "li": ParagraphStyle("li", **base, leftIndent=10, bulletIndent=0),
        "cell": ParagraphStyle("cell", fontName="Body", fontSize=size - 2, leading=(size - 2) * 1.25),
        "h1": ParagraphStyle("h1", fontName="Bold", fontSize=size + 6, leading=(size + 6) * 1.25,
                             textColor=NAVY, spaceAfter=6),
        "h2": ParagraphStyle("h2", fontName="Bold", fontSize=size + 2, leading=(size + 2) * 1.3,
                             textColor=NAVY, spaceBefore=6, spaceAfter=4, keepWithNext=1),
        "h3": ParagraphStyle("h3", fontName="Bold", fontSize=size, leading=size * 1.3,
                             textColor=NAVY, spaceBefore=4, spaceAfter=3, keepWithNext=1),
    }


def inline(text, source):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`(.+?)`", r"\1", text)

    def link(match):
        url = match[2]
        if not url.startswith("http"):
            url = f"{REPO}/blob/main/" + str((source.parent / url).resolve().relative_to(ROOT))
        return f'<a href="{url}" color="#1f5bb5">{match[1]}</a>'

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, text)


def table(rows, style, source=ROOT / "x"):
    columns = len(rows[0])
    size = style["cell"].fontSize
    plain = [[re.sub(r"\*\*|`|\]\([^)]*\)|\[", "", c) for c in r] for r in rows]
    # No column may be narrower than its longest word.
    need = [max(pdfmetrics.stringWidth(w, "Bold", size) for r in plain for w in r[i].split() or [""])
            + 13 for i in range(columns)]
    want = [max(need[i], min(max(pdfmetrics.stringWidth(r[i], "Body", size) for r in plain) + 13,
                             WIDTH * .5)) for i in range(columns)]
    spare = WIDTH - sum(need)
    extra = sum(w - n for w, n in zip(want, need)) or 1
    widths = [n + spare * (w - n) / extra for n, w in zip(need, want)]
    data = [[Paragraph(inline(c, source), style["cell"]) for c in r] for r in rows]
    result = Table(data, colWidths=widths, repeatRows=1)
    result.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef5")),
        ("LINEBELOW", (0, 0), (-1, -1), .4, colors.HexColor("#c5d0dc")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return result


def markdown(path, style, demote=False):
    """Convert the small Markdown subset used by this repository."""
    story, rows = [], []
    for line in path.read_text(encoding="utf-8").splitlines() + [""]:
        line = line.rstrip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                rows.append(cells)
            continue
        if rows:
            story += [table(rows, style, path), Spacer(1, 6)]
            rows = []
        image = re.fullmatch(r"!\[.*?\]\((.+?)\)", line)
        if not line:
            continue
        if image:
            file = str(path.parent / image[1])
            w, h = ImageReader(file).getSize()
            story.append(Image(file, width=WIDTH * .88, height=WIDTH * .88 * h / w))
        elif line.startswith("#"):
            level = len(line) - len(line.lstrip("#")) + demote
            story.append(Paragraph(inline(line.lstrip("# "), path), style[f"h{min(level, 3)}"]))
        elif line.startswith("- "):
            story.append(Paragraph(inline(line[2:], path), style["li"], bulletText="•"))
        elif line.startswith("**") and line.count(" · ") and ":**" in line:
            story.append(Paragraph(inline(line, path), style["p"]))
        else:
            story.append(Paragraph(inline(line, path), style["p"]))
    return story


def answers(style):
    text = (ROOT / "ANSWERS.md").read_text(encoding="utf-8")
    rows = [["#", "Question", "Answer"]]
    for num, question, answer in re.findall(r"<tr><td>(\d+)</td><td>(.*?)</td><td>(.*?)</td>", text):
        rows.append([num, html.unescape(question), answer.replace("<br>", "; ")])
    if len(rows) != 13:
        raise ValueError("Expected 12 answers")
    result = table(rows, style)
    result._argW = [WIDTH * .06, WIDTH * .40, WIDTH * .54]
    return result


def city_table(style):
    rows = [["City", "Stores", "Orders per store-night", "Break-even today",
             "8-week result today (₹)", "At standard fee (₹)"]]
    for city, v in cities().items():
        rows.append([city, str(v["stores"]), f"{v['orders_per_store_night']:.1f}",
                     f"{v['break_even_today']:.1f}", f"{v['today']:,.0f}",
                     f"{v['standard_fee']:,.0f}"])
    return table(rows, style)


def footer(canvas, doc):
    canvas.setFont("Body", 7)
    canvas.setFillColor(colors.HexColor("#536478"))
    canvas.drawString(18 * mm, 10 * mm, "Zippto Night Owl")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")


def save(path, story, title):
    SimpleDocTemplate(str(path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                      topMargin=15 * mm, bottomMargin=16 * mm, title=title,
                      author="Arpit").build(story, onFirstPage=footer, onLaterPages=footer)


def main():
    memo_path = ROOT / "docs" / "CFO_memo.md"
    save(ROOT / "reports" / "CFO_memo.pdf", markdown(memo_path, styles(9.6)),
         "Zippto CFO memo: night delivery")

    s = styles(9.5)
    story = [
        # Page 1 is the CFO memo exactly as in CFO_memo.pdf.
        *markdown(memo_path, styles(9.6)),
        PageBreak(),
        Paragraph("Zippto Night Owl: final report", s["h1"]),
        Paragraph("Arpit · 27 December 2026 · Data: 28 September to 22 November 2026, IST", s["p"]),
        Paragraph(f'Live dashboard: <a href="{LIVE}" color="#1f5bb5">{LIVE}</a><br/>'
                  f'Code and SQL: <a href="{REPO}" color="#1f5bb5">{REPO}</a>', s["p"]),
        Paragraph("The 12 questions", s["h2"]), answers(s),
        Spacer(1, 8), Paragraph("City economics, night only", s["h2"]), city_table(s),
        Paragraph("Break-even is orders per store-night at today’s fee mix. The standard-fee column "
                  "applies control-group behaviour to all assigned customers.", s["p"]),
        Paragraph("Data cleaning and counting rules", s["h2"]),
        *[Paragraph(t, s["li"], bulletText="•") for t in [
            "340,249 raw rows. 102,224 UTC timestamps converted to IST; 102,359 city labels "
            "corrected from store ID.",
            "3,702 duplicate copies removed, then 900 test events and 8,661 cancellations. "
            "10,005 refunds linked to their original delivery.",
            "316,981 delivered orders across 16 weeks; 173,726 since launch (29,343 night).",
            "Contribution = 22% × (GMV − discount) + delivery fee − rider − ₹7 packaging − "
            "₹2,300 per enabled store-night.",
        ]],
        PageBreak(),
        *markdown(ROOT / "reports" / "experiment_results.md", s),
        PageBreak(),
        *markdown(ROOT / "reports" / "forecast_results.md", s),
        PageBreak(),
        *markdown(ROOT / "AI_JUDGMENT.md", s),
    ]
    save(ROOT / "reports" / "Zippto_Night_Owl_Final_Report.pdf", story,
         "Zippto Night Owl: final report")


if __name__ == "__main__":
    main()
