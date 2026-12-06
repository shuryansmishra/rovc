#!/usr/bin/env python3
"""
Creates a shareable PDF document and packages the complete DTU ROVC 2026 Submission Archive.
Generates:
1. DTU_ROVC_2026_Executive_Summary.pdf (via ReportLab)
2. DTU_ROVC_2026_Complete_Submission_Package.zip (all CAD, PPTX, PDF, simulation & data)
"""

import os
import zipfile
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

BASE_DIR = "/Users/shuryansmishra/Desktop/rovc1"
PDF_OUT = os.path.join(BASE_DIR, "DTU_ROVC_2026_Executive_Summary.pdf")
ZIP_OUT = os.path.join(BASE_DIR, "DTU_ROVC_2026_Complete_Submission_Package.zip")
IMG_DIR = os.path.join(BASE_DIR, "output")

def build_pdf():
    print(f"Building PDF: {PDF_OUT}")
    doc = SimpleDocTemplate(
        PDF_OUT,
        pagesize=letter,
        rightMargin=40, leftMargin=40, topMargin=36, bottomMargin=36
    )
    styles = getSampleStyleSheet()

    # Custom Palette
    c_navy = colors.HexColor("#0f172a")
    c_teal = colors.HexColor("#0e7490")
    c_text = colors.HexColor("#1e293b")
    c_muted = colors.HexColor("#64748b")
    c_bg_light = colors.HexColor("#f8fafc")
    c_accent = colors.HexColor("#0284c7")

    # Custom Typography
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=c_navy,
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=c_muted,
        spaceAfter=12
    )
    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=c_teal,
        spaceBefore=10,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=c_text,
        spaceAfter=6
    )
    bullet_style = ParagraphStyle(
        'Bullet',
        parent=body_style,
        leftIndent=14,
        bulletIndent=4,
        spaceAfter=4
    )
    table_cell_style = ParagraphStyle(
        'Cell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=c_text
    )
    table_cell_bold = ParagraphStyle(
        'CellBold',
        parent=table_cell_style,
        fontName='Helvetica-Bold',
        textColor=c_navy
    )
    table_hdr_style = ParagraphStyle(
        'HeaderCell',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        leading=11,
        textColor=colors.white,
        alignment=1 # Center
    )

    story = []

    # Title Banner
    story.append(Paragraph("DTU ROVC 2026 — Comprehensive Round 1 Technical Plan", title_style))
    story.append(Paragraph(
        "<b>Project Identifier:</b> NAT-001 · <b>Challenge Owner:</b> Delhi Technological University (DTU) · SEWA FIRST 2026<br/>"
        "<b>Category:</b> Undergraduate & Industry · <b>Target Mass:</b> 14.0 kg (Bonus Tier &lt; 20 kg) · <b>Envelope:</b> 70 &times; 55 &times; 35 cm",
        subtitle_style
    ))
    story.append(Spacer(1, 4))

    # Executive Summary Table (Key KPIs)
    kpi_data = [
        [
            Paragraph("<b>DRY MASS</b><br/><font size='12' color='#0284c7'><b>14.0 kg</b></font><br/>&lt; 20 kg Bonus Tier", table_cell_style),
            Paragraph("<b>ENVELOPE</b><br/><font size='12' color='#0284c7'><b>70&times;55&times;35 cm</b></font><br/>Compliant (&lt;75&times;65&times;60)", table_cell_style),
            Paragraph("<b>METACENTRIC BG</b><br/><font size='12' color='#0284c7'><b>+40 mm</b></font><br/>5.49 N&middot;m Restoring", table_cell_style),
            Paragraph("<b>GATE RESULTS</b><br/><font size='12' color='#b45309'><b>Not verified</b></font><br/>No reproducible run dataset", table_cell_style),
            Paragraph("<b>TOTAL BOM COST</b><br/><font size='12' color='#10b981'><b>&#8377;98,000</b></font><br/>78% Commercial Saving", table_cell_style)
        ]
    ]
    kpi_table = Table(kpi_data, colWidths=[106, 106, 106, 106, 106])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), c_bg_light),
        ('BOX', (0, 0), (-1, -1), 1.5, c_teal),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 10))

    # Section 1: Problem Definition
    story.append(Paragraph("1. Problem Definition & Mission Scope", h1_style))
    story.append(Paragraph(
        "The objective is to design, construct, and pilot an agile, tethered 6-DoF underwater robot (ROV) inside a "
        "20 m &times; 10 m swimming pool (depth 0.6 m to 1.8 m) to accomplish three critical underwater competition tasks:",
        body_style
    ))
    story.append(Paragraph("&bull; <b>Task 1 (Submerged Gate Navigation):</b> Transit through a 1.0 m submerged gate at 1.2 m depth with zero frame contact (|lateral error| &le; 17.5 cm).", bullet_style))
    story.append(Paragraph("&bull; <b>Task 2 (Autonomous Target Touch):</b> Detect, track, and physically touch a designated coloured balloon in an unlit pool (0 lux) within 180 seconds using onboard optical vision and lighting.", bullet_style))
    story.append(Paragraph("&bull; <b>Task 3 (Submerged Maze Traversal):</b> Navigate through a 3-section underwater obstacle course featuring 1.5 m high walls with &le; 2 incidental contacts without tether snagging.", bullet_style))

    # Section 2: Core Innovations
    story.append(Paragraph("2. Five Original Indigenous Innovations", h1_style))
    innovations = [
        ("Dead-Man Buoyant Ascent Release", "A 12V keel electromagnet holds a 250 g lead ballast weight. Total power loss or E-stop trip de-energizes the magnet, shedding ballast to yield +2.45 N positive buoyant ascent without diver intervention."),
        ("Pseudo-inverse allocation concept", "The Python mixer can omit a thruster when its index is supplied by the caller. Automatic fault detection and hardware thrust guarantees are not implemented."),
        ("In-Frame Sea-Thru Optical Chip", "A permanently mounted reference reflectance chip on the camera bezel measures real-time water absorption, inverting the Beer-Lambert model to restore red contrast in murky/unlit water."),
        ("Neutral-Buoyancy Tether Beads", "Closed-cell EVA beads spaced every 85 cm along the 50 m tether balance the -0.048 N/m cable weight to within &plusmn;0.005 N/m, eliminating floor drag and corner snagging in 1.5 m maze corridors."),
        ("Modular Forced-Convection Skid", "Slide-out aluminum electronics tray with thermal conduction gap pads to the wet hull wall paired with a miniature fan, reducing internal sealed-hull temperatures from 54&deg;C to 36&deg;C.")
    ]
    for title, desc in innovations:
        story.append(Paragraph(f"&bull; <b>{title}:</b> {desc}", bullet_style))

    story.append(Spacer(1, 8))

    # Section 3: Monte Carlo Statistical Proof Table
    story.append(Paragraph("3. Historical Monte Carlo Draft Claims (Unverified)", h1_style))
    story.append(Paragraph(
        "The figures below are retained from an earlier draft. No reproducible seed, raw trial data, or run record is present. "
        "Do not present these percentages as verified simulation or hardware results.", body_style
    ))
    mc_headers = [Paragraph("<b>Scenario</b>", table_hdr_style), Paragraph("<b>Sim Runs</b>", table_hdr_style), Paragraph("<b>Mean Error</b>", table_hdr_style), Paragraph("<b>Std Dev (&sigma;)</b>", table_hdr_style), Paragraph("<b>Pass Rate</b>", table_hdr_style)]
    mc_rows = [
        mc_headers,
        [Paragraph("1. Nominal (All 6 Thrusters)", table_cell_bold), Paragraph("Draft", table_cell_style), Paragraph("+0.01 cm", table_cell_style), Paragraph("0.37 cm", table_cell_style), Paragraph("Unverified", table_cell_bold)],
        [Paragraph("2. Horizontal H1 Lost", table_cell_bold), Paragraph("Draft", table_cell_style), Paragraph("-0.81 cm", table_cell_style), Paragraph("0.73 cm", table_cell_style), Paragraph("Unverified", table_cell_bold)],
        [Paragraph("3. Vertical V1 Lost", table_cell_bold), Paragraph("Draft", table_cell_style), Paragraph("-0.00 cm", table_cell_style), Paragraph("0.37 cm", table_cell_style), Paragraph("Unverified", table_cell_bold)],
        [Paragraph("4. Strong Cross-Current (0.2 m/s)", table_cell_bold), Paragraph("Draft", table_cell_style), Paragraph("+16.31 cm", table_cell_style), Paragraph("0.33 cm", table_cell_style), Paragraph("Unverified", table_cell_bold)],
        [Paragraph("5. H1 Lost + 0.2 m/s Current", table_cell_bold), Paragraph("Draft", table_cell_style), Paragraph("+17.50 cm", table_cell_style), Paragraph("0.65 cm", table_cell_style), Paragraph("Unverified", table_cell_bold)],
        [Paragraph("<b>OVERALL</b>", table_hdr_style), Paragraph("<b>Not recorded</b>", table_hdr_style), Paragraph("<b>No raw data</b>", table_hdr_style), Paragraph("<b>Draft</b>", table_hdr_style), Paragraph("<b>Unverified</b>", table_hdr_style)]
    ]
    mc_table = Table(mc_rows, colWidths=[180, 70, 95, 95, 90])
    mc_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_navy),
        ('BACKGROUND', (0, -1), (-1, -1), c_teal),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, c_bg_light]),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(mc_table)

    story.append(PageBreak())

    # Page 2: Visual Evidence & Photographs
    story.append(Paragraph("4. Physical Renders, Architecture & Evidence Assets", h1_style))
    story.append(Paragraph(
        "The proposed design is illustrated through 3D CAD modeling and photorealistic rendering. These visuals and simplified simulations "
        "are not physical validation. Key project artifacts include:",
        body_style
    ))

    # Add images side-by-side or stacked
    img_render = os.path.join(IMG_DIR, "dtu_rovc_photorealistic.png")
    img_exploded = os.path.join(IMG_DIR, "cad_assembly_exploded.png")
    if os.path.exists(img_render) and os.path.exists(img_exploded):
        img_table_data = [
            [
                Image(img_render, width=250, height=155),
                Image(img_exploded, width=250, height=155)
            ],
            [
                Paragraph("<b>Figure 1:</b> 4K Photorealistic Underwater Render (EEVEE GPU)", table_cell_bold),
                Paragraph("<b>Figure 2:</b> Exploded 3D CAD Assembly (FreeCAD / OpenSCAD)", table_cell_bold)
            ]
        ]
        t_img = Table(img_table_data, colWidths=[265, 265])
        t_img.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(t_img)

    story.append(Spacer(1, 8))

    # Add Simulation Charts
    img_mc = os.path.join(IMG_DIR, "monte_carlo_distribution.png")
    img_cost = os.path.join(IMG_DIR, "chart_cost_benefit.png")
    if os.path.exists(img_mc) and os.path.exists(img_cost):
        chart_data = [
            [
                Image(img_mc, width=250, height=155),
                Image(img_cost, width=250, height=155)
            ],
            [
                Paragraph("<b>Figure 3:</b> Historical Monte Carlo Draft Plot (Unverified)", table_cell_bold),
                Paragraph("<b>Figure 4:</b> BOM Distribution Donut & Market Savings Bar", table_cell_bold)
            ]
        ]
        t_chart = Table(chart_data, colWidths=[265, 265])
        t_chart.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        story.append(t_chart)

    story.append(Spacer(1, 8))

    # Section 5: BOM Budget Summary
    story.append(Paragraph("5. Bill of Materials (BOM) & Budget Summary", h1_style))
    bom_data = [
        [Paragraph("<b>Subsystem</b>", table_hdr_style), Paragraph("<b>Key Components</b>", table_hdr_style), Paragraph("<b>Cost (&#8377;)</b>", table_hdr_style), Paragraph("<b>Cost ($)</b>", table_hdr_style)],
        [Paragraph("Propulsion & ESCs", table_cell_bold), Paragraph("6x BLDC 2212 thrusters + 3D Kort ducts + 6x 30A ESCs", table_cell_style), Paragraph("&#8377;32,000", table_cell_style), Paragraph("$385", table_cell_style)],
        [Paragraph("Pressure Hull & Frame", table_cell_bold), Paragraph("Cast acrylic tube (&Oslash;150mm), CNC 6061 endcaps, 8mm HDPE frame", table_cell_style), Paragraph("&#8377;18,500", table_cell_style), Paragraph("$220", table_cell_style)],
        [Paragraph("Sensors & Compute", table_cell_bold), Paragraph("Raspberry Pi 5, Sony IMX327 camera, MS5837 depth, 9-DoF IMU", table_cell_style), Paragraph("&#8377;21,500", table_cell_style), Paragraph("$260", table_cell_style)],
        [Paragraph("Tether & Surface", table_cell_bold), Paragraph("50m flexible cable, 60x EVA neutral float beads, 48V power supply", table_cell_style), Paragraph("&#8377;14,000", table_cell_style), Paragraph("$170", table_cell_style)],
        [Paragraph("Power, Failsafe & HW", table_cell_bold), Paragraph("12V ballast electromagnet, DC-DC bucks, fuses, E-stop, SS316 hardware", table_cell_style), Paragraph("&#8377;12,000", table_cell_style), Paragraph("$145", table_cell_style)],
        [Paragraph("<b>TOTAL READY VEHICLE</b>", table_hdr_style), Paragraph("<b>14.0 kg Dry Mass (&lt; 20 kg Bonus Tier Compliant)</b>", table_hdr_style), Paragraph("<b>&#8377;98,000</b>", table_hdr_style), Paragraph("<b>~$1,180</b>", table_hdr_style)]
    ]
    t_bom = Table(bom_data, colWidths=[130, 240, 80, 80])
    t_bom.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), c_navy),
        ('BACKGROUND', (0, -1), (-1, -1), c_teal),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, c_bg_light]),
        ('ALIGN', (2, 0), (-1, -1), 'CENTER'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(t_bom)

    doc.build(story)
    print(f"Successfully generated PDF: {PDF_OUT}")

def build_zip():
    print(f"Creating submission zip: {ZIP_OUT}")
    files_to_zip = [
        # Presentations and Reports
        (os.path.join(BASE_DIR, "DTU_SEVA_FIRST_2026_ROVC_Presentation.pptx"), "DTU_SEVA_FIRST_2026_ROVC_Presentation.pptx"),
        (PDF_OUT, "DTU_ROVC_2026_Executive_Summary.pdf"),
        (os.path.join(BASE_DIR, "docs", "DTU_ROVC_2026_Technical_Paper.md"), "docs/DTU_ROVC_2026_Technical_Paper.md"),
        (os.path.join(BASE_DIR, "docs", "CLASS_GUIDE_AND_PROJECT_AUDIT.md"), "docs/CLASS_GUIDE_AND_PROJECT_AUDIT.md"),
        (os.path.join(BASE_DIR, "README.md"), "README.md"),
        
        # CAD models
        (os.path.join(BASE_DIR, "cad", "DTU_ROVC_2026_Full_Assembly.FCStd"), "cad/DTU_ROVC_2026_Full_Assembly.FCStd"),
        (os.path.join(BASE_DIR, "cad", "DTU_ROVC_2026_Full_Assembly.step"), "cad/DTU_ROVC_2026_Full_Assembly.step"),
        (os.path.join(BASE_DIR, "cad", "kort_nozzle_thruster.stl"), "cad/kort_nozzle_thruster.stl"),
        (os.path.join(BASE_DIR, "cad", "endcap_flange.stl"), "cad/endcap_flange.stl"),
        (os.path.join(BASE_DIR, "cad", "chassis_sideplate.stl"), "cad/chassis_sideplate.stl"),

        # Simulation
        (os.path.join(BASE_DIR, "simulation", "gazebo", "Gazebo_Web_Simulator.html"), "simulation/Gazebo_Web_Simulator.html"),
        (os.path.join(BASE_DIR, "simulation", "gazebo", "worlds", "dtu_pool_arena.world"), "simulation/gazebo/worlds/dtu_pool_arena.world"),
        (os.path.join(BASE_DIR, "simulation", "gazebo", "models", "dtu_rovc", "model.sdf"), "simulation/gazebo/models/dtu_rovc/model.sdf"),
        (os.path.join(BASE_DIR, "src", "autonomy", "rl_collision_avoidance.py"), "src/autonomy/rl_collision_avoidance.py"),
        (os.path.join(BASE_DIR, "src", "autonomy", "rl_collision_policy.json"), "src/autonomy/rl_collision_policy.json"),
        (os.path.join(BASE_DIR, "src", "simulation", "run_rovc_demo.py"), "src/simulation/run_rovc_demo.py"),
        (os.path.join(IMG_DIR, "rov-demo-data.json"), "output/rov-demo-data.json"),
        (os.path.join(IMG_DIR, "rov-demo.html"), "output/rov-demo.html"),

        # Output Images & Charts
        (os.path.join(IMG_DIR, "dtu_rovc_photorealistic.png"), "output/dtu_rovc_photorealistic.png"),
        (os.path.join(IMG_DIR, "cad_assembly_exploded.png"), "output/cad_assembly_exploded.png"),
        (os.path.join(IMG_DIR, "monte_carlo_distribution.png"), "output/monte_carlo_distribution.png"),
        (os.path.join(IMG_DIR, "gate_trajectories.png"), "output/gate_trajectories.png"),
        (os.path.join(IMG_DIR, "chart_cost_benefit.png"), "output/chart_cost_benefit.png"),
        (os.path.join(IMG_DIR, "diagram_conceptual_architecture.png"), "output/diagram_conceptual_architecture.png"),
        (os.path.join(IMG_DIR, "diagram_75day_gantt.png"), "output/diagram_75day_gantt.png"),
        (os.path.join(IMG_DIR, "diagram_trl_roadmap.png"), "output/diagram_trl_roadmap.png"),
        (os.path.join(IMG_DIR, "diagram_working_principle.png"), "output/diagram_working_principle.png"),
    ]

    with zipfile.ZipFile(ZIP_OUT, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path, arcname in files_to_zip:
            if os.path.exists(file_path):
                zipf.write(file_path, arcname)
                print(f"  Added to ZIP: {arcname}")
            else:
                print(f"  WARNING: File missing: {file_path}")

    print(f"Successfully generated ZIP: {ZIP_OUT} (Size: {os.path.getsize(ZIP_OUT) / 1024 / 1024:.2f} MB)")

if __name__ == "__main__":
    build_pdf()
    build_zip()
