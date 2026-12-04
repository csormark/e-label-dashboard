import streamlit as st
import json
import os
import pandas as pd

# =====================================================
# HELPER FUNCTIONS
# =====================================================

def format_difference(a, b):

    if (
        isinstance(a, (int, float))
        and
        isinstance(b, (int, float))
    ):

        diff = b - a

        if abs(diff) >= 10:

            return f"{diff:+.0f}"

        return f"{diff:+.1f}"

    return ""

def delta_style(metric, a, b):

    if not isinstance(a, (int, float)):

        return ""

    GREEN = "#00A651"
    RED = "#D32F2F"
    BLACK = "#000000"

    # Lower is better

    if metric in [

        "EEI",

        "AE",

        "Sound"

    ]:

        if b < a:

            return (
                f"color:{GREEN};"
                f"font-weight:bold"
            )

        elif b > a:

            return (
                f"color:{RED};"
                f"font-weight:bold"
            )

        else:

            return (
                f"color:{BLACK};"
                f"font-weight:bold"
            )

    # Higher is better

    if metric in [

        "CP Carpet",

        "CP Hard Floor",

        "CP Factor"

    ]:

        if b > a:

            return (
                f"color:{GREEN};"
                f"font-weight:bold"
            )

        elif b < a:

            return (
                f"color:{RED};"
                f"font-weight:bold"
            )

        else:

            return (
                f"color:{BLACK};"
                f"font-weight:bold"
            )

    return ""
# =====================================================
# HEADER
# =====================================================

st.title("Track Model Comparison")

# =====================================================
# LOAD DATABASE
# =====================================================

track_models = st.session_state.get(
    "shared_database",
    []
)

if len(track_models) == 0:

    st.info(
        "No Track Model Database loaded."
    )

    st.stop()

if len(track_models) < 2:

    st.info(
        "At least two Track Models are required."
    )

    st.stop()


# =====================================================
# MODEL SELECTION
# =====================================================

model_names = [

    f"{tm['track_model']} | "
    f"{tm['revision']}"

    for tm in track_models
]

c1, c2 = st.columns(2)

with c1:

    model_a_name = st.selectbox(
        "Model A",
        model_names,
        key="model_a"
    )

with c2:

    model_b_name = st.selectbox(
        "Model B",
        model_names,
        index=min(
            1,
            len(model_names) - 1
        ),
        key="model_b"
    )

# =====================================================
# GET MODELS
# =====================================================

model_a = next(

    tm for tm in track_models

    if f"{tm['track_model']} | "
       f"{tm['revision']}"

    == model_a_name
)

model_b = next(

    tm for tm in track_models

    if f"{tm['track_model']} | "
       f"{tm['revision']}"

    == model_b_name
)

# =====================================================
# METADATA
# =====================================================

st.subheader("Metadata")

metadata_rows = [

    [
        "Track Model",
        model_a.get("track_model", ""),
        model_b.get("track_model", "")
    ],

    [
        "Platform",
        model_a.get("platform", ""),
        model_b.get("platform", "")
    ],

    [
        "Nozzle",
        model_a.get("nozzle", ""),
        model_b.get("nozzle", "")
    ],

    [
        "Power Regulation",
        model_a.get("power_regulation", ""),
        model_b.get("power_regulation", "")
    ],

    [
        "Motor Fan Unit",
        model_a.get("motor_fan_unit", ""),
        model_b.get("motor_fan_unit", "")
    ],

    [
        "HBT System",
        model_a.get("hbt_system", ""),
        model_b.get("hbt_system", "")
    ],

    [
        "Bag / Separation System",
        model_a.get("bag_separation_system", ""),
        model_b.get("bag_separation_system", "")
    ],

    [
        "Filter",
        model_a.get("filter", ""),
        model_b.get("filter", "")
    ],

    [
        "Battery Pack",
        model_a.get("battery_pack", ""),
        model_b.get("battery_pack", "")
    ],

    [
        "Charger",
        model_a.get("charger", ""),
        model_b.get("charger", "")
    ],

    [
        "Revision",
        model_a.get("revision", ""),
        model_b.get("revision", "")
    ],

    [
        "Status",
        model_a.get("status", ""),
        model_b.get("status", "")
    ],

    [
        "Created",
        model_a.get("created", ""),
        model_b.get("created", "")
    ],

    [
        "Comments",
        model_a.get("comments", ""),
        model_b.get("comments", "")
    ],
]

