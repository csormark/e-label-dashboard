import streamlit as st

st.title("📖 User Guide")

st.markdown(
    """
Welcome to the **Vacuum Cleaner E-Label Dashboard**.

This tool supports:

- E-Label calculations
- Repairability assessments
- Track Model creation and revision management
- Track Model comparison
- PDF report generation
- Team-based database management using SharePoint
"""
)
st.divider()

st.header("🚀 Quick Start")

st.info(
    """
1. Open the SharePoint database folder.
2. Download the latest TrackModelDatabase.json.
3. Open the Track Model Database page.
4. Load the database.
5. Create or load a Track Model.
6. Save Track Models or save new revisions.
7. Download the updated database.
8. Upload the updated database back to SharePoint.
"""
)

st.header("🗄️ Database Workflow")

with st.expander(
    "Loading the Track Model Database",
    expanded=True
):

    st.markdown(
        """
### Step 1

Open the **Track Model Database** page.

### Step 2

Click:

**📁 Open SharePoint Database Folder**

### Step 3

Download:

`TrackModelDatabase.json`

### Step 4

Upload the file using:

**Load Track Model Database**

When successful, the application will display:

`Database loaded: X Track Models`
"""
    )

with st.expander(
    "Saving the Updated Database"
):

    st.markdown(
        """
After creating or modifying Track Models:

### Step 1

Click:

**💾 Download Updated Database**

### Step 2

Save:

`TrackModelDatabase.json`

### Step 3

Upload the file back into the SharePoint folder.

This makes the latest Track Models available to the rest of the team.
"""
    )

st.header("🔄 Track Models & Revisions")

with st.expander(
    "Creating a New Track Model"
):

    st.markdown(
        """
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

- Product Type
- Cleaner Category
- Nozzle Width
- Maintenance Power
- General Electric Losses Carpet
- General Electric Losses Hard Floor
- Battery Efficiency
- Charger Efficiency
- Carpet Performance
- Hard Floor Performance
- Sound Performance

Review:

- EEI
- Energy Class
- Carpet Grade
- Hard Floor Grade
- Sound Grade

Click:

**Save Track Model**
"""
    )

with st.expander(
    "Loading a Track Model"
):

    st.markdown(
        """
Open the **Track Model Database** page.

Locate the desired Track Model.

Click:

**Load Track Model**

The Track Model becomes the active model and all metadata and input values are loaded into the Dashboard.

The active Track Model is marked with:

**📂**
"""
    )

with st.expander(
    "Creating a New Revision"
):

    st.markdown(
        """
Load an existing Track Model.

Modify:

- Components
- Input parameters
- Performance values
- Metadata
- Comments

Click:

**Save New Revision**

Revision numbering is handled automatically:

- R1 → R2
- R2 → R3
- R3 → R4

Earlier revisions remain available in the database.
"""
    )

with st.expander(
    "Latest Revision Filter"
):

    st.markdown(
        """
Enable:

**Show latest revisions only**

This filter displays only the latest revision of each Track Model in the database.

Disable the filter to show the complete revision history.
"""
    )

# =====================================================
# COMPARISON
# =====================================================

st.header("📊 Track Model Comparison")

with st.expander(
    "Comparing Track Models",
    expanded=True
):

    st.markdown(
        """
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

The Δ column highlights numerical differences between Track Models.

Typical use cases:

- Compare Track Models
- Compare revisions
- Evaluate component changes
- Evaluate EEI improvements
"""
    )

# =====================================================
# REPAIRABILITY
# =====================================================

st.header("🔧 Repairability Assessment")

with st.expander(
    "Using the Repairability Calculator",
    expanded=True
):

    st.markdown(
        """
Open:

**Repairability Calculator**

The calculator estimates the Repairability Score and Repairability Grade according to the proposed EU Energy Label methodology.

The assessment consists of:

- Disassembly Depth
- Fasteners
- Tools
- Repair Information
- Spare Parts Availability

The calculator provides:

- Repairability Score
- Repairability Grade
- Weighted Score Breakdown

with colour indicators showing strong and weak areas.
"""
    )

with st.expander(
    "Saving a Repairability Assessment"
):

    st.markdown(
        """
After completing the assessment, click:

**💾 Save Repairability Assessment**

This stores:

- Repairability Score
- Repairability Grade

for use in the Dashboard and Track Model Database.

A saved assessment can subsequently be attached to a Track Model when the Track Model is saved.
"""
    )

with st.expander(
    "Repairability Results in Track Models"
):

    st.markdown(
        """
When a Track Model is saved, the most recently saved Repairability Assessment is stored together with the Track Model.

The following values are saved:

- Repairability Score
- Repairability Grade

These values are displayed in:

- Dashboard
- Track Model Database
- Track Model Details
- Track Model Comparison
- Excel Export
"""
    )



# =====================================================
# PDF REPORTS
# =====================================================

st.header("📄 PDF Reports")

with st.expander(
    "Generating PDF Reports"
):

    st.markdown(
        """
Load or create a Track Model.

Navigate to:

**Export**

Click:

**📄 Download PDF Report**

The report contains:

- Track Model Information
- Input Parameters
- EEI Results
- Energy Classification
- Performance Grades
- EEI Margin
- Carpet Performance Map
- Hard Floor Performance Map
- Sound Map (General Purpose cleaners)
"""
    )

# =====================================================
# RECOMMENDED WORKFLOW
# =====================================================

st.header("✅ Recommended Workflow")

st.success(
    """
Before starting:

1. Download latest TrackModelDatabase.json
2. Load database into the application

During development:

3. Create or load a Track Model
4. Modify performance parameters
5. Complete Repairability Assessment (optional)
6. Save Repairability Assessment
7. Save new revisions when appropriate
8. Compare revisions if needed
9. Generate PDF reports if required

When finished:

10. Download updated database
11. Upload updated database to SharePoint
"""
)

# =====================================================
# TROUBLESHOOTING
# =====================================================

st.header("🛠️ Troubleshooting")

with st.expander(
    "Save Track Model button is disabled"
):

    st.markdown(
        """
No database has been loaded.

Open the Track Model Database page and load:

TrackModelDatabase.json
"""
    )

with st.expander(
    "No Track Models loaded"
):

    st.markdown(
        """
Load the latest:

TrackModelDatabase.json

from the SharePoint folder.
"""
    )

with st.expander(
    "Track Model not visible in Comparison page"
):

    st.markdown(
        """
Verify that the Track Model or revision has been saved successfully.

Newly saved Track Models are immediately available within the loaded database.
"""
    )

with st.expander(
    "Changes are not visible to other users"
):

    st.markdown(
        """
Changes are stored only in the current browser session until:

1. Download Updated Database
2. Upload the updated file to SharePoint

Other users will not see the changes until the database file has been updated in SharePoint.
"""
    )

with st.expander(
    "Multiple users editing simultaneously"
):

    st.markdown(
        """
Always start by downloading the latest database.

If two users download the database simultaneously and both upload updates later, the most recently uploaded file will overwrite previous changes.

Coordinate ownership of the database file when several users are actively working.
"""
    )

with st.expander(
    "Repairability Grade is missing"
):

    st.markdown(
        """
Open the Repairability Calculator.

Complete the assessment and click:

**💾 Save Repairability Assessment**

before saving the Track Model.

Only saved Repairability Assessments are attached to Track Models.
"""
    )

st.divider()

st.caption(
    "Vacuum Cleaner E-Label Dashboard | User Guide"
)