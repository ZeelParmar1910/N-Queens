"""
Generate a PDF with all figures and captions for the N-Queens report.
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Image, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
import os

# figures and their captions
figures = [
    ("boards.png",
     "Figure 1: The 10-Queens problem — (1) an empty 10×10 board, "
     "(2) an incorrect setup with diagonal collisions highlighted in red, "
     "(3) a valid arrangement free of conflicts. "
     "(Self-generated using Python and Matplotlib.)"),

    ("workflow.png",
     "Figure 2: General outline of solving the N-Queens problem with DFS, "
     "Hill Climbing, Simulated Annealing, and Genetic Algorithm. "
     "(Self-generated using Python and Matplotlib.)"),

    ("runtime_comparison.png",
     "Figure 3: Runtime comparison of all four algorithms for N = 10 to 100 "
     "on a logarithmic scale. DFS times out (3600s) for N ≥ 50. "
     "(Self-generated using Python and Matplotlib.)"),

    ("sa_scalability.png",
     "Figure 4: Simulated annealing runtime across all board sizes (N = 10 to 500), "
     "showing near-linear growth well below the 3600-second timeout. "
     "(Self-generated using Python and Matplotlib.)"),

    ("memory_comparison.png",
     "Figure 5: Peak memory consumption (KB) by algorithm and board size. "
     "Usage is essentially uniform at approximately 23 KB across all methods. "
     "(Self-generated using Python and Matplotlib.)"),
]

def main():
    output_path = "all_figures.pdf"
    doc = SimpleDocTemplate(output_path, pagesize=A4,
                            topMargin=1.5*cm, bottomMargin=1.5*cm,
                            leftMargin=2*cm, rightMargin=2*cm)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title2', parent=styles['Title'], fontSize=16)
    caption_style = ParagraphStyle('Caption', parent=styles['Normal'],
                                   fontSize=10, alignment=TA_CENTER,
                                   spaceAfter=12, spaceBefore=6)
    author_style = ParagraphStyle('Author', parent=styles['Normal'],
                                   fontSize=11, alignment=TA_CENTER)

    page_width = A4[0] - 4*cm  # usable width

    elements = []

    # title page info
    elements.append(Paragraph("N-Queens Report — All Figures", title_style))
    elements.append(Spacer(1, 0.5*cm))
    elements.append(Paragraph("Zeel Dharmendrakumar Parmar", author_style))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph("I Hub Minds (Machine Intelligence and Data Science)", author_style))
    elements.append(Paragraph("Univ. of Europe for Applied Sciences, Potsdam", author_style))
    elements.append(Spacer(1, 1*cm))

    for filename, caption in figures:
        if not os.path.exists(filename):
            print(f"WARNING: {filename} not found, skipping.")
            continue

        # get image dimensions and scale to fit page width
        img = Image(filename)
        iw, ih = img.imageWidth, img.imageHeight
        ratio = ih / iw
        display_width = min(page_width, 6.5*inch)
        display_height = display_width * ratio

        # if image is too tall, scale down
        max_height = 6*inch
        if display_height > max_height:
            display_height = max_height
            display_width = display_height / ratio

        img = Image(filename, width=display_width, height=display_height)
        elements.append(img)
        elements.append(Spacer(1, 0.3*cm))
        elements.append(Paragraph(caption, caption_style))
        elements.append(PageBreak())

    doc.build(elements)
    print(f"Done! PDF saved as: {os.path.abspath(output_path)}")

if __name__ == "__main__":
    main()
