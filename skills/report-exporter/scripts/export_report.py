import argparse
import os
import sys
import markdown
from bs4 import BeautifulSoup, NavigableString, Tag
from fpdf import FPDF
from fpdf.fonts import FontFace
from fpdf.enums import TableCellFillMode
from docx import Document

# Defaults
DEFAULT_FONT_PATH = "/Library/Fonts/Arial Unicode.ttf"

class ReportPDF(FPDF):
    def header(self):
        # Optional: Add header if needed
        pass

    def footer(self):
        self.set_y(-15)
        self.set_font("CJKFont", size=8)
        self.cell(0, 10, f'Page {self.page_no()}', align='C')

def get_cjk_font_path():
    possible_fonts = [
        "/Library/Fonts/Arial Unicode.ttf",
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
    ]
    for path in possible_fonts:
        if os.path.exists(path):
            return path
    return None

def export_to_markdown(content, output_path):
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Successfully exported to Markdown: {output_path}")

def export_to_docx(content, output_path):
    document = Document()
    lines = content.split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line.startswith('# '):
            document.add_heading(line[2:], level=1)
        elif line.startswith('## '):
            document.add_heading(line[3:], level=2)
        elif line.startswith('### '):
            document.add_heading(line[4:], level=3)
        elif line.startswith('- ') or line.startswith('* '):
            document.add_paragraph(line[2:], style='List Bullet')
        else:
            document.add_paragraph(line)
    document.save(output_path)
    print(f"Successfully exported to DOCX: {output_path}")

def render_table(pdf, table_tag):
    """
    Renders a HTML table tag using fpdf2's table context manager.
    """
    # Extract headers
    headers = []
    thead = table_tag.find('thead')
    if thead:
        th_tags = thead.find_all('th')
        headers = [th.get_text(strip=True) for th in th_tags]
    else:
        # Try finding first row if no thead
        first_tr = table_tag.find('tr')
        if first_tr:
            headers = [td.get_text(strip=True) for td in first_tr.find_all(['th', 'td'])]

    # Extract rows
    rows = []
    tbody = table_tag.find('tbody')
    tr_tags = tbody.find_all('tr') if tbody else table_tag.find_all('tr')
    
    # Skip first row if it was used as header and we didn't have thead
    start_index = 0
    if not thead and rows: # Logic adjustment needed? 
        # Ideally markdown tables have thead. Let's assume standard markdown output.
        pass

    for tr in tr_tags:
        # Check if this tr is the header row we already processed (if no thead)
        # But markdown extensions usually produce thead.
        # Let's just process all tds in tbody/table that are not th
        cells = [td.get_text(strip=True) for td in tr.find_all('td')]
        if cells:
            rows.append(cells)

    if not headers and not rows:
        return

    # Render CSS-like styled table
    pdf.ln(5)
    
    # Calculate column widths (simple auto-distribution or fixed)
    # text_align="LEFT" is default
    with pdf.table(
        headings_style=FontFace(fill_color=(248, 249, 250), emphasis="BOLD", color=(44, 62, 80)),
        line_height=6,
        text_align="LEFT",
        width=190,
        col_widths=None # Auto
    ) as table:
        row = table.row()
        for h in headers:
            row.cell(h)
        
        for r_idx, r_data in enumerate(rows):
            row = table.row()
            # Alternating row colors could be done here if supported by individual cell styles, 
            # but table.row() styles apply to whole row.
            # fpdf2 table doesn't easily support striping per row instance via global setting, 
            # but we can do it manually per row?
            # Actually, let's keep it clean.
            for item in r_data:
                row.cell(item)
    
    pdf.ln(5)

