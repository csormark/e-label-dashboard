import streamlit as st
import pandas as pd
from io import BytesIO


st.title("🔧 Repairability Calculator")



# =====================================================
# HELPERS
# =====================================================

def repairability_grade_color(grade):

    colors = {

        "A": "#00A651",

        "B": "#8BC34A",

        "C": "#FFD54F",

        "D": "#FF7043",

    }

    return colors.get(
        grade,
        "#808080"
    )

def category_indicator(score):

    if score >= 4:

        return "🟢"

    elif score >= 3:

        return "🟡"

    else:

        return "🔴"


# =====================================================
# SCORING TABLES
# =====================================================


FASTENER_SCORE = {
    "Reusable": 5,
    "Resupplied": 3,
    "Removable": 1,
}

TOOL_SCORE = {
    "Without tools": 5,
    "Basic tools": 4,
    "Supplied tools": 3,
    "Commercially available": 1,
}

INFO_SCORE = {
    "High": 5,
    "Mid": 3,
    "Low": 1,
}

SPARE_PART_SCORE = {
    "High": 5,
    "Mid": 3,
    "Low": 1,
}

# =====================================================
# DISASSEMBLY DEPTH SCORING
# =====================================================

def disassembly_score(steps):

    if steps <= 3:

        return 5

    elif steps <= 6:

        return 4

    elif steps <= 12:

        return 3

    elif steps <= 18:

        return 2

    else:

        return 1

# =====================================================
# DISASSEMBLY DEPTH
# =====================================================

st.header("Disassembly Depth (DD)")

st.caption(
    "Enter the number of disassembly steps required to access each critical component."
)

col1, col2 = st.columns(2)

with col1:

    dd_sm_steps = st.number_input(

        "Suction Motor Steps",

        min_value=1,

        value=3,

    )

    dd_dr_steps = st.number_input(

        "Dust Receptacle Steps",

        min_value=1,

        value=3,

    )

    dd_epb_steps = st.number_input(

        "Main Electronic Power Board Steps",

        min_value=1,

        value=3,

    )

with col2:

    dd_pb_steps = st.number_input(

        "Electromechanical Power Button Steps",

        min_value=1,

        value=3,

    )

    dd_pss_steps = st.number_input(

        "Power Supply System Steps",

        min_value=1,

        value=3,

    )

# -----------------------------------------------------
# CALCULATE INDIVIDUAL SCORES
# -----------------------------------------------------

dd_sm = disassembly_score(
    dd_sm_steps
)

dd_dr = disassembly_score(
    dd_dr_steps
)

dd_epb = disassembly_score(
    dd_epb_steps
)

dd_pb = disassembly_score(
    dd_pb_steps
)

dd_pss = disassembly_score(
    dd_pss_steps
)

# -----------------------------------------------------
# AVERAGE SCORE
# -----------------------------------------------------

dd_score = (

    dd_sm

    + dd_dr

    + dd_epb

    + dd_pb

    + dd_pss

) / 5

# -----------------------------------------------------
# DISPLAY SCORING TABLE
# -----------------------------------------------------

with st.expander(
    "Show Disassembly Depth Scoring"
):

    st.markdown(
        """
| Steps Required | Score |
|----------------|--------|
| ≤ 3 | 5 |
| ≤ 6 | 4 |
| ≤ 12 | 3 |
| ≤ 18 | 2 |
| > 18 | 1 |
"""
    )

# -----------------------------------------------------
# SHOW RESULTS
# -----------------------------------------------------

score_df = pd.DataFrame(

    [

        [

            "Suction Motor",

            dd_sm_steps,

            dd_sm

        ],

        [

            "Dust Receptacle",

            dd_dr_steps,

            dd_dr

        ],

        [

            "Main Electronic Power Board",

            dd_epb_steps,

            dd_epb

        ],

        [

            "Electromechanical Power Button",

            dd_pb_steps,

            dd_pb

        ],

        [

            "Power Supply System",

            dd_pss_steps,

            dd_pss

        ],

    ],

    columns=[

        "Component",

        "Steps",

        "Score",

    ],

)

st.dataframe(

    score_df,

    hide_index=True,

    use_container_width=True,

)

