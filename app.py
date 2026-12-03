import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import json
import os
import pandas as pd

from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image


from datetime import datetime

from calculations import (
    calculate_power,
    calculate_eon,
    calculate_eaux,
    calculate_emaint,
    calculate_ae,
    calculate_cp_carpet,
    calculate_cp_hardfloor,
    calculate_cpgp,
    calculate_cp_factor,
    calculate_eei,
    calculate_sound_gp,
    energy_grade,
)

# =====================================================
# HELPERS
# =====================================================

def carpet_grade(cp):

    if cp >= 81:
        return "A"
    elif cp >= 77:
        return "B"
    elif cp >= 72:
        return "C"
    else:
        return "D"

def carpet_margins(cp):

    if cp >= 81:
        return {
            "to_better": 0,
            "to_worse": cp - 77,
        }

    elif cp >= 77:
        return {
            "to_better": 81 - cp,
            "to_worse": cp - 72,
        }

    elif cp >= 72:
        return {
            "to_better": 77 - cp,
            "to_worse": cp - 72,
        }

    else:
        return {
            "to_better": 72 - cp,
            "to_worse": 0,
        }

def hardfloor_grade(cp):

    if cp >= 106:
        return "A"
    elif cp >= 101:
        return "B"
    elif cp >= 95:
        return "C"
    else:
        return "D"

def hardfloor_margins(cp):

    if cp >= 106:
        return {
            "to_better": 0,
            "to_worse": cp - 101,
        }

    elif cp >= 101:
        return {
            "to_better": 106 - cp,
            "to_worse": cp - 95,
        }

    elif cp >= 95:
        return {
            "to_better": 101 - cp,
            "to_worse": cp - 95,
        }

    else:
        return {
            "to_better": 95 - cp,
            "to_worse": 0,
        }

def sound_grade(sound_db):

    if sound_db <= 68:
        return "A"
    elif sound_db <= 74:
        return "B"
    elif sound_db <= 77:
        return "C"
    else:
        return "D"

def sound_margins(sound_db):

    if sound_db <= 68:

        return {
            "to_better": 0,
            "to_worse": 68 - sound_db,
        }

    elif sound_db <= 74:

        return {
            "to_better": sound_db - 68,
            "to_worse": 74 - sound_db,
        }

    elif sound_db <= 77:

        return {
            "to_better": sound_db - 74,
            "to_worse": 77 - sound_db,
        }

    else:

        return {
            "to_better": sound_db - 77,
            "to_worse": 0,
        }

def energy_color(grade):

    colors = {
        "A": "#00A651",
        "B": "#4CAF50",
        "C": "#8BC34A",
        "D": "#FFD54F",
        "E": "#FFB74D",
        "F": "#FF7043",
        "G": "#D32F2F",
    }

    return colors.get(grade, "#808080")

def performance_color(grade):

    colors = {
        "A": "#00A651",
        "B": "#8BC34A",
        "C": "#FFD54F",
        "D": "#FF7043",
    }

    return colors.get(grade, "#808080")

def grade_background(val):

    colors = {
        "A": "#00A651",
        "B": "#8BC34A",
        "C": "#FFD54F",
        "D": "#FF7043",
        "E": "#FFB74D",
        "F": "#FF7043",
        "G": "#D32F2F",
    }

    if val in colors:

        return (
            f"background-color: {colors[val]}; "
            f"color: white; "
            f"font-weight: bold"
        )

    return ""

def eei_margins(eei):

    bands = [
        ("A", 0, 30),
        ("B", 30, 42),
        ("C", 42, 54),
        ("D", 54, 66),
        ("E", 66, 78),
        ("F", 78, 90),
        ("G", 90, 999),
    ]

    for grade, lower, upper in bands:

        if lower <= eei < upper:

            band_width = upper - lower

            return {
                "current": grade,
                "better": None if grade == "A" else lower,
                "worse": upper,
                "to_better": 0 if grade == "A" else eei - lower,
                "to_worse": upper - eei,
                "band_width": band_width,
                "lower": lower,
            }


