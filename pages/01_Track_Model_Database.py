import streamlit as st
import json
import os
import pandas as pd
from io import BytesIO

# =====================================================
# SESSION STATE
# =====================================================

if "loaded_track_model" not in st.session_state:
    st.session_state.loaded_track_model = None

# =====================================================
# HELPERS
# =====================================================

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
            f"background-color:{colors[val]};"
            f"color:white;"
            f"font-weight:bold"
        )

    return ""

def mini_grade_badge(grade):

    colors = {

        "A": "#00A651",
        "B": "#8BC34A",
        "C": "#FFD54F",
        "D": "#FF7043",
        "E": "#FFB74D",
        "F": "#FF7043",
        "G": "#D32F2F",

    }

    color = colors.get(
        grade,
        "#C0C0C0"
    )

    return f"""
    <div style="
        background:{color};
        color:white;
        width:32px;
        height:32px;
        border-radius:4px;
        display:flex;
        align-items:center;
        justify-content:center;
        font-weight:bold;
        margin:auto;
    ">
        {grade if grade else ""}
    </div>
    """

# =====================================================
# HEADER
# =====================================================

st.title("Track Model Database")

st.info(
    """
    Use the Dashboard page to load and update the database.
    The Database page is intended for browsing, loading,
    deleting and reviewing Track Models.
    """
)

# =====================================================
# DATABASE
# =====================================================

track_models = st.session_state.get(
    "shared_database",
    []
)

