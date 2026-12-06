#!/usr/bin/env python3
"""
Generates high-resolution infographics and charts for the DTU ROVC 2026 PPTX presentation.
Produces:
1. output/chart_cost_benefit.png
2. output/diagram_conceptual_architecture.png
3. output/diagram_75day_gantt.png
4. output/diagram_trl_roadmap.png
5. output/diagram_working_principle.png
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

OUTPUT_DIR = "/Users/shuryansmishra/Desktop/rovc1/output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = 'Helvetica, Arial, DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'

# ------------------------------------------------------------------------------
# 1. Cost & Financial Comparison Chart
# ------------------------------------------------------------------------------
def generate_cost_chart():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), dpi=200)
    fig.patch.set_facecolor('#0f172a')

    # Subsystem BOM Donut
    subsystems = [
        'Propulsion & ESCs\n(₹32k)',
        'Sensors & Compute\n(₹21.5k)',
        'Hull & Frame\n(₹18.5k)',
        'Tether & Surface\n(₹14k)',
        'Power & Safety\n(₹8k)',
        'Hardware\n(₹4k)'
    ]
    costs = [32000, 21500, 18500, 14000, 8000, 4000]
    colors = ['#38bdf8', '#818cf8', '#34d399', '#fbbf24', '#f87171', '#94a3b8']
    
    wedges, texts, autotexts = ax1.pie(
        costs, labels=subsystems, autopct='%1.1f%%', startangle=140,
        colors=colors, textprops=dict(color='#cbd5e1', fontsize=9),
        wedgeprops=dict(width=0.42, edgecolor='#1e293b', linewidth=2),
        pctdistance=0.75
    )
    for at in autotexts:
        at.set_color('#ffffff')
        at.set_fontweight('bold')
        at.set_fontsize(10)
    ax1.set_title("DTU ROVC NAT-001 BOM Distribution\nTotal: ₹98,000 (~$1,180)", color='#f8fafc', fontsize=13, fontweight='bold', pad=15)

    # Cost Comparison Bar Chart
    vehicles = ['DTU NAT-001\n(Our In-House)', 'BlueROV2\n(Commercial Base)', 'Subsea Inspection\n(Industrial)']
    cost_vals = [98, 450, 1800] # in thousands INR
    bars = ax2.bar(vehicles, cost_vals, color=['#10b981', '#3b82f6', '#ef4444'], width=0.55, edgecolor='#334155', linewidth=1.5)
    ax2.set_facecolor('#1e293b')
    ax2.tick_params(colors='#94a3b8', labelsize=10)
    for spine in ax2.spines.values():
        spine.set_color('#334155')
    ax2.set_ylabel("Cost (in Thousands ₹ INR)", color='#cbd5e1', fontsize=11, fontweight='bold')
    ax2.set_title("Market Cost Comparison (78% Savings)", color='#f8fafc', fontsize=13, fontweight='bold', pad=15)
    ax2.grid(axis='y', linestyle='--', alpha=0.3, color='#64748b')

    for bar in bars:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., h + 30, f"₹{h:,.0f}k", ha='center', va='bottom', color='#f8fafc', fontweight='bold', fontsize=11)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "chart_cost_benefit.png")
    plt.savefig(path, facecolor=fig.get_facecolor(), bbox_inches='tight')
    plt.close()
    print(f"Generated {path}")

# ------------------------------------------------------------------------------
# 2. Conceptual System Architecture Diagram
# ------------------------------------------------------------------------------
def generate_architecture_diagram():
    fig, ax = plt.subplots(figsize=(14, 7), dpi=200)
    fig.patch.set_facecolor('#0f172a')
    ax.set_facecolor('#0f172a')
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 8)
    ax.axis('off')

    def draw_box(x, y, w, h, title, subtitle, bg_color, border_color):
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1,rounding_size=0.15",
                                      facecolor=bg_color, edgecolor=border_color, linewidth=2)
        ax.add_patch(rect)
        ax.text(x + w/2, y + h - 0.35, title, ha='center', va='center', color='#f8fafc', fontweight='bold', fontsize=11)
        ax.text(x + w/2, y + h/2 - 0.2, subtitle, ha='center', va='center', color='#cbd5e1', fontsize=8.5, multialignment='center')

    # Top Level Headers
    ax.text(2.2, 7.6, "SURFACE TOP-SIDE STATION", color='#38bdf8', fontweight='bold', fontsize=13, ha='center')
    ax.text(7.0, 7.6, "TETHER LINK (50m)", color='#fbbf24', fontweight='bold', fontsize=13, ha='center')
    ax.text(11.0, 7.6, "SUBSEA ONBOARD AVIONICS (NAT-001)", color='#34d399', fontweight='bold', fontsize=13, ha='center')

    # Surface Units
    draw_box(0.5, 4.8, 3.4, 2.2, "Operator Station", "QGroundControl GCS\nDual HD Video Telemetry\nLogitech F310 Gamepad", '#1e293b', '#38bdf8')
    draw_box(0.5, 1.8, 3.4, 2.2, "Surface Power Supply", "230V AC Mains In\nIsolated 48V DC / 15A Out\nHardware E-Stop Kill Switch", '#1e293b', '#38bdf8')

    # Tether Box
    draw_box(5.5, 2.8, 3.0, 3.6, "Neutral Catenary Tether", "50m Flexible PUR Cable\n48V Power + Gigabit Ethernet\n60x EVA Float Beads\nFloor Drag = 0 N", '#1e293b', '#fbbf24')

    # Onboard Subsystems
    draw_box(9.5, 5.0, 4.0, 2.2, "High-Level Computer (Pi 4/5)", "ROS 2 Humble / OpenCV\nBeer-Lambert Attenuation Inversion\nPID Heave / Depth Controller", '#1e293b', '#34d399')
    draw_box(9.5, 2.6, 4.0, 2.0, "Low-Level MCU / ArduSub", "MS5837 Depth (1mm Res)\n9-DoF IMU EKF Orientation\nMoore-Penrose Thruster Matrix", '#1e293b', '#34d399')
    draw_box(9.5, 0.4, 4.0, 1.8, "Actuation & Failsafe", "6x Kort Thrusters (4 H @ 45° + 2 V)\n12V Dead-Man Ballast Magnet\nDual Cree LED Spotlights", '#1e293b', '#f87171')

    # Connectors
    ax.annotate('', xy=(5.5, 5.8), xytext=(3.9, 5.8), arrowprops=dict(arrowstyle="<->", color='#38bdf8', lw=2.5))
    ax.annotate('', xy=(5.5, 3.0), xytext=(3.9, 3.0), arrowprops=dict(arrowstyle="->", color='#fbbf24', lw=2.5))
    ax.annotate('', xy=(9.5, 5.8), xytext=(8.5, 5.8), arrowprops=dict(arrowstyle="<->", color='#34d399', lw=2.5))
    ax.annotate('', xy=(9.5, 3.6), xytext=(8.5, 3.6), arrowprops=dict(arrowstyle="->", color='#fbbf24', lw=2.5))
    ax.annotate('', xy=(11.5, 2.6), xytext=(11.5, 5.0), arrowprops=dict(arrowstyle="<->", color='#818cf8', lw=2))
    ax.annotate('', xy=(11.5, 0.4), xytext=(11.5, 2.6), arrowprops=dict(arrowstyle="->", color='#f87171', lw=2))

    path = os.path.join(OUTPUT_DIR, "diagram_conceptual_architecture.png")
    plt.savefig(path, facecolor=fig.get_facecolor(), bbox_inches='tight')
    plt.close()
    print(f"Generated {path}")

# ------------------------------------------------------------------------------
# 3. 75-Day Work Plan Timeline / Gantt Chart
# ------------------------------------------------------------------------------
def generate_75day_gantt():
    fig, ax = plt.subplots(figsize=(14, 6), dpi=200)
    fig.patch.set_facecolor('#0f172a')
    ax.set_facecolor('#1e293b')

    tasks = [
        "Phase 5: In-Pool Rehearsal & Competition Readiness",
        "Phase 4: Sea-Thru Vision & Target Touch Calibration",
        "Phase 3: ArduSub SITL, Depth PID & Sensor Tuning",
        "Phase 2: Avionics Skid, ESC PDB & Thermal Testing",
        "Phase 1: CAD Freeze, Pressure Hull & Frame CNC"
    ]
    starts = [60, 45, 30, 15, 0]
    durations = [15, 15, 15, 15, 15]
    colors = ['#10b981', '#38bdf8', '#818cf8', '#fbbf24', '#f87171']

    y_pos = np.arange(len(tasks))
    ax.barh(y_pos, durations, left=starts, color=colors, height=0.45, edgecolor='#334155', linewidth=1.5)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(tasks, color='#f8fafc', fontsize=10.5, fontweight='bold')
    ax.set_xlabel("Project Timeline (Days)", color='#cbd5e1', fontsize=11, fontweight='bold')
    ax.set_xlim(0, 75)
    ax.set_xticks(range(0, 76, 5))
    ax.tick_params(colors='#94a3b8')

    for spine in ax.spines.values():
        spine.set_color('#334155')
    ax.grid(axis='x', linestyle='--', alpha=0.3, color='#64748b')

    # Milestones tags
    milestones = [
        (15, 0, "Milestone 1: Hull Hydrostatic Seal Tested"),
        (30, 1, "Milestone 2: 1-Hour Bench Thermal Run Passed"),
        (45, 2, "Milestone 3: Closed-Loop Auto Depth < 1cm"),
        (60, 3, "Milestone 4: Autonomous Balloon Touch in Dark"),
        (75, 4, "Milestone 5: Proposed Gate & Maze Validation Run")
    ]
    for day, idx, label in milestones:
        ax.plot([day, day], [-0.5, 4.5], color='#cbd5e1', linestyle=':', alpha=0.4)
        ax.text(day, idx + 0.32, f"Day {day}: {label}", color='#f8fafc', fontsize=8.5, fontweight='bold', ha='right')

    ax.set_title("DTU ROVC 2026 — Structured 75-Day Engineering Work Plan", color='#f8fafc', fontsize=13, fontweight='bold', pad=15)
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "diagram_75day_gantt.png")
    plt.savefig(path, facecolor=fig.get_facecolor(), bbox_inches='tight')
    plt.close()
    print(f"Generated {path}")

# ------------------------------------------------------------------------------
# 4. TRL Progression Roadmap Graphic
# ------------------------------------------------------------------------------
def generate_trl_roadmap():
    fig, ax = plt.subplots(figsize=(14, 5.5), dpi=200)
    fig.patch.set_facecolor('#0f172a')
    ax.set_facecolor('#0f172a')
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6)
    ax.axis('off')

    def draw_card(x, y, w, h, trl_num, title, items, color):
        rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1,rounding_size=0.15",
                                      facecolor='#1e293b', edgecolor=color, linewidth=2.5)
        ax.add_patch(rect)
        # Header Badge
        badge = patches.FancyBboxPatch((x + 0.2, y + h - 0.7), 1.6, 0.5, boxstyle="round,pad=0.05,rounding_size=0.1",
                                       facecolor=color, edgecolor='none')
        ax.add_patch(badge)
        ax.text(x + 1.0, y + h - 0.45, f"TRL {trl_num}", ha='center', va='center', color='#ffffff', fontweight='bold', fontsize=11)
        ax.text(x + 2.0, y + h - 0.45, title, ha='left', va='center', color='#f8fafc', fontweight='bold', fontsize=11)
        
        # Bullets
        for idx, it in enumerate(items):
            ax.text(x + 0.3, y + h - 1.2 - idx * 0.42, f"• {it}", color='#cbd5e1', fontsize=9)

    items_trl1 = [
        "Hydrostatic Buoyancy Trim (FB = 137.3 N)",
        "Metacentric Stability (BG = +40 mm)",
        "Hoop Stress (0.25 MPa, SF > 270)",
        "von Mises Buckling Pcr = 265 kPa (SF 15)",
        "Beer-Lambert Optical Attenuation Model"
    ]
    items_trl2 = [
        "Reduced-order six-state motion model",
        "Moore-Penrose 6x6 Control Mixer (B+)",
        "Pseudo-inverse allocation prototype (rank deficient)",
        "Proposed ballast release concept (not hardware tested)",
        "Proposed optical reference chip (not hardware tested)"
    ]
    items_trl3 = [
        "Gazebo world draft (thruster model incomplete)",
        "Historical Monte Carlo claim (unverified)",
        "FreeCAD assembly model (seal not tested)",
        "Depth PID prototype (hardware not tested)",
        "Blender rendering (visualization, not verification)"
    ]

    draw_card(0.4, 0.6, 4.1, 4.8, "1", "Principles Observed", items_trl1, '#38bdf8')
    draw_card(4.9, 0.6, 4.1, 4.8, "2", "Concept Formulated", items_trl2, '#818cf8')
    draw_card(9.4, 0.6, 4.1, 4.8, "3", "Validation Pending", items_trl3, '#10b981')

    # Connecting Arrows
    ax.annotate('', xy=(4.8, 3.0), xytext=(4.55, 3.0), arrowprops=dict(arrowstyle="->", color='#38bdf8', lw=3))
    ax.annotate('', xy=(9.3, 3.0), xytext=(9.05, 3.0), arrowprops=dict(arrowstyle="->", color='#818cf8', lw=3))

    ax.text(7.0, 5.6, "TECHNOLOGY READINESS LEVEL (TRL) PROGRESSION", color='#f8fafc', fontweight='bold', fontsize=14, ha='center')

    path = os.path.join(OUTPUT_DIR, "diagram_trl_roadmap.png")
    plt.savefig(path, facecolor=fig.get_facecolor(), bbox_inches='tight')
    plt.close()
    print(f"Generated {path}")

# ------------------------------------------------------------------------------
# 5. Working Principle Diagram
# ------------------------------------------------------------------------------
def generate_working_principle():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.8), dpi=200)
    fig.patch.set_facecolor('#0f172a')
    ax1.set_facecolor('#1e293b')
    ax2.set_facecolor('#1e293b')

    # Ax1: Metacentric Stability
    ax1.set_xlim(-1.5, 1.5)
    ax1.set_ylim(-1.5, 1.5)
    ax1.axis('off')
    ax1.set_title("1. Hydrostatic Restoring Stability (BG = 40 mm)", color='#f8fafc', fontsize=12, fontweight='bold', pad=10)

    # Hull circle
    hull = patches.Circle((0, 0), 0.8, facecolor='#1e3a5f', edgecolor='#38bdf8', linewidth=2, alpha=0.6)
    ax1.add_patch(hull)
    # Foam top
    foam = patches.Rectangle((-0.9, 0.65), 1.8, 0.35, facecolor='#fbbf24', edgecolor='#d97706', linewidth=2)
    ax1.add_patch(foam)
    # Ballast bottom
    ballast = patches.Rectangle((-0.3, -0.9), 0.6, 0.2, facecolor='#ef4444', edgecolor='#b91c1c', linewidth=2)
    ax1.add_patch(ballast)

    # Points B and G
    ax1.plot(0, 0.3, 'o', color='#38bdf8', markersize=10)
    ax1.text(0.15, 0.3, "B (Center of Buoyancy, +20mm)", color='#38bdf8', fontsize=9, fontweight='bold')
    ax1.plot(0, -0.3, 'o', color='#ef4444', markersize=10)
    ax1.text(0.15, -0.3, "G (Center of Gravity, -20mm)", color='#ef4444', fontsize=9, fontweight='bold')
    ax1.annotate('', xy=(0, 0.25), xytext=(0, -0.25), arrowprops=dict(arrowstyle="<->", color='#ffffff', lw=2))
    ax1.text(-0.6, 0, "BG = 40 mm\nτ = 5.49·sin(θ) N·m", color='#ffffff', fontsize=9, ha='center', fontweight='bold')

    # Ax2: 45-degree Thruster Allocation
    ax2.set_xlim(-2, 2)
    ax2.set_ylim(-2, 2)
    ax2.axis('off')
    ax2.set_title("2. 45° Vectored Thruster Mixer (Moore-Penrose)", color='#f8fafc', fontsize=12, fontweight='bold', pad=10)

    # Vehicle body outline
    body = patches.Rectangle((-1.1, -1.1), 2.2, 2.2, facecolor='#1e293b', edgecolor='#64748b', linewidth=2, linestyle='--')
    ax2.add_patch(body)

    # 4 Thrusters with vector arrows
    thrusters = [
        (0.9, 0.9, 0.5, 0.5, "H1 (+45°)", '#38bdf8'),
        (0.9, -0.9, 0.5, -0.5, "H2 (-45°)", '#38bdf8'),
        (-0.9, -0.9, -0.5, -0.5, "H3 (-135°)", '#38bdf8'),
        (-0.9, 0.9, -0.5, 0.5, "H4 (+135°)", '#38bdf8')
    ]
    for x, y, dx, dy, name, col in thrusters:
        t_box = patches.Rectangle((x-0.2, y-0.2), 0.4, 0.4, facecolor='#0369a1', edgecolor='#38bdf8', linewidth=1.5)
        ax2.add_patch(t_box)
        ax2.annotate('', xy=(x+dx, y+dy), xytext=(x, y), arrowprops=dict(arrowstyle="->", color='#fbbf24', lw=2.5))
        ax2.text(x, y - 0.35 if y < 0 else y + 0.35, name, color='#f8fafc', fontsize=8.5, ha='center', fontweight='bold')

    # Center label
    ax2.text(0, 0, "Allocation calculation only\nH1 fault case is unverified\nNo online fault detector\nNo hardware thrust data",
             color='#34d399', fontsize=9.5, ha='center', va='center', fontweight='bold',
             bbox=dict(boxstyle="round,pad=0.4", facecolor='#0f172a', edgecolor='#34d399', lw=1.5))

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "diagram_working_principle.png")
    plt.savefig(path, facecolor=fig.get_facecolor(), bbox_inches='tight')
    plt.close()
    print(f"Generated {path}")

if __name__ == "__main__":
    generate_cost_chart()
    generate_architecture_diagram()
    generate_75day_gantt()
    generate_trl_roadmap()
    generate_working_principle()
    print("ALL INFOGRAPHICS SUCCESSFULLY GENERATED!")