def grade_card(title, grade):

    st.markdown(
        f"""
        <div style="
            background:{performance_color(grade)};
            color:white;
            border-radius:12px;
            padding:20px;
            text-align:center;
        ">
            <div style="font-size:18px;">
                {title}
            </div>
            <div style="
                font-size:48px;
                font-weight:bold;
            ">
                {grade}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def energy_grade_gauge(active_grade):

    grades = ["A", "B", "C", "D", "E", "F", "G"]

    colors = {
        "A": "#00A651",
        "B": "#4CAF50",
        "C": "#8BC34A",
        "D": "#FFD54F",
        "E": "#FFB74D",
        "F": "#FF7043",
        "G": "#D32F2F",
    }

    cols = st.columns(7)

    for col, current_grade in zip(cols, grades):

        with col:

            border = (
                "4px solid black"
                if current_grade == active_grade
                else "1px solid white"
            )

            st.markdown(
                f"""
                <div style="
                    background:{colors[current_grade]};
                    color:white;
                    text-align:center;
                    padding:10px;
                    border-radius:6px;
                    font-size:24px;
                    font-weight:bold;
                    border:{border};
                ">
                    {current_grade}
                </div>
                """,
                unsafe_allow_html=True,
            )

def eei_scale(eei):

    fig, ax = plt.subplots(figsize=(10, 1.5))

    bands = [
        (0, 30, "#00A651"),   # A
        (30, 42, "#4CAF50"),  # B
        (42, 54, "#8BC34A"),  # C
        (54, 66, "#FFD54F"),  # D
        (66, 78, "#FFB74D"),  # E
        (78, 90, "#FF7043"),  # F
        (90, 100, "#D32F2F"), # G
    ]

    for start, end, color in bands:

        ax.axvspan(
            start,
            end,
            color=color,
            alpha=0.9,
        )

    # EEI marker

    ax.axvline(
        eei,
        color="black",
        linewidth=4,
        zorder=10,
    )

    ax.text(
        eei + 4,
        1.22,
        f"EEI = {eei:.1f}",
        fontsize=10,
        fontweight="bold",
        bbox=dict(
            facecolor="white",
            edgecolor="black",
            boxstyle="round,pad=0.25"
        ),
    )

    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.4)

    ax.set_xticks([0, 30, 42, 54, 66, 78, 90, 100])

    ax.set_xticklabels([
        "0",
        "30",
        "42",
        "54",
        "66",
        "78",
        "90",
        "100"
    ])
    ax.text(15, 0.5, "A", ha="center",
            color="white", fontweight="bold")

    ax.text(36, 0.5, "B", ha="center",
            color="white", fontweight="bold")

    ax.text(48, 0.5, "C", ha="center",
            color="white", fontweight="bold")

    ax.text(60, 0.5, "D", ha="center",
            color="white", fontweight="bold")

    ax.text(72, 0.5, "E", ha="center",
            color="white", fontweight="bold")

    ax.text(84, 0.5, "F", ha="center",
            color="white", fontweight="bold")

    ax.text(95, 0.5, "G", ha="center",
            color="white", fontweight="bold")
    ax.set_yticks([])

    ax.spines["left"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["top"].set_visible(False)

    plt.tight_layout()

    return fig

def performance_map(
    title,
    current_x,
    current_y,
    boundaries,
    x_range,
    y_range,
    x_label,
    y_label,
    x_weight,
    y_weight,
    label_positions,
):

    fig, ax = plt.subplots(figsize=(8, 6))

    x = np.linspace(x_range[0], x_range[1], 200)

    region_colors = [
        "#e9e5c4",  # D
        "#eef0c5",  # C
        "#bfdcbf",  # B
        "#97d397",  # A
    ]

    y_top = y_range[1]
    y_bottom = y_range[0]

    y_c = (boundaries["C"] - x_weight * x) / y_weight
    y_b = (boundaries["B"] - x_weight * x) / y_weight
    y_a = (boundaries["A"] - x_weight * x) / y_weight

    ax.fill_between(
        x, y_bottom, y_c,
        color=region_colors[0],
        alpha=0.8
    )

    ax.fill_between(
        x, y_c, y_b,
        color=region_colors[1],
        alpha=0.8
    )

    ax.fill_between(
        x, y_b, y_a,
        color=region_colors[2],
        alpha=0.8
    )

    ax.fill_between(
        x, y_a, y_top,
        color=region_colors[3],
        alpha=0.8
    )

    ax.plot(x, y_c, color="#f0b400", linewidth=2)
    ax.plot(x, y_b, color="#3ae000", linewidth=2)
    ax.plot(x, y_a, color="#00aa33", linewidth=2)

    ax.scatter(
        current_x,
        current_y,
        marker="X",
        s=200,
        color="red",
        edgecolor="black",
        zorder=10
    )

    grade_colors = {
        "A": "#00aa00",
        "B": "#7fc942",
        "C": "#e0b000",
        "D": "#ff5500",
    }

    for grade, (x_pos, y_pos) in label_positions.items():

        ax.text(
            x_pos,
            y_pos,
            grade,
            fontsize=26,
            fontweight="bold",
            color=grade_colors[grade]
        )

    ax.set_title(
        title,
        fontsize=20,
        fontweight="bold"
    )

    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)

    ax.set_xlim(x_range)
    ax.set_ylim(y_range)

    ax.grid(True, alpha=0.3)

    ax.legend()

    return fig

def sound_map(
    sound_carpet,
    sound_hardfloor,
):

    fig, ax = plt.subplots(figsize=(10, 8))

    x = np.linspace(55, 85, 200)

    y_a = (68 - 0.75 * x) / 0.25
    y_b = (74 - 0.75 * x) / 0.25
    y_c = (77 - 0.75 * x) / 0.25

    ax.fill_between(
        x,
        55,
        y_a,
        color="#97d397",    # A
        alpha=0.8,
    )

    ax.fill_between(
        x,
        y_a,
        y_b,
        color="#bfdcbf",    # B
        alpha=0.8,
    )

    ax.fill_between(
        x,
        y_b,
        y_c,
        color="#eef0c5",    # C
        alpha=0.8,
    )

    ax.fill_between(
        x,
        y_c,
        85,
        color="#e9e5c4",    # D
        alpha=0.8,
    )

    ax.plot(x, y_a, color="#00aa33", linewidth=3)
    ax.plot(x, y_b, color="#3ae000", linewidth=3)
    ax.plot(x, y_c, color="#f0b400", linewidth=3)

    ax.scatter(
        sound_hardfloor,
        sound_carpet,
        color="red",
        marker="X",
        s=250,
        edgecolor="black",
        zorder=10
    )

    # Grade labels

    ax.text(
        62.5,
        70,
        "A",
        fontsize=28,
        fontweight="bold",
        color="#00aa33",
    )

    ax.text(
        72,
        70,
        "B",
        fontsize=28,
        fontweight="bold",
        color="#7fc942",
    )

    ax.text(
        77,
        70,
        "C",
        fontsize=28,
        fontweight="bold",
        color="#d4aa00",
    )

    ax.text(
        82,
        70,
        "D",
        fontsize=28,
        fontweight="bold",
        color="#ff5500",
    )

    ax.set_title(
        "Sound Grade",
        fontsize=20,
        fontweight="bold",
    )

    ax.set_xlabel(
        "Hard Floor Sound [dBA]"
    )

    ax.set_ylabel(
        "Carpet Sound [dBA]"
    )

    ax.set_xlim(55, 85)
    ax.set_ylim(55, 85)

    ax.grid(True, alpha=0.3)

    ax.legend()

    return fig

def next_revision(revision):

    try:

        if revision.startswith("R"):

            return f"R{int(revision[1:]) + 1}"

    except:

        pass

    return "R1"



# =====================================================
# PDF REPORT
# =====================================================



def report_grade_color(grade):

    colors_map = {
        "A": colors.HexColor("#00A651"),
        "B": colors.HexColor("#8BC34A"),
        "C": colors.HexColor("#FFD54F"),
        "D": colors.HexColor("#FF7043"),
        "E": colors.HexColor("#FFB74D"),
        "F": colors.HexColor("#FF7043"),
        "G": colors.HexColor("#D32F2F"),
    }

    return colors_map.get(
        grade,
        colors.lightgrey
    )

def build_track_model():

    return {

        # ==========================
        # TRACK MODEL METADATA
        # ==========================

        "track_model": track_model_name,

        "platform": platform,

        "nozzle": nozzle,

        "power_regulation": power_regulation,

        "motor_fan_unit": motor_fan_unit,

        "hbt_system": hbt_system,

        "bag_separation_system":
            bag_separation_system,

        "filter":
            filter_system,

        "battery_pack":
            battery_pack,

        "charger":
            charger,

        "revision": revision,

        "status": status,

        "created": datetime.now().strftime(
            "%Y-%m-%d %H:%M"
        ),

        "comments": comments,


        # ==========================
        # RESULTS
        # ==========================

        "results": {

            "eei": eei,
            "energy_grade": grade,

            "ae": ae,
            "cp_factor": cp_factor,

            "cp_carpet": cp_carpet,
            "cp_hardfloor": cp_hardfloor,

            "carpet_grade": carpet_class,
            "hardfloor_grade": hardfloor_class,

            "sound": sound_value,
            "sound_grade": sound_class,
        },

        # ==========================
        # DASHBOARD INPUTS
        # ==========================

        "inputs": {

            # General

            "power_type": power_type,
            "cleaner_category": cleaner_category,

            "nozzle_width": nozzle_width,
            "maintenance_power": maintenance_power,
            "dcpm_power": dcpm_power,

            "battery_efficiency": battery_efficiency,
            "charger_efficiency": charger_efficiency,

            # Carpet

            "mfu_carpet": mfu_carpet,
            "nozzle_carpet": nozzle_carpet,

            "clogging_carpet": clogging_carpet,

            "power_carpet": power_carpet,

            "dpu_carpet": dpu_carpet * 100,
            "debris_carpet": debris_carpet * 100,

            "sound_carpet": sound_carpet,

            # Hard Floor

            "mfu_hardfloor": mfu_hardfloor,
            "nozzle_hardfloor": nozzle_hardfloor,

            "clogging_hardfloor": clogging_hardfloor,

            "power_hardfloor": power_hardfloor,

            "dpu_hardfloor": dpu_hardfloor * 100,
            "debris_hardfloor": debris_hardfloor * 100,

            "sound_hardfloor": sound_hardfloor,

            # Options

            "override_power": override_power
        }
    }

def create_pdf_report(

    track_model_name,

    revision,

    status,

    platform,

    nozzle,

    power_regulation,

    motor_fan_unit,

    hbt_system,

    bag_separation_system,

    filter_system,

    battery_pack,

    charger,

    comments,

    power_type,

    cleaner_category,

    nozzle_width,

    maintenance_power,

    dcpm_power,

    battery_efficiency,

    charger_efficiency,

    power_carpet,

    power_hardfloor,

    mfu_carpet,

    nozzle_carpet,

    clogging_carpet,

    dpu_carpet,

    debris_carpet,

    sound_carpet,

    mfu_hardfloor,

    nozzle_hardfloor,

    clogging_hardfloor,

    dpu_hardfloor,

    debris_hardfloor,

    sound_hardfloor,

    eei,

    ae,

    cp_factor,

    grade,

    carpet_class,

    hardfloor_class,

    sound_class,

    cp_carpet,

    cp_hardfloor,

    sound_gp,

):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    elements = []

    # =================================================
    # TITLE
    # =================================================

    elements.append(
        Paragraph(
            "Vacuum Cleaner E-Label Assessment Report",
            styles["Title"]
        )
    )

    elements.append(
        Paragraph(
            datetime.now().strftime(
                "Generated: %Y-%m-%d %H:%M"
            ),
            styles["BodyText"]
        )
    )

    elements.append(Spacer(1, 12))

    # =================================================
    # TRACK MODEL INFORMATION
    # =================================================

    elements.append(
        Paragraph(
            "Track Model Information",
            styles["Heading2"]
        )
    )

    concept_data = [

        ["Field", "Value"],

        ["Track Model", track_model_name],
        ["Revision", revision],
        ["Status", status],

        ["Platform", platform],

        ["Nozzle", nozzle],

        [
            "Power Regulation",
            power_regulation
        ],

        [
            "Motor Fan Unit",
            motor_fan_unit
        ],

        [
            "HBT System",
            hbt_system
        ],

        [
            "Bag / Separation System",
            bag_separation_system
        ],

        [
            "Filter",
            filter_system
        ],

        [
            "Battery Pack",
            battery_pack
        ],

        [
            "Charger",
            charger
        ],

        [
            "Created",
            datetime.now().strftime(
                "%Y-%m-%d %H:%M"
            )
        ],
    ]

    if comments.strip():

        concept_data.append(
            [
                "Comments",
                comments
            ]
        )

    concept_table = Table(

        concept_data,

        colWidths=[150, 290],

        hAlign="LEFT"
    )

    concept_table.setStyle(

        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.lightgrey
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                1,
                colors.lightgrey
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "ALIGN",
                (0, 0),
                (-1, -1),
                "LEFT"
            ),
        ])
    )

    elements.append(concept_table)

    elements.append(
        Spacer(1, 12)
    )

    # =================================================
    # INPUT PARAMETERS
    # =================================================

    elements.append(
        Paragraph(
            "Input Parameters",
            styles["Heading2"]
        )
    )

    general_data = [

        ["GENERAL", ""],

        ["Product Type", power_type],
        ["Cleaner Category", cleaner_category],
        ["Nozzle Width", f"{nozzle_width} mm"],
        ["Maintenance Power", f"{maintenance_power:.1f} W"],
        ["Battery Efficiency", f"{battery_efficiency:.0%}"],
        ["Charger Efficiency", f"{charger_efficiency:.0%}"],
    ]

    general_table = Table(
        general_data,
        colWidths=[130, 80]
    )

    general_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 1, colors.lightgrey),

            ("BACKGROUND", (0, 0), (1, 0), colors.lightgrey),
            ("SPAN", (0, 0), (1, 0)),

            ("FONTNAME", (0, 0), (1, 0), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (1, 0), "CENTER"),
        ])
    )
    power_data = [
        ["Parameter", "Value"],

        ["Total Carpet Power", f"{power_carpet:.1f} W"],
        ["Total Hard Floor Power", f"{power_hardfloor:.1f} W"],

        ["", ""],

        ["MFU Carpet", f"{mfu_carpet:.0f} W"],
        ["Nozzle Carpet", f"{nozzle_carpet:.0f} W"],

        ["", ""],

        ["MFU Hard Floor", f"{mfu_hardfloor:.0f} W"],
        ["Nozzle Hard Floor", f"{nozzle_hardfloor:.0f} W"],

        ["", ""],

        ["DCPM Power", f"{dcpm_power:.0f} W"],
]

    power_table = Table(
        power_data,
        colWidths=[130, 80]
    )

    power_table.setStyle(
        TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),

            ("FONTNAME", (0, 1), (1, 2), "Helvetica-Bold"),

            ("BACKGROUND", (0, 1), (1, 2), colors.whitesmoke),

            ("GRID", (0, 0), (-1, -1), 1, colors.lightgrey),

        ])
    )

    performance_data = [

    ["PERFORMANCE", ""],

    ["Carpet Clogging", f"{clogging_carpet*100:.0f}%"],
    ["Hard Floor Clogging", f"{clogging_hardfloor*100:.0f}%"],

    ["DPU Carpet", f"{dpu_carpet*100:.0f}%"],
    ["Debris Carpet", f"{debris_carpet*100:.0f}%"],

    ["DPU Hard Floor", f"{dpu_hardfloor*100:.0f}%"],
    ["Debris Hard Floor", f"{debris_hardfloor*100:.0f}%"],
    ]

    performance_table = Table(
        performance_data,
        colWidths=[130, 80]
    )

    performance_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 1, colors.lightgrey),

            ("BACKGROUND", (0, 0), (1, 0), colors.lightgrey),
            ("SPAN", (0, 0), (1, 0)),

            ("FONTNAME", (0, 0), (1, 0), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (1, 0), "CENTER"),
        ])
    )

    sound_data = [

        ["SOUND", ""],

        ["Carpet", f"{sound_carpet:.0f} dBA"],
        ["Hard Floor", f"{sound_hardfloor:.0f} dBA"],
    ]

    sound_table = Table(
        sound_data,
        colWidths=[130, 80]
    )

    sound_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 1, colors.lightgrey),

            ("BACKGROUND", (0, 0), (1, 0), colors.lightgrey),
            ("SPAN", (0, 0), (1, 0)),

            ("FONTNAME", (0, 0), (1, 0), "Helvetica-Bold"),
            ("ALIGN", (0, 0), (1, 0), "CENTER"),
        ])
    )

    input_layout = Table(
        [
            [general_table, performance_table],
            [power_table, sound_table]
        ],
        colWidths=[250, 250]
    )

    input_layout.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ])
    )

    elements.append(input_layout)

    elements.append(PageBreak())

    elements.append(
        Paragraph(
            "Energy results",
            styles["Heading2"]
        )
    )

    elements.append(Spacer(1, 8))
    
    results_data = [
        ["Result", "Value"],
        ["Energy Class", grade],
        ["EEI", f"{eei:.1f}"],
        ["AE", f"{ae:.1f} kWh/a"],
        ["CP Factor", f"{cp_factor:.6f}"],
    ]

    results_table = Table(
        results_data,
        colWidths=[280, 120],
        hAlign="LEFT"
    )

    results_table.setStyle(
        TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),

            ("GRID", (0, 0), (-1, -1), 1, colors.lightgrey),

            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

            # Energy class color

            (
                "BACKGROUND",
                (1, 1),
                (1, 1),
                report_grade_color(grade)
            ),

            (
                "TEXTCOLOR",
                (1, 1),
                (1, 1),
                colors.white
            ),

            (
                "FONTNAME",
                (1, 1),
                (1, 1),
                "Helvetica-Bold"
            ),

        ])
)

    elements.append(results_table)

    elements.append(Spacer(1, 12))

    elements.append(
        Paragraph(
            "EEI Margin",
            styles["Heading2"]
        )
    )

    elements.append(
        Image(
            "eei_scale.png",
            width=450,
            height=75
        )
    )

    elements.append(
        Spacer(1, 12)
    )

    # =================================================
    # PERFORMANCE GRADES
    # =================================================


    elements.append(
        Paragraph(
            "Performance Grades",
            styles["Heading2"]
        )
    )

    grades_data = [
        ["Category", "Grade", "Value"],
    ]

    if cleaner_category != "Hard Floor Only":

        grades_data.append(
            ["Carpet", carpet_class, f"{cp_carpet:.1f}"]
        )

    if cleaner_category != "Carpet Only":

        grades_data.append(
            ["Hard Floor", hardfloor_class, f"{cp_hardfloor:.1f}"]
        )

    grades_data.append(
        ["Sound", sound_class, f"{sound_gp:.1f} dBA"]
    )

    grades_table = Table(
        grades_data,
        colWidths=[280, 80, 120],
        hAlign="LEFT"
    )

    grades_style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 1, colors.lightgrey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        ("BACKGROUND", (1, 1), (1, 1),
         report_grade_color(carpet_class)),

        ("BACKGROUND", (1, 2), (1, 2),
         report_grade_color(hardfloor_class)),

        ("BACKGROUND", (1, 3), (1, 3),
         report_grade_color(sound_class)),

        ("TEXTCOLOR", (1, 1), (1, 3), colors.white),

        ("ALIGN", (1, 1), (1, 3), "CENTER"),

        ("FONTNAME", (1, 1), (1, 3),
         "Helvetica-Bold"),
    ])

    grades_table.setStyle(grades_style)

    elements.append(grades_table)

    elements.append(PageBreak())

    # =================================================
    # PERFORMANCE MAPS
    # =================================================

    elements.append(
        Paragraph(
            "Performance Maps",
            styles["Heading2"]
        )
    )

    if cleaner_category != "Hard Floor Only":

        elements.append(
            Paragraph(
                "Carpet Performance Map",
                styles["Heading3"]
            )
        )

        elements.append(
            Image(
                "carpet_map.png",
                width=300,
                height=220
            )
        )

        elements.append(
            Spacer(1, 10)
        )

    if cleaner_category != "Carpet Only":

        elements.append(
            Paragraph(
                "Hard Floor Performance Map",
                styles["Heading3"]
            )
        )

        elements.append(
            Image(
                "hardfloor_map.png",
                width=300,
                height=220
            )
        )

        elements.append(
            Spacer(1, 10)
        )

    if cleaner_category == "General Purpose":

        elements.append(PageBreak())

        elements.append(
            Paragraph(
                "Sound Map",
                styles["Heading3"]
            )
        )

        elements.append(
            Image(
                "sound_map.png",
                width=300,
                height=220
            )
        )

    doc.build(elements)

    pdf = buffer.getvalue()

    buffer.close()

    return pdf

# =====================================================
# SESSION STATE
# =====================================================

defaults = {

    "loaded_track_model": None,

    "model_just_loaded": False,

    "shared_database": [],
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


# =====================================================
# SESSION HELPERS
# =====================================================

def init_state(name, default):

    if name not in st.session_state:

        st.session_state[name] = default


def apply_loaded_metadata():

    loaded = st.session_state.loaded_track_model

    if not loaded:

        return

    st.session_state["tm_name"] = (
        loaded.get("track_model", "")
    )

    st.session_state["tm_platform"] = (
        loaded.get("platform", "")
    )

    st.session_state["tm_nozzle"] = (
        loaded.get("nozzle", "")
    )

    st.session_state["tm_power_regulation"] = (
        loaded.get("power_regulation", "")
    )

    st.session_state["tm_mfu"] = (
        loaded.get("motor_fan_unit", "")
    )

    st.session_state["tm_hbt"] = (
        loaded.get("hbt_system", "")
    )

    st.session_state["tm_bag"] = (
        loaded.get(
            "bag_separation_system",
            ""
        )
    )

    st.session_state["tm_filter"] = (
        loaded.get("filter", "")
    )

    st.session_state["tm_battery"] = (
        loaded.get("battery_pack", "")
    )

    st.session_state["tm_charger"] = (
        loaded.get("charger", "")
    )

    st.session_state["tm_revision"] = (
        loaded.get("revision", "")
    )

    st.session_state["tm_status"] = (
        loaded.get("status", "")
    )

    st.session_state["tm_comments"] = (
        loaded.get("comments", "")
    )


def apply_loaded_inputs():

    loaded = st.session_state.loaded_track_model

    if not loaded:

        return

    inputs = loaded.get(
        "inputs",
        {}
    )

    for field in [

        "power_type",

        "cleaner_category",

        "nozzle_width",

        "maintenance_power",

        "dcpm_power",

        "battery_efficiency",

        "charger_efficiency",

        "mfu_carpet",

        "nozzle_carpet",

        "mfu_hardfloor",

        "nozzle_hardfloor",

        "sound_carpet",

        "sound_hardfloor",
    ]:

        if field in inputs:

            st.session_state[field] = (
                inputs[field]
            )

    if "clogging_carpet" in inputs:

        st.session_state[
            "clogging_carpet"
        ] = int(
            inputs[
                "clogging_carpet"
            ]
            * 100
        )

    if "clogging_hardfloor" in inputs:

        st.session_state[
            "clogging_hardfloor"
        ] = int(
            inputs[
                "clogging_hardfloor"
            ]
            * 100
        )

    if "dpu_carpet" in inputs:

        st.session_state[
            "dpu_carpet"
        ] = int(
            inputs[
                "dpu_carpet"
            ]
        )

    if "debris_carpet" in inputs:

        st.session_state[
            "debris_carpet"
        ] = int(
            inputs[
                "debris_carpet"
            ]
        )

    if "dpu_hardfloor" in inputs:

        st.session_state[
            "dpu_hardfloor"
        ] = int(
            inputs[
                "dpu_hardfloor"
            ]
        )

    if "debris_hardfloor" in inputs:

        st.session_state[
            "debris_hardfloor"
        ] = int(
            inputs[
                "debris_hardfloor"
            ]
        )


# =====================================================
# DEFAULT WIDGET VALUES
# =====================================================

init_state("power_type", "Cordless")

init_state(
    "cleaner_category",
    "General Purpose"
)

init_state("nozzle_width", 250)

init_state("maintenance_power", 0.3)
init_state("dcpm_power", 10)

init_state("battery_efficiency", 0.90)
init_state("charger_efficiency", 0.90)

init_state("mfu_carpet", 300)
init_state("nozzle_carpet", 50)
init_state("clogging_carpet", 0)

init_state("mfu_hardfloor", 400)
init_state("nozzle_hardfloor", 10)
init_state("clogging_hardfloor", 0)

init_state("dpu_carpet", 75)
init_state("debris_carpet", 80)

init_state("dpu_hardfloor", 105)
init_state("debris_hardfloor", 80)

init_state("sound_carpet", 65)
init_state("sound_hardfloor", 75)

# Track Model metadata

init_state("tm_name", "")
init_state("tm_platform", "")
init_state("tm_nozzle", "")
init_state("tm_power_regulation", "")
init_state("tm_mfu", "")
init_state("tm_hbt", "")
init_state("tm_bag", "")
init_state("tm_filter", "")
init_state("tm_battery", "")
init_state("tm_charger", "")

init_state("tm_revision", "R1")
init_state("tm_status", "Feasibility")
init_state("tm_comments", "")

# =====================================================
# APPLY LOADED MODEL
# =====================================================

if (

    st.session_state.loaded_track_model

    and

    st.session_state.model_just_loaded

):

    apply_loaded_metadata()

    apply_loaded_inputs()

    st.session_state[
        "model_just_loaded"
    ] = False

# =====================================================
# HEADER
# =====================================================

st.title("Vacuum Cleaner E-Label Dashboard")

if len(

    st.session_state.get(
        "shared_database",
        []
    )

) > 0:

    st.success(

        f"Database loaded: "

        f"{len(st.session_state['shared_database'])} "

        f"Track Models"

    )

with st.expander(
    "📖 User Guide",
    expanded=False
):

    st.markdown(
        """
# Vacuum Cleaner E-Label Dashboard User Guide

## Overview

The E-Label Dashboard allows users to:

- Create Track Models
- Save new Track Model revisions
- Compare Track Models
- Generate PDF reports
- Share a common database with the team via SharePoint

The system uses a shared database file:

`TrackModelDatabase.json`

stored in the team's SharePoint folder.

---

## Database Workflow

### Step 1: Open the SharePoint Folder

Click:

**📁 Open SharePoint Database Folder**

or navigate directly to:

**Energy Label & ECO Design for Vacuum Cleaners**
→ **Main Site**
→ **EEI Dashboard**

---

### Step 2: Download the Latest Database

Download:

`TrackModelDatabase.json`

from SharePoint.

Always start by downloading the latest version before making changes.

---

### Step 3: Load the Database

In the Dashboard, scroll to:

**Database Management**

Select:

**Load Track Model Database**

and upload:

`TrackModelDatabase.json`

The following message confirms that the database has been loaded successfully:

`Database loaded: X Track Models`

---

## Creating a New Track Model

Enter the Track Model information:

### Metadata

- Track Model Name
- Platform
- Nozzle
- Power Regulation
- Motor Fan Unit
- HBT System
- Bag / Separation System
- Filter
- Battery Pack
- Charger
- Status
- Comments

### Technical Parameters

Configure:

- Product Type
- Cleaner Category
- Nozzle Width
- Maintenance Power
- DCPM Power
- Battery Efficiency
- Charger Efficiency
- Carpet Performance
- Hard Floor Performance
- Sound Performance

Review the calculated:

- EEI
- Energy Class
- Carpet Grade
- Hard Floor Grade
- Sound Grade

Click:

**Save Track Model**

The Track Model is added to the loaded database.

---

## Loading an Existing Track Model

Open:

**Track Model Database**

Locate the desired Track Model.

Click:

**Load Track Model**

The Track Model becomes the active model and all metadata and input values are loaded into the Dashboard.

The active Track Model is indicated by:

`📂`

in the database table.

---

## Creating a New Revision

Load an existing Track Model.

Modify:

- Components
- Input parameters
- Performance values
- Metadata
- Comments

Click:

**Save New Revision**

A new revision will automatically be created:

- R1 → R2
- R2 → R3
- R3 → R4

The previous revision remains unchanged and available in the database.

---

## Comparing Track Models

Open:

**Track Model Comparison**

Select:

- Model A
- Model B

The comparison page displays:

- Metadata
- Results
- Input Parameters
- Calculated Differences

Use the comparison page to evaluate design changes, performance improvements and trade-offs between Track Models or revisions.

---

## Using the Latest Revision Filter

Navigate to:

**Track Model Database**

Enable:

**Show latest revisions only**

When enabled:

Putting R1
Putting R2
Putting R3

will be displayed as:

Putting R3

Disable the filter to view the complete revision history.

---

## Generating PDF Reports

Load or create a Track Model.

Navigate to:

**Export**

Click:

**📄 Download PDF Report**

The generated PDF contains:

- Track Model metadata
- Input parameters
- EEI assessment
- Performance results
- Grade classifications
- Carpet performance map
- Hard Floor performance map
- Sound map (General Purpose cleaners)

---

## Saving Changes Back to the Team Database

After creating or modifying Track Models:

Click:

**💾 Download Updated Database**

This downloads the current version of:

`TrackModelDatabase.json`

including all newly created Track Models and revisions.

---

## Updating the Database on SharePoint

Navigate to:

**EEI Dashboard**

in SharePoint.

Replace the existing:

`TrackModelDatabase.json`

with the downloaded version.

This makes the latest Track Models available to the rest of the team.

---

## Recommended Workflow

### Before Starting Work

1. Open SharePoint
2. Download the latest database
3. Load the database into the Dashboard

### During Development

1. Load or create a Track Model
2. Modify parameters
3. Save a new revision when appropriate
4. Compare revisions if needed
5. Generate PDF reports if required

### When Finished

1. Download the updated database
2. Upload the updated database to SharePoint
3. Inform the team if significant changes have been added

---

## Important Notes

### Always Work From The Latest Database

Always download the latest database from SharePoint before beginning work.

This minimizes the risk of overwriting another user's revisions.

### Always Upload Updated Databases

Saving a Track Model only updates the database loaded into the current browser session.

Changes are not shared with other users until the updated database file is uploaded back to SharePoint.

### Avoid Simultaneous Editing

If multiple users download the database and make changes simultaneously:

User A downloads database
↓
User B downloads database
↓
User A uploads updated database
↓
User B uploads older version later

User B's upload will overwrite User A's changes.

When multiple team members are actively working, coordinate ownership of the database file to avoid conflicts.

### Revision Best Practice

Create a new revision whenever:

- Components change
- Performance data changes
- Test results change
- EEI calculations change

Do not overwrite an existing revision. Use the revision history to preserve design evolution and learning.
        """
    )

if st.session_state.loaded_track_model:

    loaded = st.session_state.loaded_track_model

    c1, c2 = st.columns([5, 1])

    with c1:

        st.success(
            f"📂 Loaded Track Model: "
            f"{loaded.get('track_model', '')} | "
            f"{loaded.get('revision', '')} | "
            f"{loaded.get('status', '')}"
        )

    with c2:

        if st.button(
            "Unload",
            key="top_unload"
        ):

            st.session_state.loaded_track_model = None

            st.rerun()

# =====================================================
# PRODUCT TYPE
# =====================================================

power_type = st.segmented_control(
    "Product Type",
    options=["Cordless", "Corded"],
    key="power_type"
)


cleaner_category = st.segmented_control(
    "Cleaner Category",
    options=[
        "General Purpose",
        "Hard Floor Only",
        "Carpet Only",
    ],
    key="cleaner_category",
)

carpet_active = cleaner_category != "Hard Floor Only"
hardfloor_active = cleaner_category != "Carpet Only"

# =====================================================
# POWER OVERRIDE
# =====================================================

override_power = st.checkbox("Total power input")

# =====================================================
# GENERAL SETTINGS
# =====================================================

with st.expander(
    "General Settings",
    expanded=True
):

    c1, c2, c3 = st.columns(3)

    with c1:

        nozzle_width = st.number_input(
            "Nozzle Width [mm]",
            step=1,
            key="nozzle_width"
        )

    with c2:

        if power_type == "Cordless":

            maintenance_power = st.number_input(
                "Maintenance Power [W]",
                step=0.1,
                key="maintenance_power"
            )

        else:

            maintenance_power = 0.0

            st.number_input(
                "Maintenance Power [W]",
                value=0.0,
                disabled=True
            )

    with c3:

        dcpm_power = st.number_input(
            "DCPM Power [W]",
            step=1,
            key="dcpm_power",
            disabled=override_power
        )
# =====================================================
# BATTERY
# =====================================================

if power_type == "Cordless":

    b1, b2 = st.columns(2)

    with b1:

        battery_efficiency = st.number_input(
            "Battery Efficiency",
            step=0.01,
            key="battery_efficiency",
            disabled=override_power
        )

    with b2:

        charger_efficiency = st.number_input(
            "Charger Efficiency",
            step=0.01,
            key="charger_efficiency",
            disabled=override_power
        )

else:

    battery_efficiency = 1.0
    charger_efficiency = 1.0
# =====================================================
# PERFORMANCE INPUTS
# =====================================================

p1, p2 = st.columns(2)

# =====================================================
# CARPET
# =====================================================

with p1:

    st.subheader("Carpet")

    mfu_carpet = st.slider(
        "MFU power Carpet [W]",
        0,
        750,
        key="mfu_carpet",
        disabled=override_power or not carpet_active
    )

    if power_type == "Cordless":

        nozzle_carpet = st.slider(
            "Nozzle power Carpet [W]",
            0,
            100,
            key="nozzle_carpet",
            disabled=override_power or not carpet_active
        )

    else:

        nozzle_carpet = 0

        st.slider(
            "Nozzle power Carpet [W]",
            0,
            100,
            value=0,
            disabled=True
        )

    clogging_carpet = (
        st.slider(
            "Clogging Carpet [%]",
            0,
            50,
            key="clogging_carpet",
            disabled=override_power or not carpet_active
        ) / 100
    )

    calculated_carpet_power = calculate_power(
        mfu_carpet,
        nozzle_carpet,
        dcpm_power,
        clogging_carpet,
        charger_efficiency,
        battery_efficiency,
    )

    if override_power:

        power_carpet = st.number_input(
            "Total Carpet Power [W]",
            value=int(round(calculated_carpet_power)),
            step=1,
        )

    else:

        power_carpet = calculated_carpet_power

    st.metric(
        "Total Carpet Power [W]",
        f"{power_carpet:.0f}"
    )

    dpu_carpet = (
        st.slider(
            "Dust Pick-Up on Carpet [%]",
            70,
            100,
            key="dpu_carpet",
            disabled=not carpet_active
        ) / 100
    )

    debris_carpet = (
        st.slider(
            "Debris Pick-Up Carpet [%]",
            45,
            100,
            key="debris_carpet",
            disabled=not carpet_active
        ) / 100
    )

# =====================================================
# HARD FLOOR
# =====================================================

with p2:

    st.subheader("Hard Floor")

    mfu_hardfloor = st.slider(
        "MFU power Hard Floor [W]",
        0,
        750,
        key="mfu_hardfloor",
        disabled=override_power or not hardfloor_active
    )

    if power_type == "Cordless":

        nozzle_hardfloor = st.slider(
            "Nozzle power Hard Floor [W]",
            0,
            100,
            key="nozzle_hardfloor",
            disabled=override_power or not hardfloor_active
        )

    else:

        nozzle_hardfloor = 0

        st.slider(
            "Nozzle power Hard Floor [W]",
            0,
            100,
            value=0,
            disabled=True
        )

    clogging_hardfloor = (
        st.slider(
            "Clogging Hard Floor [%]",
            0,
            50,
            key="clogging_hardfloor",
            disabled=override_power or not hardfloor_active
        ) / 100
    )

    calculated_hardfloor_power = calculate_power(
        mfu_hardfloor,
        nozzle_hardfloor,
        dcpm_power,
        clogging_hardfloor,
        charger_efficiency,
        battery_efficiency,
    )

    if override_power:

        power_hardfloor = st.number_input(
            "Total Hard Floor Power [W]",
            value=int(round(calculated_hardfloor_power)),
            step=1,
        )

    else:

        power_hardfloor = calculated_hardfloor_power

    st.metric(
        "Total Hard Floor Power [W]",
        f"{power_hardfloor:.0f}"
    )

    dpu_hardfloor = (
        st.slider(
            "Dust Pick-Up Hard Floor [%]",
            95,
            115,
            key="dpu_hardfloor",
            disabled=not hardfloor_active
        ) / 100
    )

    debris_hardfloor = (
        st.slider(
            "Debris Pick-Up Hard Floor [%]",
            45,
            100,
            key="debris_hardfloor",
            disabled=not hardfloor_active
        ) / 100
    )

# =====================================================
# SOUND
# =====================================================

s1, s2 = st.columns(2)

with s1:

    sound_carpet = st.number_input(
        "Sound Carpet [dBA]",
        step=1,
        key="sound_carpet",
        disabled=not carpet_active,
    )

with s2:

    sound_hardfloor = st.number_input(
        "Sound Hard Floor [dBA]",
        step=1,
        key="sound_hardfloor",
        disabled=not hardfloor_active,
    )

# =====================================================
# CALCULATIONS
# =====================================================

if cleaner_category == "General Purpose":

    eon = calculate_eon(
        power_carpet,
        power_hardfloor,
        nozzle_width,
    )

elif cleaner_category == "Hard Floor Only":

    eon = (
        power_hardfloor
        * 17.4
        / (0.5 * nozzle_width / 1000)
        / 3600
    )

else:  # Carpet Only

    eon = (
        power_carpet
        * 17.4
        / (0.5 * nozzle_width / 1000)
        / 3600
    )

eaux = calculate_eaux()

emaint = calculate_emaint(
    maintenance_power
)

ae = calculate_ae(
    eon,
    eaux,
    emaint,
)

cp_carpet = calculate_cp_carpet(
    dpu_carpet,
    debris_carpet
)

cp_hardfloor = calculate_cp_hardfloor(
    dpu_hardfloor,
    debris_hardfloor
)

cpgp = calculate_cpgp(
    cp_carpet,
    cp_hardfloor
)

if cleaner_category == "General Purpose":

    cp_meas = cpgp
    cp_min = (
    (0.9 * 0.70 + 0.1 * 0.45)*0.25
    +
    (0.9 * 0.95 + 0.1 * 0.45)*0.75
) 
elif cleaner_category == "Hard Floor Only":

    cp_meas = cp_hardfloor / 100

    cp_min = (
        0.9 * 0.95
        + 0.1 * 0.45
    )

else:

    cp_meas = cp_carpet / 100

    cp_min = (
        0.9 * 0.70
        + 0.1 * 0.45
    )

cp_factor = calculate_cp_factor(
    cp_meas,
    cp_min
)

eei = calculate_eei(
    ae,
    cp_factor
)

grade = energy_grade(
    eei
)

if cleaner_category == "General Purpose":

    sound_value = calculate_sound_gp(
        sound_carpet,
        sound_hardfloor
    )

elif cleaner_category == "Hard Floor Only":

    sound_value = sound_hardfloor

else:

    sound_value = sound_carpet
    
carpet_class = carpet_grade(cp_carpet)
hardfloor_class = hardfloor_grade(cp_hardfloor)
sound_class = sound_grade(sound_value)
eei_margin = eei_margins(eei)

eei_margin_pct = (
    eei_margin["to_worse"]
    / eei
    * 100
)
carpet_margin = carpet_margins(cp_carpet)
hardfloor_margin = hardfloor_margins(cp_hardfloor)
sound_margin = sound_margins(sound_value)

# =====================================================
# RESULTS
# =====================================================

st.header("Results")

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.metric(
        "EEI",
        f"{eei:.1f}"
    )

with k2:
    st.metric(
        "AE",
        f"{ae:.1f}"
    )

with k3:
    st.metric(
        "CP Factor",
        f"{cp_factor:.6f}"
    )

with k4:
    st.metric(
        "Energy Class",
        grade
    )
    
    st.caption(
    f"Category: {cleaner_category}"
    )

# =====================================================
# AE COMPLIANCE CHECK
# =====================================================

if ae > 36:

    st.error(
        f"❌ Annual Energy Consumption exceeds SAE limit. "
        f"AE = {ae:.1f} kWh/year (Limit = 36.0)"
    )

elif ae > 33:

    st.warning(
        f"⚠️ Annual Energy Consumption is approaching the SAE limit. "
        f"AE = {ae:.1f} kWh/year (Limit = 36.0)"
    )


# =====================================================
# PERFORMANCE VALUES
# =====================================================

st.subheader("Performance Values")

p1, p2, p3 = st.columns(3)

with p1:
    st.metric(
        "CP Carpet",
        f"{cp_carpet:.1f} %"
    )


with p2:
    st.metric(
        "CP Hard Floor",
        f"{cp_hardfloor:.1f} %",
    )

with p3:
    st.metric(
    "Sound Power",
    f"{sound_value:.1f} dBA",
    )

# =====================================================
# ENERGY LABEL RATING
# =====================================================

st.subheader("Energy Label Rating")

energy_grade_gauge(grade)

m1, m2 = st.columns(2)

with m1:

    st.metric(
        "Margin to worse grade",
        f"{eei_margin['to_worse']:.2f} ({eei_margin_pct:.0f}%)"
    )

with m2:

    if grade != "A":

        st.metric(
            "Improvement needed for better grade",
            f"{eei_margin['to_better']:.2f}"
        )


# =====================================================
# PERFORMANCE GRADES
# =====================================================

def grade_card_disabled(title, grade):

    st.markdown(
        f"""
        <div style="
            background:#d3d3d3;
            color:#666666;
            border-radius:12px;
            padding:20px;
            text-align:center;
            opacity:0.5;
        ">
            <div style="font-size:18px;">
                {title}
            </div>
            <div style="
                font-size:48px;
                font-weight:bold;
            ">
                {grade}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.subheader("Performance Grades")

g1, g2, g3 = st.columns(3)

with g1:

    if carpet_active:

        grade_card(
            "Carpet",
            carpet_class
        )

        st.caption(
            f"Margin to lower grade: {carpet_margin['to_worse']:.1f}"
        )

        if carpet_class != "A":

            st.caption(
                f"Needed for next grade: {carpet_margin['to_better']:.1f}"
            )

    else:

        grade_card_disabled(
            "Carpet",
            carpet_class
        )
        st.caption("Not applicable")
        
with g2:

    if hardfloor_active:

        grade_card(
            "Hard Floor",
            hardfloor_class
        )

        st.caption(
            f"Margin to lower grade: {hardfloor_margin['to_worse']:.1f}"
        )

        if hardfloor_class != "A":

            st.caption(
                f"Needed for next grade: {hardfloor_margin['to_better']:.1f}"
            )

    else:

        grade_card_disabled(
            "Hard Floor",
            hardfloor_class
        )
        st.caption("Not applicable")

with g3:

    grade_card(
        "Sound",
        sound_class
    )

    st.caption(
        f"Margin to worse grade: {sound_margin['to_worse']:.1f}"
    )

    if sound_class != "A":

        st.caption(
            f"Reduction needed for next grade: {sound_margin['to_better']:.1f} dBA"
        )

st.subheader("EEI Graph")

eei_fig = eei_scale(eei)

st.pyplot(
    eei_fig,
    use_container_width=True
)

# =====================================================
# PERFORMANCE MAPS
# =====================================================

st.header("Performance Maps")

carpet_fig = None
hardfloor_fig = None
sound_fig = None

if cleaner_category == "General Purpose":

    c1, c2 = st.columns(2)

    with c1:

        carpet_fig = performance_map(
            title="Carpet Performance Grade",

            current_x=dpu_carpet * 100,
            current_y=debris_carpet * 100,

            boundaries={
                "A": 81,
                "B": 77,
                "C": 72,
            },

            x_range=(70, 86),
            y_range=(45, 100),

            x_label="Dust Pick-Up [%]",
            y_label="Debris Pick-Up [%]",

            x_weight=0.9,
            y_weight=0.1,

            label_positions={
                "D": (71.0, 68),
                "C": (75.5, 68),
                "B": (79.8, 68),
                "A": (84.2, 68),
            },
        )

        st.pyplot(carpet_fig)

    with c2:

        hardfloor_fig = performance_map(
            title="Hard Floor Performance Grade",

            current_x=dpu_hardfloor * 100,
            current_y=debris_hardfloor * 100,

            boundaries={
                "A": 106,
                "B": 101,
                "C": 95,
            },

            x_range=(95, 115),
            y_range=(45, 100),

            x_label="Dust Pick-Up [%]",
            y_label="Debris Pick-Up [%]",

            x_weight=0.9,
            y_weight=0.1,

            label_positions={
                "D": (96.0, 68),
                "C": (101.0, 68),
                "B": (107.5, 68),
                "A": (112.5, 68),
            },
        )

        st.pyplot(hardfloor_fig)

elif cleaner_category == "Carpet Only":

    carpet_fig = performance_map(
        title="Carpet Performance Grade",

        current_x=dpu_carpet * 100,
        current_y=debris_carpet * 100,

        boundaries={
            "A": 81,
            "B": 77,
            "C": 72,
        },

        x_range=(70, 86),
        y_range=(45, 100),

        x_label="Dust Pick-Up [%]",
        y_label="Debris Pick-Up [%]",

        x_weight=0.9,
        y_weight=0.1,

        label_positions={
            "D": (71.0, 68),
            "C": (75.5, 68),
            "B": (79.8, 68),
            "A": (84.2, 68),
        },
    )

    st.pyplot(carpet_fig)

else:  # Hard Floor Only

    hardfloor_fig = performance_map(
        title="Hard Floor Performance Grade",

        current_x=dpu_hardfloor * 100,
        current_y=debris_hardfloor * 100,

        boundaries={
            "A": 106,
            "B": 101,
            "C": 95,
        },

        x_range=(95, 115),
        y_range=(45, 100),

        x_label="Dust Pick-Up [%]",
        y_label="Debris Pick-Up [%]",

        x_weight=0.9,
        y_weight=0.1,

        label_positions={
            "D": (96.0, 68),
            "C": (101.0, 68),
            "B": (107.5, 68),
            "A": (112.5, 68),
        },
    )

    st.pyplot(hardfloor_fig)

if cleaner_category == "General Purpose":

    st.subheader("Sound Performance Map")

    sound_fig = sound_map(
        sound_carpet,
        sound_hardfloor,
    )

    if sound_fig is not None:
        st.pyplot(sound_fig)

else:

    st.info(
        "Sound performance map is only applicable for General Purpose cleaners."
    )

st.divider()

st.subheader("Summary of Results")

st.markdown(
    f"""
**Energy Efficiency Index (EEI):** {eei:.1f}

**Annual Energy Consumption (AE):** {ae:.1f} kWh/a

**Carpet Cleaning Performance:** {cp_carpet:.1f} ({carpet_class})

**Hard Floor Cleaning Performance:** {cp_hardfloor:.1f} ({hardfloor_class})

**Sound Power:** {sound_value:.1f} dBA ({sound_class})

**CP Factor:** {cp_factor:.6f}
"""
)
# =====================================================
# TRACK MODEL INFORMATION
# =====================================================

st.subheader("Track Model Information")

with st.expander(
    "Track Model Information",
    expanded=True
):

    c1, c2, c3 = st.columns(3)

    with c1:

        track_model_name = st.text_input(
            "Track Model Name",
            key="tm_name"
        )

    with c2:

        revision = st.text_input(

            "Revision",

            key="tm_revision"

        )

    with c3:

        status = st.selectbox(
            "Status",
            [
                "Feasibility",
                "Prototype",
                "MP Sample",
                "Target",
            ],
            key="tm_status"
        )

    # --------------------------------

    c1, c2 = st.columns(2)

    with c1:

        platform = st.text_input(
            "Platform",
            key="tm_platform"
        )

    with c2:

        nozzle = st.text_input(
            "Nozzle",
            key="tm_nozzle"
        )
        

    # --------------------------------

    c1, c2 = st.columns(2)

    with c1:

        power_regulation = st.text_input(
            "Power Regulation",
            key="tm_power_regulation"
        )

    with c2:

        motor_fan_unit = st.text_input(
            "Motor Fan Unit",
            key="tm_mfu"
        )

    # --------------------------------

    c1, c2 = st.columns(2)

    with c1:

        hbt_system = st.text_input(
            "HBT System",
            key="tm_hbt"
        )

    with c2:

        bag_separation_system = st.text_input(
            "Bag / Separation System",
            key="tm_bag"
        )

    # --------------------------------

    c1, c2, c3 = st.columns(3)

    with c1:

        filter_system = st.text_input(
            "Filter",
            key="tm_filter"
        )

    with c2:

        battery_pack = st.text_input(
            "Battery Pack",
            key="tm_battery"
        )

    with c3:

        charger = st.text_input(
            "Charger",
            key="tm_charger"
        )

    # --------------------------------

    comments = st.text_area(
        "Comments",
        height=120,
        key="tm_comments"
    )

if cleaner_category == "General Purpose":

    st.subheader("Export")

    # =====================================================
    # GENERATE REPORT
    # =====================================================

    eei_fig = eei_scale(eei)

    eei_fig.savefig(
        "eei_scale.png",
        bbox_inches="tight"
    )

    if carpet_fig is not None:

        carpet_fig.savefig(
            "carpet_map.png",
            bbox_inches="tight"
        )

    if hardfloor_fig is not None:

        hardfloor_fig.savefig(
            "hardfloor_map.png",
            bbox_inches="tight"
        )

    if sound_fig is not None:

        sound_fig.savefig(
            "sound_map.png",
            bbox_inches="tight"
        )

    pdf_report = create_pdf_report(

        track_model_name=track_model_name,

        revision=revision,

        status=status,

        platform=platform,

        nozzle=nozzle,

        power_regulation=power_regulation,

        motor_fan_unit=motor_fan_unit,

        hbt_system=hbt_system,

        bag_separation_system=
            bag_separation_system,

        filter_system=
            filter_system,

        battery_pack=
            battery_pack,

        charger=
            charger,

        comments=comments,
        power_type=power_type,
        cleaner_category=cleaner_category,

        nozzle_width=nozzle_width,
        maintenance_power=maintenance_power,
        dcpm_power=dcpm_power,

        battery_efficiency=battery_efficiency,
        charger_efficiency=charger_efficiency,

        power_carpet=power_carpet,
        power_hardfloor=power_hardfloor,

        mfu_carpet=mfu_carpet,
        nozzle_carpet=nozzle_carpet,
        clogging_carpet=clogging_carpet,
        dpu_carpet=dpu_carpet,
        debris_carpet=debris_carpet,
        sound_carpet=sound_carpet,

        mfu_hardfloor=mfu_hardfloor,
        nozzle_hardfloor=nozzle_hardfloor,
        clogging_hardfloor=clogging_hardfloor,
        dpu_hardfloor=dpu_hardfloor,
        debris_hardfloor=debris_hardfloor,
        sound_hardfloor=sound_hardfloor,

        eei=eei,
        ae=ae,
        cp_factor=cp_factor,

        grade=grade,
        carpet_class=carpet_class,
        hardfloor_class=hardfloor_class,
        sound_class=sound_class,

        cp_carpet=cp_carpet,
        cp_hardfloor=cp_hardfloor,
        sound_gp=sound_value,
    )

    st.download_button(
        label="📄 Download PDF Report",
        data=pdf_report,
        file_name="e_label_report.pdf",
        mime="application/pdf"
    )

else:

    st.subheader("Export")

    st.info(
        "PDF reporting is currently available for General Purpose cleaners only."
    )

# =====================================================
# TRACK MODEL
# =====================================================

database_loaded = len(

    st.session_state.get(
        "shared_database",
        []
    )

) > 0

button_text = (

    "Save New Revision"

    if st.session_state.loaded_track_model

    else "Save Track Model"

)

if not database_loaded:

    st.warning(

        "Load a Track Model Database from the Database page before saving Track Models."

    )

if st.button(

    button_text,

    key="save_track_model",

    disabled=not database_loaded

):

    # -------------------------------
    # New revision
    # -------------------------------

    if st.session_state.loaded_track_model:

        loaded = st.session_state.loaded_track_model

        revision = next_revision(
            loaded["revision"]
        )

    ...


    # -------------------------------
    # Build model
    # -------------------------------

    track_model = build_track_model()

    if st.session_state.loaded_track_model:

        track_model["revision"] = revision

    # -------------------------------
    # Load database
    # -------------------------------

    track_models = st.session_state.get(
        "shared_database",
        []
    )

    # -------------------------------
    # Add model
    # -------------------------------

    track_models.append(track_model)
    
    st.session_state[
    "shared_database"
    ] = track_models
    # -------------------------------
    # Save database
    # -------------------------------

    with open(file_name, "w") as f:

        json.dump(
            track_models,
            f,
            indent=4
        )

    st.success(
        f"Saved: "
        f"{track_model['track_model']} "
        f"{track_model['revision']}"
    )

st.divider()


st.info(
    """
    Version 1.1.1 | Last updated: 2026-12-02

    Author: CS
    """
)