st.metric(

    "Average DD Score",

    round(
        dd_score,
        2
    )

)
# =====================================================
# FASTENERS
# =====================================================

st.header("Fasteners (F)")

col1, col2 = st.columns(2)

with col1:

    f_sm = st.selectbox(
        "Suction Motor Fastener",
        FASTENER_SCORE.keys()
    )

    f_dr = st.selectbox(
        "Dust Receptacle Fastener",
        FASTENER_SCORE.keys()
    )

    f_eps = st.selectbox(
        "Main Electronic Power Board Fastener",
        FASTENER_SCORE.keys()
    )

with col2:

    f_mpb = st.selectbox(
        "Electromechanical Power Button Fastener",
        FASTENER_SCORE.keys()
    )

    f_pss = st.selectbox(
        "Power Supply System Fastener",
        FASTENER_SCORE.keys()
    )

f_score = (

    FASTENER_SCORE[f_sm]
    + FASTENER_SCORE[f_dr]
    + FASTENER_SCORE[f_eps]
    + FASTENER_SCORE[f_mpb]
    + FASTENER_SCORE[f_pss]

) / 5

# =====================================================
# TOOLS
# =====================================================

st.header("Tools (T)")

col1, col2 = st.columns(2)

with col1:

    t_sm = st.selectbox(
        "Suction Motor Tools",
        TOOL_SCORE.keys()
    )

    t_dr = st.selectbox(
        "Dust Receptacle Tools",
        TOOL_SCORE.keys()
    )

    t_eps = st.selectbox(
        "Main Electronic Power Board Tools",
        TOOL_SCORE.keys()
    )

with col2:

    t_mpb = st.selectbox(
        "Electromechanical Power Button Tools",
        TOOL_SCORE.keys()
    )

    t_pss = st.selectbox(
        "Power Supply System Tools",
        TOOL_SCORE.keys()
    )

t_score = (

    TOOL_SCORE[t_sm]
    + TOOL_SCORE[t_dr]
    + TOOL_SCORE[t_eps]
    + TOOL_SCORE[t_mpb]
    + TOOL_SCORE[t_pss]

) / 5

# =====================================================
# REPAIR INFORMATION
# =====================================================

st.header("Repair Information")

ri_choice = st.selectbox(

    "Repair Information",

    INFO_SCORE.keys()

)

ri_score = INFO_SCORE[ri_choice]

# =====================================================
# SPARE PARTS
# =====================================================

st.header("Spare Parts")

sp_choice = st.selectbox(

    "Spare Parts Availability",

    SPARE_PART_SCORE.keys()

)

sp_score = SPARE_PART_SCORE[sp_choice]

# =====================================================
# FINAL SCORE
# =====================================================

repairability_score = (

    0.35 * dd_score
    + 0.15 * f_score
    + 0.15 * t_score
    + 0.20 * ri_score
    + 0.15 * sp_score

)

# =====================================================
# GRADE
# =====================================================

if repairability_score >= 4:

    repairability_grade = "A"

elif repairability_score >= 3:

    repairability_grade = "B"

elif repairability_score >= 2:

    repairability_grade = "C"

else:

    repairability_grade = "D"


# =====================================================
# WEIGHTED SCORE BREAKDOWN
# =====================================================

st.header("Weighted Score Breakdown")

dd_contribution = 0.35 * dd_score
f_contribution = 0.15 * f_score
t_contribution = 0.15 * t_score
ri_contribution = 0.20 * ri_score
sp_contribution = 0.15 * sp_score

breakdown_df = pd.DataFrame(

    [

        [

            category_indicator(dd_score),

            "Disassembly Depth",

            round(dd_score, 2),

            round(dd_contribution, 2)

        ],

        [

            category_indicator(f_score),

            "Fasteners",

            round(f_score, 2),

            round(f_contribution, 2)

        ],

        [

            category_indicator(t_score),

            "Tools",

            round(t_score, 2),

            round(t_contribution, 2)

        ],

        [

            category_indicator(ri_score),

            "Repair Information",

            round(ri_score, 2),

            round(ri_contribution, 2)

        ],

        [

            category_indicator(sp_score),

            "Spare Parts",

            round(sp_score, 2),

            round(sp_contribution, 2)

        ],

    ],

    columns=[

        "",

        "Category",

        "Score",

        "Weighted Contribution"

    ]

)

