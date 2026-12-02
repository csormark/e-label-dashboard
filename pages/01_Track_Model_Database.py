import streamlit as st
import json
import os
import pandas as pd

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

# =====================================================
# HEADER
# =====================================================

st.title("Track Model Database")

# =====================================================
# DATABASE
# =====================================================

file_name = "TrackModelDatabase.json"

if os.path.exists(file_name):

    with open(file_name, "r") as f:
        track_models = json.load(f)

    if len(track_models) > 0:

        loaded_model = st.session_state.loaded_track_model

        loaded_name = None

        if loaded_model:
            loaded_name = loaded_model.get(
                "track_model",
                ""
            )

        summary_rows = []

        for tm in track_models:

            summary_rows.append({

                "Loaded":
                    "✅"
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
                    "Sound"
                ]
            ),
            hide_index=True,
            use_container_width=True,
        )

        st.markdown("---")

        st.subheader("Track Model Details")

        for i, tm in enumerate(track_models):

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

                results = tm.get("results", {})

                results_rows = [

                    [
                        "EEI Grade",
                        results.get(
                            "energy_grade",
                            ""
                        )
                    ],

                    [
                        "Carpet Grade",
                        results.get(
                            "carpet_grade",
                            ""
                        )
                    ],

                    [
                        "Hard Floor Grade",
                        results.get(
                            "hardfloor_grade",
                            ""
                        )
                    ],

                    [
                        "Sound Grade",
                        results.get(
                            "sound_grade",
                            ""
                        )
                    ],

                    [
                        "EEI",
                        round(
                            results.get("eei", 0),
                            1
                        )
                    ],

                    [
                        "AE",
                        round(
                            results.get("ae", 0),
                            1
                        )
                    ],

                    [
                        "CP Carpet",
                        round(
                            results.get(
                                "cp_carpet",
                                0
                            ),
                            1
                        )
                    ],

                    [
                        "CP Hard Floor",
                        round(
                            results.get(
                                "cp_hardfloor",
                                0
                            ),
                            1
                        )
                    ],

                    [
                        "CP Factor",
                        round(
                            results.get(
                                "cp_factor",
                                0
                            ),
                            6
                        )
                    ],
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
                    inputs.items(),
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

                    track_models.pop(i)

                    with open(
                        file_name,
                        "w"
                    ) as f:

                        json.dump(
                            track_models,
                            f,
                            indent=4
                        )

                    st.success(
                        "Track Model deleted."
                    )

                    st.rerun()

    else:

        st.info(
            "No Track Models saved yet."
        )

else:

    st.info(
        "No Track Model database found."
    )