# track_model.py

import streamlit as st


def next_revision(revision):

    try:

        if revision.startswith("R"):

            return f"R{int(revision[1:]) + 1}"

    except:

        pass

    return "R1"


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

    # --------------------------------------
    # COMPONENT SOURCE CHECKBOXES
    # --------------------------------------
    # Loaded models should default to
    # existing database components.

    st.session_state["tm_platform_source"] = False
    st.session_state["tm_nozzle_source"] = False
    st.session_state["tm_power_regulation_source"] = False
    st.session_state["tm_mfu_source"] = False
    st.session_state["tm_hbt_source"] = False
    st.session_state["tm_bag_source"] = False
    st.session_state["tm_filter_source"] = False
    st.session_state["tm_battery_source"] = False
    st.session_state["tm_charger_source"] = False

    # --------------------------------------
    # REPAIRABILITY
    # --------------------------------------

    results = loaded.get(
        "results",
        {}
    )

    st.session_state[
        "repairability_assessment"
    ] = {

        "repairability_score":
            results.get(
                "repairability_score"
            ),

        "repairability_grade":
            results.get(
                "repairability_grade"
            ),

    }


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