st.dataframe(

    breakdown_df,

    hide_index=True,

    use_container_width=True

)


# =====================================================
# RESULTS
# =====================================================

st.markdown("---")

col1, col2 = st.columns(2)

with col1:

    st.markdown(
        f"""
        <div style="
            border:1px solid #cccccc;
            border-radius:10px;
            padding:15px;
            text-align:center;
        ">
            <div style="
                font-size:14px;
                color:#666666;
            ">
                Repairability Score
            </div>
            <div style="
                font-size:36px;
                font-weight:bold;
            ">
                {repairability_score:.2f}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


with col2:

    grade_color = repairability_grade_color(
        repairability_grade
    )

    st.markdown(
        f"""
        <div style="
            background-color:{grade_color};
            color:white;
            font-size:36px;
            font-weight:bold;
            text-align:center;
            padding:15px;
            border-radius:10px;
        ">
            {repairability_grade}
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("---")

# =====================================================
# STORE RESULTS FOR TRACK MODELS
# =====================================================

if st.button(
    "💾 Save Repairability Assessment",
    key="save_repairability"
):

    st.session_state[
        "repairability_assessment"
    ] = {

        # -----------------------------------
        # DISASSEMBLY DEPTH INPUTS
        # -----------------------------------

        "dd_sm_steps": dd_sm_steps,

        "dd_dr_steps": dd_dr_steps,

        "dd_epb_steps": dd_epb_steps,

        "dd_pb_steps": dd_pb_steps,

        "dd_pss_steps": dd_pss_steps,

        # -----------------------------------
        # DISASSEMBLY DEPTH SCORES
        # -----------------------------------

        "dd_sm": dd_sm,

        "dd_dr": dd_dr,

        "dd_epb": dd_epb,

        "dd_pb": dd_pb,

        "dd_pss": dd_pss,

        # -----------------------------------
        # FASTENERS
        # -----------------------------------

        "f_sm": f_sm,

        "f_dr": f_dr,

        "f_eps": f_eps,

        "f_mpb": f_mpb,

        "f_pss": f_pss,

        # -----------------------------------
        # TOOLS
        # -----------------------------------

        "t_sm": t_sm,

        "t_dr": t_dr,

        "t_eps": t_eps,

        "t_mpb": t_mpb,

        "t_pss": t_pss,

        # -----------------------------------
        # REPAIR INFORMATION
        # -----------------------------------

        "ri_choice": ri_choice,

        # -----------------------------------
        # SPARE PARTS
        # -----------------------------------

        "sp_choice": sp_choice,

        # -----------------------------------
        # CATEGORY SCORES
        # -----------------------------------

        "dd_score": dd_score,

        "f_score": f_score,

        "t_score": t_score,

        "ri_score": ri_score,

        "sp_score": sp_score,

        # -----------------------------------
        # WEIGHTED CONTRIBUTIONS
        # -----------------------------------

        "dd_contribution": dd_contribution,

        "f_contribution": f_contribution,

        "t_contribution": t_contribution,

        "ri_contribution": ri_contribution,

        "sp_contribution": sp_contribution,

        # -----------------------------------
        # FINAL RESULT
        # -----------------------------------

        "repairability_score":
            repairability_score,

        "repairability_grade":
            repairability_grade,

    }

# =====================================================
# EXPORT REPAIRABILITY ASSESSMENT
# =====================================================

repairability_data = st.session_state.get(
    "repairability_assessment",
    {}
)

if not repairability_data:

    st.info(
        "Save a Repairability Assessment to enable export."
    )

else:

    st.header("📊 Export")

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        # =================================================
        # SUMMARY
        # =================================================

        summary_df = pd.DataFrame(

            [

                [
                    "Repairability Grade",
                    repairability_data.get(
                        "repairability_grade",
                        ""
                    )
                ],

                [
                    "Repairability Score",
                    round(
                        repairability_data.get(
                            "repairability_score",
                            0
                        ),
                        2
                    )
                ],

                [
                    "Disassembly Depth Score",
                    round(
                        repairability_data.get(
                            "dd_score",
                            0
                        ),
                        2
                    )
                ],

                [
                    "Fastener Score",
                    round(
                        repairability_data.get(
                            "f_score",
                            0
                        ),
                        2
                    )
                ],

                [
                    "Tool Score",
                    round(
                        repairability_data.get(
                            "t_score",
                            0
                        ),
                        2
                    )
                ],

                [
                    "Repair Information Score",
                    round(
                        repairability_data.get(
                            "ri_score",
                            0
                        ),
                        2
                    )
                ],

                [
                    "Spare Parts Score",
                    round(
                        repairability_data.get(
                            "sp_score",
                            0
                        ),
                        2
                    )
                ],

            ],

            columns=[
                "Metric",
                "Value"
            ]

        )

        summary_df.to_excel(
            writer,
            sheet_name="Summary",
            index=False
        )

        # =================================================
        # DISASSEMBLY DEPTH
        # =================================================

        dd_df = pd.DataFrame(

            [

                [
                    "Suction Motor",
                    repairability_data.get(
                        "dd_sm_steps",
                        ""
                    ),
                    repairability_data.get(
                        "dd_sm",
                        ""
                    )
                ],

                [
                    "Dust Receptacle",
                    repairability_data.get(
                        "dd_dr_steps",
                        ""
                    ),
                    repairability_data.get(
                        "dd_dr",
                        ""
                    )
                ],

                [
                    "Main Electronic Power Board",
                    repairability_data.get(
                        "dd_epb_steps",
                        ""
                    ),
                    repairability_data.get(
                        "dd_epb",
                        ""
                    )
                ],

                [
                    "Electromechanical Power Button",
                    repairability_data.get(
                        "dd_pb_steps",
                        ""
                    ),
                    repairability_data.get(
                        "dd_pb",
                        ""
                    )
                ],

                [
                    "Power Supply System",
                    repairability_data.get(
                        "dd_pss_steps",
                        ""
                    ),
                    repairability_data.get(
                        "dd_pss",
                        ""
                    )
                ],

            ],

            columns=[
                "Component",
                "Disassembly Steps",
                "Score"
            ]

        )

        dd_df.to_excel(
            writer,
            sheet_name="Disassembly Depth",
            index=False
        )

        # =================================================
        # FASTENERS
        # =================================================

        fastener_df = pd.DataFrame(

            [

                ["Suction Motor",
                 repairability_data.get("f_sm", "")],

                ["Dust Receptacle",
                 repairability_data.get("f_dr", "")],

                ["Main Electronic Power Board",
                 repairability_data.get("f_ebs", "")],

                ["Electromechanical Power Button",
                 repairability_data.get("f_mpb", "")],

                ["Power Supply System",
                 repairability_data.get("f_pss", "")],

            ],

            columns=[
                "Component",
                "Assessment"
            ]

        )

        fastener_df.to_excel(
            writer,
            sheet_name="Fasteners",
            index=False
        )

        # =================================================
        # TOOLS
        # =================================================

        tools_df = pd.DataFrame(

            [

                ["Suction Motor",
                 repairability_data.get("t_sm", "")],

                ["Dust Receptacle",
                 repairability_data.get("t_dr", "")],

                ["Main Electronic Power Board",
                 repairability_data.get("t_ebs", "")],

                ["Electromechanical Power Button",
                 repairability_data.get("t_mpb", "")],

                ["Power Supply System",
                 repairability_data.get("t_pss", "")],

            ],

            columns=[
                "Component",
                "Assessment"
            ]

        )

        tools_df.to_excel(
            writer,
            sheet_name="Tools",
            index=False
        )

        # =================================================
        # INFORMATION
        # =================================================

        info_df = pd.DataFrame(

            [

                [

                    "Repair Information",

                    repairability_data.get(
                        "ri_choice",
                        ""
                    )

                ],

                [

                    "Spare Parts Availability",

                    repairability_data.get(
                        "sp_choice",
                        ""
                    )

                ],

            ],

            columns=[
                "Category",
                "Assessment"
            ]

        )

        info_df.to_excel(
            writer,
            sheet_name="Information",
            index=False
        )

    st.download_button(

        label="📊 Download Repairability Assessment",

        data=excel_buffer.getvalue(),

        file_name="Repairability_Assessment.xlsx",

        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",

        use_container_width=True

    )