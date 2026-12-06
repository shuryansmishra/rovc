import os
from fpdf import FPDF

workspace = '/Users/shuryansmishra/Desktop/rovc1'
md_path = os.path.join(workspace, 'docs', 'DTU_ROVC_2026_Technical_Paper.md')
output_pdf = os.path.join(workspace, 'DTU_ROVC_2026_Research_Overview.pdf')
image_dir = os.path.join(workspace, 'output')
images = [
    'diagram_conceptual_architecture.png',
    'diagram_working_principle.png',
    'diagram_75day_gantt.png',
    'diagram_trl_roadmap.png',
    'monte_carlo_distribution.png',
    'gate_trajectories.png',
    'chart_cost_benefit.png',
    'dtu_rovc_photorealistic.png',
    'cad_assembly_exploded.png',
]

# Simple sanitisation: replace fancy punctuation, drop LaTeX math parts
TRANS = {
    '—': '-', '–': '-', '‑': '-', '‘': "'", '’': "'", '“': '"', '”': '"',
    '×': 'x', '·': '-', 'µ': 'u', '…': '...'
}

def sanitize(text):
    for k, v in TRANS.items():
        text = text.replace(k, v)
    return text.encode('latin-1', 'ignore').decode('latin-1')

class PDF(FPDF):
    def header(self):
        title = 'DTU ROVC 2026 - Research Overview'
        self.set_font('Helvetica', 'B', 12)
        self.cell(0, 10, sanitize(title), ln=1, align='C')
        self.ln(5)
    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', align='C')

def add_markdown(pdf, path):
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    for raw in lines:
        line = sanitize(raw.rstrip('\n'))
        # Skip tables and LaTeX math (lines containing $)
        if line.startswith('|') or line.startswith('---') or '$' in line:
            continue
        if line.startswith('# '):
            pdf.set_font('Helvetica', 'B', 16)
            pdf.ln(5)
            pdf.multi_cell(0, 8, line[2:])
        elif line.startswith('## '):
            pdf.set_font('Helvetica', 'B', 14)
            pdf.ln(4)
            pdf.multi_cell(0, 7, line[3:])
        elif line.startswith('### '):
            pdf.set_font('Helvetica', 'B', 12)
            pdf.ln(3)
            pdf.multi_cell(0, 6, line[4:])
        elif line.strip() == '':
            pdf.ln(2)
        else:
            pdf.set_font('Helvetica', '', 10)
            # wrap long lines at spaces
            words = line.split(' ')
            current = ''
            for w in words:
                if len(current) + len(w) + 1 > 180:
                    pdf.multi_cell(0, 5, current)
                    current = w
                else:
                    current = (current + ' ' + w).strip()
            if current:
                pdf.multi_cell(0, 5, current)

pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.add_page()
add_markdown(pdf, md_path)

for img_name in images:
    img_path = os.path.join(image_dir, img_name)
    if os.path.isfile(img_path):
        pdf.add_page()
        page_w = pdf.w - 2 * pdf.l_margin
        pdf.image(img_path, x=pdf.l_margin, w=page_w)
        pdf.ln(5)

pdf.output(output_pdf)
print('PDF generated at', output_pdf)