if len(track_models) > 0:

    loaded_model = st.session_state.loaded_track_model

    loaded_name = None

    if loaded_model:

        loaded_name = loaded_model.get(
            "track_model",
            ""
        )

    # -----------------------------------------
    # FILTERS
    # -----------------------------------------

    show_latest_only = st.checkbox(
        "Show latest revisions only",
        value=True
    )

    display_models = track_models

    if show_latest_only:

        latest_models = {}

        for tm in track_models:

            model_name = tm.get(
                "track_model",
                ""
            )

            revision = tm.get(
                "revision",
                "R1"
            )

            revision_number = 1

            try:

                revision_number = int(
                    revision.replace("R", "")
                )

            except:

                pass

            if (

                model_name not in latest_models

                or

                revision_number
                >
                latest_models[
                    model_name
                ][0]

            ):

                latest_models[
                    model_name
                ] = (

                    revision_number,

                    tm

                )

        display_models = [

            item[1]

            for item in latest_models.values()

        ]

    # -----------------------------------------
    # SUMMARY TABLE
    # -----------------------------------------

    summary_rows = []

    for tm in display_models:

        summary_rows.append({

            "Loaded":

            "📂"

            if tm.get("track_model") == loaded_name

            else "",

            "Track Model":

            tm.get("track_model", ""),

            "Platform":

            tm.get("platform", ""),

            "Status":

            tm.get("status", ""),

            "EEI":

            tm["results"]["energy_grade"],

            "Carpet":

            tm["results"]["carpet_grade"],

            "Hard Floor":

            tm["results"]["hardfloor_grade"],

            "Sound":

            tm["results"]["sound_grade"],

            "Repair":

            tm["results"].get("repairability_grade", ""),

            "Revision":

            tm.get("revision", ""),

            "Created":

            tm.get("created", ""),

            "Comments":

            tm.get("comments", ""),

        })

    df = pd.DataFrame(summary_rows)

    st.dataframe(

        df.style.map(

            grade_background,

            subset=[
                "EEI",
                "Carpet",
                "Hard Floor",
                "Sound",
                "Repair"
            ]

        ),

        hide_index=True,

        use_container_width=True,

    )

    st.markdown("---")

    st.subheader("Track Model Details")

    # -----------------------------------------
    # MODEL DETAILS
    # -----------------------------------------

    for i, tm in enumerate(display_models):

        with st.expander(

            f"{tm['track_model']} | "

            f"{tm['revision']} | "

            f"{tm['status']}"

        ):

            # =================================================
            # METADATA
            # =================================================

            st.markdown("### Metadata")

            metadata = {

                "Track Model":
                tm.get("track_model", ""),

                "Platform":
                tm.get("platform", ""),

                "Motor Fan Unit":
                tm.get("motor_fan_unit", ""),

                "Nozzle":
                tm.get("nozzle", ""),

                "Power Regulation":
                tm.get("power_regulation", ""),

                "HBT System":
                tm.get("hbt_system", ""),

                "Bag / Separation System":
                tm.get(
                    "bag_separation_system",
                    ""
                ),

                "Filter":
                tm.get("filter", ""),

                "Battery Pack":
                tm.get("battery_pack", ""),

                "Charger":
                tm.get("charger", ""),

                "Revision":
                tm.get("revision", ""),

                "Status":
                tm.get("status", ""),

                "Created":
                tm.get("created", ""),

                "Comments":
                tm.get("comments", "")

            }

            metadata_df = pd.DataFrame(
                metadata.items(),
                columns=["Parameter", "Value"]
            )

            st.dataframe(
                metadata_df,
                hide_index=True,
                use_container_width=True
            )

            # =================================================
            # RESULTS
            # =================================================

            st.markdown("### Results")

            results = tm.get(
                "results",
                {}
            )

            c1, c2, c3, c4, c5 = st.columns(5)

            with c1:

                st.markdown(
                    mini_grade_badge(
                        results.get(
                            "energy_grade",
                            ""
                        )
                    ),
                    unsafe_allow_html=True
                )

                st.caption("Energy")

            with c2:

                st.markdown(
                    mini_grade_badge(
                        results.get(
                            "carpet_grade",
                            ""
                        )
                    ),
                    unsafe_allow_html=True
                )

                st.caption("Carpet")

            with c3:

                st.markdown(
                    mini_grade_badge(
                        results.get(
                            "hardfloor_grade",
                            ""
                        )
                    ),
                    unsafe_allow_html=True
                )

                st.caption("Hard Floor")

            with c4:

                st.markdown(
                    mini_grade_badge(
                        results.get(
                            "sound_grade",
                            ""
                        )
                    ),
                    unsafe_allow_html=True
                )

                st.caption("Sound")

            with c5:

                st.markdown(
                    mini_grade_badge(
                        results.get(
                            "repairability_grade",
                            ""
                        )
                    ),
                    unsafe_allow_html=True
                )

                st.caption("Repair")

            results_rows = [

                ["EEI Grade",
                 results.get(
                     "energy_grade",
                     ""
                 )],

                ["Carpet Grade",
                 results.get(
                     "carpet_grade",
                     ""
                 )],

                ["Hard Floor Grade",
                 results.get(
                     "hardfloor_grade",
                     ""
                 )],

                ["Sound Grade",
                 results.get(
                     "sound_grade",
                     ""
                 )],

                ["Repairability Grade",
                 results.get(
                     "repairability_grade",
                     ""
                 )],

                ["Repairability Score",
                 results.get(
                     "repairability_score",
                     0
                 )],

                ["EEI",
                 round(
                     results.get(
                         "eei",
                         0
                     ),
                     1
                 )],

                ["AE",
                 round(
                     results.get(
                         "ae",
                         0
                     ),
                     1
                 )],

                ["CP Carpet",
                 round(
                     results.get(
                         "cp_carpet",
                         0
                     ),
                     1
                 )],

                ["CP Hard Floor",
                 round(
                     results.get(
                         "cp_hardfloor",
                         0
                     ),
                     1
                 )],

                ["CP Factor",
                 round(
                     results.get(
                         "cp_factor",
                         0
                     ),
                     6
                 )],

            ]

            results_df = pd.DataFrame(
                results_rows,
                columns=["Metric", "Value"]
            )

            st.dataframe(
                results_df,
                hide_index=True,
                use_container_width=True
            )

            # =================================================
            # INPUTS
            # =================================================

            st.markdown("### Inputs")

            inputs = tm.get(
                "inputs",
                {}
            )

            inputs_df = pd.DataFrame(
                [
                    [k, str(v)]
                    for k, v in inputs.items()
                ],
                columns=[
                    "Parameter",
                    "Value"
                ]
            )

            st.dataframe(
                inputs_df,
                hide_index=True,
                use_container_width=True
            )

            # =================================================
            # COMMENTS
            # =================================================

            comments = tm.get(
                "comments",
                ""
            )

            if comments:

                st.markdown(
                    "### Comments"
                )

                st.write(
                    comments
                )

            # =================================================
            # LOAD
            # =================================================

            if st.button(

                "Load Track Model",

                key=f"load_{i}"

            ):

                st.session_state[
                    "loaded_track_model"
                ] = tm

                st.session_state[
                    "model_just_loaded"
                ] = True

                st.success(
                    f"Loaded {tm['track_model']}"
                )

                st.rerun()

            # =================================================
            # DELETE
            # =================================================

            if st.button(

                "🗑 Delete Track Model",

                key=f"delete_{i}"

            ):

                track_models.remove(tm)

                st.session_state[
                    "shared_database"
                ] = track_models

                st.success(
                    "Track Model deleted."
                )

                st.rerun()