def export_to_pdf(content, output_path):
    pdf = ReportPDF()
    pdf.add_page()
    
    # Font setup
    font_path = get_cjk_font_path()
    if font_path:
        # Add font. 'fname' is required.
        # Check if unic or regular is needed.
        try:
            pdf.add_font(fname=font_path, family="CJKFont")
            pdf.set_font("CJKFont", size=10)
            print(f"Using regular font: {font_path}")
            
            # Map bold/italic
            # Note: Mapping same file to B/I/BI allows using them without crashing, 
            # even if they won't visually be bold/italic (better than error).
            pdf.add_font(fname=font_path, family="CJKFont", style="B")
            pdf.add_font(fname=font_path, family="CJKFont", style="I")
            pdf.add_font(fname=font_path, family="CJKFont", style="BI")
            
        except Exception as e:
            print(f"Font loading error: {e}")
            pdf.set_font("Helvetica", size=10)
    else:
        pdf.set_font("Helvetica", size=10)
        print("Warning: No CJK font found.")

    # Convert MD to HTML
    html_content = markdown.markdown(content, extensions=['tables', 'fenced_code'])
    soup = BeautifulSoup(html_content, 'html.parser')

    # Iterate top-level elements
    for element in soup.contents:
        if isinstance(element, NavigableString):
            text = str(element).strip()
            if text:
                pdf.write(5, text)
                pdf.ln()
            continue
            
        if not output_name(element): # NavigableString doesn't have name
             continue

        tag_name = element.name
        
        if tag_name == 'h1':
            pdf.ln(10)
            pdf.set_font("CJKFont", style='B', size=18)
            pdf.set_text_color(44, 62, 80) # Dark Blue
            pdf.cell(0, 10, element.get_text().strip(), new_x="LMARGIN", new_y="NEXT", border='B')
            pdf.ln(5)
            pdf.set_text_color(0, 0, 0) # Reset
            pdf.set_font("CJKFont", size=10)
            
        elif tag_name == 'h2':
            pdf.ln(8)
            pdf.set_font("CJKFont", style='B', size=14)
            pdf.set_text_color(41, 128, 185) # Blue
            pdf.cell(0, 8, element.get_text().strip(), new_x="LMARGIN", new_y="NEXT", border='B')
            pdf.ln(3)
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("CJKFont", size=10)

        elif tag_name == 'h3':
            pdf.ln(5)
            pdf.set_font("CJKFont", style='B', size=12)
            pdf.set_text_color(22, 160, 133) # Teal
            pdf.cell(0, 8, element.get_text().strip(), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
            pdf.set_text_color(0, 0, 0)
            pdf.set_font("CJKFont", size=10)

        elif tag_name == 'table':
            render_table(pdf, element)

        elif tag_name in ['p', 'ul', 'ol', 'blockquote', 'pre']:
            # Fallback to write_html for complex nested text content
            # element.decode_contents() gives the inner HTML
            # We wrap it in the tag to keep the context for write_html default handling
            # But write_html expects full string.
            # NOTE: write_html in chunks might be tricky with cursors.
            # But it's better than manual parsing.
            try:
                # Basic write_html for paragraphs and lists
                # fpdf2 write_html can handle basic tags
                pdf.write_html(str(element)) 
                pdf.ln(2)
            except Exception as e:
                print(f"Error rendering tag {tag_name}: {e}")
                # Fallback text
                pdf.multi_cell(0, 5, element.get_text())
                pdf.ln()
        
        else:
             # Default
             if element.get_text().strip():
                pdf.write_html(str(element))
                pdf.ln()

    pdf.output(output_path)
    print(f"Successfully exported to PDF: {output_path}")

def output_name(element):
    return getattr(element, 'name', None)

def main():
    parser = argparse.ArgumentParser(description="Export report to various formats.")
    parser.add_argument("input_content", help="The text content of the report or path to a file")
    parser.add_argument("output_format", choices=["pdf", "docx", "md"], help="Output format")
    parser.add_argument("output_path", help="Path to save the output file")

    args = parser.parse_args()

    content = ""
    if os.path.exists(args.input_content):
        with open(args.input_content, 'r', encoding='utf-8') as f:
            content = f.read()
    else:
        content = args.input_content

    output_dir = os.path.dirname(args.output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)

    if args.output_format == "md":
        export_to_markdown(content, args.output_path)
    elif args.output_format == "docx":
        export_to_docx(content, args.output_path)
    elif args.output_format == "pdf":
        export_to_pdf(content, args.output_path)

if __name__ == "__main__":
    main()
