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
    Image,
)
from reportlab.lib.styles import (
    getSampleStyleSheet
)

from datetime import datetime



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

    general_electric_losses_carpet,

    general_electric_losses_hardfloor,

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
    
    repairability_score,
    
    repairability_grade,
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
        [
            "Electric Losses Carpet",
            f"{general_electric_losses_carpet:.0f} W"
        ],

        ["", ""],

        ["MFU Hard Floor", f"{mfu_hardfloor:.0f} W"],
        ["Nozzle Hard Floor", f"{nozzle_hardfloor:.0f} W"],
        [
            "Electric Losses Hard Floor",
            f"{general_electric_losses_hardfloor:.0f} W"
        ],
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

        [
            "Repairability Grade",
            repairability_grade
            if repairability_grade
            else "-"
        ],

        [
            "Repairability Score",
            (
                f"{repairability_score:.2f}"
                if repairability_score is not None
                else "-"
            )
        ],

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

            # Energy Class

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

            # Repairability Grade

            (
                "BACKGROUND",
                (1, 2),
                (1, 2),
                report_grade_color(
                    repairability_grade
                )
            ),

            (
                "TEXTCOLOR",
                (1, 2),
                (1, 2),
                colors.white
            ),

            (
                "FONTNAME",
                (1, 2),
                (1, 2),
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