else:

    st.info(
        "No Track Models loaded."
    )

st.subheader(
    "Database Management"
)

st.subheader("Database")

st.link_button(
    "📁 Open SharePoint Database Folder",
    "https://electrolux.sharepoint.com/sites/EnergyLabelECODesignforVacuumCleaners/Shared%20Documents/Main%20site/EEI%20Dashboard"
)

uploaded_db = st.file_uploader(
    "Load Track Model Database",
    type=["json"]
)


if (

    uploaded_db

    and

    len(
        st.session_state[
            "shared_database"
        ]
    ) == 0

):

    track_models = json.load(
        uploaded_db
    )

    st.session_state[
        "shared_database"
    ] = track_models

    st.rerun()

    
database_json = json.dumps(

    st.session_state.get(
        "shared_database",
        []
    ),

    indent=4
)

st.download_button(

    label=
    "💾 Download Updated Database",

    data=database_json,

    file_name=
    "TrackModelDatabase.json",

    mime=
    "application/json",

    use_container_width=True,
)

# =====================================================
# EXPORT SELECTED TRACK MODELS
# =====================================================

st.subheader("📊 Export Track Models")

model_options = [

    f"{tm['track_model']} | {tm['revision']}"

    for tm in track_models

]

selected_models = st.multiselect(

    "Select Track Models to export",

    options=model_options,

)

if selected_models:

    export_rows = []

    for tm in track_models:

        model_id = (

            f"{tm['track_model']} | "

            f"{tm['revision']}"

        )

        if model_id in selected_models:

            row = {}

            # --------------------
            # Metadata
            # --------------------

            metadata_fields = [

                "track_model",

                "platform",

                "nozzle",

                "power_regulation",

                "motor_fan_unit",

                "hbt_system",

                "bag_separation_system",

                "filter",

                "battery_pack",

                "charger",

                "revision",

                "status",

                "created",

                "comments",

            ]

            for field in metadata_fields:

                row[field] = tm.get(
                    field,
                    ""
                )

            # --------------------
            # Results
            # --------------------

            for key, value in tm.get(
                "results",
                {}
            ).items():

                row[key] = value

            # --------------------
            # Inputs
            # --------------------

            for key, value in tm.get(
                "inputs",
                {}
            ).items():

                row[key] = value

            export_rows.append(row)

    export_df = pd.DataFrame(
        export_rows
    )

    excel_buffer = BytesIO()

    with pd.ExcelWriter(

        excel_buffer,

        engine="openpyxl"

    ) as writer:

        export_df.to_excel(

            writer,

            index=False,

            sheet_name="Track Models"

        )

    st.download_button(

        label=
        "📊 Download Selected Track Models",

        data=
        excel_buffer.getvalue(),

        file_name=
        "Selected_Track_Models.xlsx",

        mime=
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",

        use_container_width=True,

    )

# =====================================================
# EXPORT DATABASE TO EXCEL
# =====================================================

export_rows = []

for tm in track_models:

    row = {}

    # -----------------------------
    # Metadata
    # -----------------------------

    metadata_fields = [

        "track_model",

        "platform",

        "nozzle",

        "power_regulation",

        "motor_fan_unit",

        "hbt_system",

        "bag_separation_system",

        "filter",

        "battery_pack",

        "charger",

        "revision",

        "status",

        "created",

        "comments",

    ]

    for field in metadata_fields:

        row[field] = tm.get(
            field,
            ""
        )

    # -----------------------------
    # Results
    # -----------------------------

    results = tm.get(
        "results",
        {}
    )

    for key, value in results.items():

        row[key] = value

    # -----------------------------
    # Inputs
    # -----------------------------

    inputs = tm.get(
        "inputs",
        {}
    )

    for key, value in inputs.items():

        row[key] = value

    export_rows.append(row)

# =====================================================
# CREATE EXCEL FILE
# =====================================================

if len(export_rows) > 0:

    export_df = pd.DataFrame(
        export_rows
    )

    excel_buffer = BytesIO()

    with pd.ExcelWriter(

        excel_buffer,

        engine="openpyxl"

    ) as writer:

        export_df.to_excel(

            writer,

            sheet_name="Track Models",

            index=False

        )

    excel_data = (

        excel_buffer.getvalue()

    )

    st.download_button(

        label=
        "📊 Download Database as Excel",

        data=
        excel_data,

        file_name=
        "TrackModelDatabase.xlsx",

        mime=
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",

        use_container_width=True,

    )