metadata_df = pd.DataFrame(

    metadata_rows,

    columns=[
        "Parameter",
        "Model A",
        "Model B"
    ]
)

st.dataframe(
    metadata_df,
    hide_index=True,
    use_container_width=True
)

# =====================================================
# RESULTS
# =====================================================

st.subheader("Results")

results_a = model_a["results"]
results_b = model_b["results"]


def delta_style(metric, a, b):

    GREEN = "#00A651"
    RED = "#D32F2F"
    BLACK = "#000000"

    if not isinstance(a, (int, float)):

        return f"color:{BLACK}"

    # Lower is better

    if metric in [

        "EEI",

        "AE",

        "Sound",

    ]:

        if b < a:

            return (
                f"color:{GREEN};"
                f"font-weight:bold"
            )

        elif b > a:

            return (
                f"color:{RED};"
                f"font-weight:bold"
            )

        else:

            return (
                f"color:{BLACK};"
                f"font-weight:bold"
            )

    # Higher is better

    if metric in [

        "CP Carpet",

        "CP Hard Floor",

        "CP Factor",

    ]:

        if b > a:

            return (
                f"color:{GREEN};"
                f"font-weight:bold"
            )

        elif b < a:

            return (
                f"color:{RED};"
                f"font-weight:bold"
            )

        else:

            return (
                f"color:{BLACK};"
                f"font-weight:bold"
            )

    return ""


results_rows = [

    [
        "EEI Grade",
        results_a["energy_grade"],
        results_b["energy_grade"],
        ""
    ],

    [
        "Carpet Grade",
        results_a["carpet_grade"],
        results_b["carpet_grade"],
        ""
    ],

    [
        "Hard Floor Grade",
        results_a["hardfloor_grade"],
        results_b["hardfloor_grade"],
        ""
    ],

    [
        "Sound Grade",
        results_a["sound_grade"],
        results_b["sound_grade"],
        ""
    ],

    [
        "EEI",
        round(results_a["eei"], 1),
        round(results_b["eei"], 1),
        format_difference(
            results_a["eei"],
            results_b["eei"]
        )
    ],

    [
        "AE",
        round(results_a["ae"], 1),
        round(results_b["ae"], 1),
        format_difference(
            results_a["ae"],
            results_b["ae"]
        )
    ],

    [
        "CP Carpet",
        round(results_a["cp_carpet"], 1),
        round(results_b["cp_carpet"], 1),
        format_difference(
            results_a["cp_carpet"],
            results_b["cp_carpet"]
        )
    ],

    [
        "CP Hard Floor",
        round(results_a["cp_hardfloor"], 1),
        round(results_b["cp_hardfloor"], 1),
        format_difference(
            results_a["cp_hardfloor"],
            results_b["cp_hardfloor"]
        )
    ],

    [
        "CP Factor",
        round(results_a["cp_factor"], 6),
        round(results_b["cp_factor"], 6),
        format_difference(
            results_a["cp_factor"],
            results_b["cp_factor"]
        )
    ],

]

results_df = pd.DataFrame(

    results_rows,

    columns=[

        "Metric",

        "Model A",

        "Model B",

        "Δ"

    ]

)


def color_delta(row):

    return [

        "",

        "",

        "",

        delta_style(

            row["Metric"],

            row["Model A"],

            row["Model B"]

        )

    ]


styled_results = results_df.style.apply(

    color_delta,

    axis=1

)

st.dataframe(

    styled_results,

    hide_index=True,

    use_container_width=True

)
# =====================================================
# INPUTS
# =====================================================

st.subheader("Input Comparison")

inputs_a = model_a["inputs"]
inputs_b = model_b["inputs"]

all_keys = sorted(

    set(inputs_a.keys())

    |

    set(inputs_b.keys())
)

input_rows = []

for key in all_keys:

    value_a = inputs_a.get(key, "")
    value_b = inputs_b.get(key, "")

    if isinstance(value_a, float):
        value_a = round(value_a, 1)

    if isinstance(value_b, float):
        value_b = round(value_b, 1)

    input_rows.append(
        [
            key,
            value_a,
            value_b,
            format_difference(
                value_a,
                value_b
            )
        ]
    )

inputs_df = pd.DataFrame(

    input_rows,

    columns=[
        "Parameter",
        "Model A",
        "Model B",
        "Δ"
    ]
)

st.dataframe(
    inputs_df,
    hide_index=True,
    use_container_width=True
)