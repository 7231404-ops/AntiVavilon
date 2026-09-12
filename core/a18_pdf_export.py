#!/usr/bin/env python3

from pathlib import Path
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet


BASE_DIR = Path(__file__).resolve().parent.parent


def export_pdf(md_file):

    md_file = Path(md_file)

    pdf_file = (
        md_file.parent /
        (md_file.stem + ".pdf")
    )

    doc = SimpleDocTemplate(
        str(pdf_file)
    )

    styles = getSampleStyleSheet()

    story = []

    text = md_file.read_text(
        encoding="utf-8"
    )

    for line in text.split("\n"):

        story.append(
            Paragraph(
                line.replace("#",""),
                styles["Normal"]
            )
        )

        story.append(
            Spacer(1,6)
        )


    doc.build(story)

    return pdf_file


if __name__ == "__main__":

    latest = (
        BASE_DIR /
        "reports/executive/latest.md"
    )

    print(
        export_pdf(latest)
    )
