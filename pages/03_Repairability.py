import streamlit as st
import pandas as pd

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

    f_ebs = st.selectbox(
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
    + FASTENER_SCORE[f_ebs]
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

    t_ebs = st.selectbox(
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
    + TOOL_SCORE[t_ebs]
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

        "repairability_score":
            repairability_score,

        "repairability_grade":
            repairability_grade,

        "dd_score":
            dd_score,

        "f_score":
            f_score,

        "t_score":
            t_score,

        "ri_score":
            ri_score,

        "sp_score":
            sp_score,

    }

    st.success(
        "Repairability assessment saved."
    )


repairability_data = st.session_state.get(
    "repairability_assessment"
)

if repairability_data:

    st.write(
        "Score:",
        repairability_data[
            "repairability_score"
        ]
    )

    st.write(
        "Grade:",
        repairability_data[
            "repairability_grade"
        ]
    )
