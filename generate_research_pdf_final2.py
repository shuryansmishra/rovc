import os, re
from fpdf import FPDF

workspace = '/Users/shuryansmishra/Desktop/rovc1'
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

# keep only ASCII characters; replace others with a space
def sanitize(text):
    # replace known punctuation with ASCII equivalents first
    trans = {
        '—': '-', '–': '-', '‑': '-', '‘': "'", '’': "'", '“': '"', '”': '"',
        '×': 'x', '·': '-', 'µ': 'u', '…': '...'
    }
    for k, v in trans.items():
        text = text.replace(k, v)
    # remove any non-ASCII characters
    text = ''.join(ch if ord(ch) < 128 else ' ' for ch in text)
    # collapse multiple spaces
    text = re.sub(r'\s+', ' ', text).strip()
    # break very long words (>70 chars)
    def split_long(match):
        w = match.group(0)
        parts = [w[i:i+70] for i in range(0, len(w), 70)]
        return ' '.join(parts)
    text = re.sub(r'\S{70,}', split_long, text)
    return text

class PDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 12)
        self.cell(0, 10, sanitize('DTU ROVC 2026 - Research Overview'), ln=1, align='C')
        self.ln(5)
    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', align='C')

def add_paragraph(pdf, text):
    pdf.set_font('Helvetica', '', 10)
    pdf.multi_cell(0, 5, sanitize(text))
    pdf.ln(2)

pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.add_page()

# Content sections (concise)
abstract = (
    "This document provides a concise research style overview of the DTU ROVC 2026 autonomous 6 DoF Remotely Operated Underwater Vehicle. "
    "It summarises the problem definition, scientific foundations, novel contributions, control allocation, Gazebo ROS2 simulation, Monte Carlo verification, "
    "bill of materials, and 75 day development timeline."
)
add_paragraph(pdf, abstract)

problem = (
    "The vehicle must complete three pool tasks: (1) pass a 1.0 m submerged gate with <= 22.5 cm lateral error, "
    "(2) locate and touch a coloured balloon in unlit water, and (3) traverse a three‑section maze with no more than two contacts. "
    "Mass limit is 35 kg (bonus if < 20 kg) and envelope 70x55x35 cm."
)
add_paragraph(pdf, problem)

foundations = (
    "* Hydrostatic buoyancy: neutral buoyancy at 14 kg mass, displaced volume 14 L. "
    "* Metacentric stability: BG = 40 mm gives restoring torque 5.49 sin(theta) N·m. "
    "* Structural stress: acrylic hull hoop stress 0.256 MPa (SF > 270); buckling safety factor 15. "
    "* Drag & added mass: effective drag area 0.050 m^2 -> 6.25 N at 0.5 m/s; added mass ~2 kg per axis."
)
add_paragraph(pdf, foundations)

contributions = (
    "* Dead‑Man buoyant ascent release – instant surface rise on power loss. "
    "* Online Moore‑Penrose pseudo‑inverse control allocation – maintains 50% surge after a thruster loss. "
    "* In‑frame sea‑thru calibration chip – real‑time water attenuation compensation. "
    "* Calculated neutral‑tether beads – limit catenary sag to < 0.2 m. "
    "* Modular avionics skid with forced convection – reduces internal temperature from 54 C to 36 C."
)
add_paragraph(pdf, contributions)

simulation = (
    "Gazebo world and ROS 2 architecture files are drafts. The repository does not include the claimed autonomy nodes, "
    "a complete ROS package, or an end-to-end camera detector."
)
add_paragraph(pdf, simulation)

monte = (
    "Historical draft percentages are unverified: no reproducible seed, raw trial dataset, or run manifest is included. "
    "Do not present the earlier 10,000-run figures as validated results."
)
add_paragraph(pdf, monte)

cost = (
    "BOM approx Rs 1.08 Lakhs (~ $1.18k) plus 15% contingency, total Rs 1.24 Lakhs. "
    "75‑day schedule spans IDEATE, SCREEN, BUILD, VALIDATE, TEST phases."
)
add_paragraph(pdf, cost)

# Insert images, one per page
for img_name in images:
    img_path = os.path.join(image_dir, img_name)
    if os.path.isfile(img_path):
        pdf.add_page()
        w = pdf.w - 2 * pdf.l_margin
        pdf.image(img_path, x=pdf.l_margin, w=w)
        pdf.ln(5)

pdf.output(output_pdf)
print('PDF generated at', output_pdf)

