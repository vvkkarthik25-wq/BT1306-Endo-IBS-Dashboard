import os
import pandas as pd
import plotly.express as px
import py3Dmol
from stmol import showmol
import streamlit as st

st.set_page_config(
    page_title="Endo-IBS Drug Repurposing Dashboard | BT1306",
    page_icon="🧬",
    layout="wide",
)

# --- Header ---
st.title("Endometriosis + IBS Dual-Disease Drug Repurposing Dashboard")
st.caption(
    "BT1306 Product Development Project | Network Pharmacology & Molecular"
    " Docking"
)

# --- Top Metrics Row ---
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Shared Genes", "113")
c2.metric("STRING Cutoff", "0.700 (High)")
c3.metric("Hub Proteins", "Top 10")
c4.metric("DGIdb Approved Pairs", "560")
c5.metric("Best Docking Score", "-7.5 kcal/mol")

st.divider()

# --- Data ---
drug_data = [
    {
        "Rank": 1,
        "Category": "Top 5 Shortlist",
        "Drug": "CELECOXIB",
        "Hub Targets Hit": "CTNNB1, PIK3CA, STAT3",
        "Target Count": 3,
        "Max Interaction Score": 0.0296,
        "Drug Class": "Selective COX-2 inhibitor (NSAID)",
        "Notes": (
            "Hits 3 core hubs including STAT3 (neuroimmune pain driver). Lower"
            " gastric mucosal risk than non-selective NSAIDs; used for"
            " endometriosis pain, though GI monitoring is still needed in IBS."
        ),
    },
    {
        "Rank": 2,
        "Category": "Top 5 Shortlist",
        "Drug": "TRANILAST",
        "Hub Targets Hit": "TNF, TGFB1, TP53",
        "Target Count": 3,
        "Max Interaction Score": 0.0366,
        "Drug Class": "Mast-cell stabilizer & antifibrotic",
        "Notes": (
            "Hits 3 hubs including TNF and TGFB1. Mast cell activation and"
            " TGF-beta fibrosis drive both IBS visceral hypersensitivity and"
            " endometriosis pain. Strongest TGFB1 docking score (-7.4 kcal/mol)."
        ),
    },
    {
        "Rank": 3,
        "Category": "Top 5 Shortlist",
        "Drug": "PIRFENIDONE",
        "Hub Targets Hit": "TNF, TGFB1",
        "Target Count": 2,
        "Max Interaction Score": 0.2093,
        "Drug Class": "Antifibrotic / anti-inflammatory",
        "Notes": (
            "Highest non-chemo DGIdb score (0.2093 on TGFB1), relevant to"
            " fibrosis and pelvic adhesions in advanced endometriosis."
            " Trade-offs include GI upset and photosensitivity."
        ),
    },
    {
        "Rank": 4,
        "Category": "Top 5 Shortlist",
        "Drug": "ETANERCEPT",
        "Hub Targets Hit": "TNF, NFKB1",
        "Target Count": 2,
        "Max Interaction Score": 0.0452,
        "Drug Class": "Anti-TNF biologic (DMARD)",
        "Notes": (
            "Targets two primary neuroimmune inflammation hubs (TNF, NFKB1)."
            " Injectable recombinant fusion protein (~102.5 kDa)—excluded from"
            " small-molecule cavity docking."
        ),
    },
    {
        "Rank": 5,
        "Category": "Top 5 Shortlist",
        "Drug": "METFORMIN",
        "Hub Targets Hit": "PIK3CA, EGFR",
        "Target Count": 2,
        "Max Interaction Score": 0.0087,
        "Drug Class": "Antidiabetic (AMPK activator)",
        "Notes": (
            "Safe, low-cost oral drug modulating PIK3CA/AKT pathways and"
            " inflammatory cytokines. Active research interest in endometriosis"
            " lesion regression and gut crosstalk."
        ),
    },
    {
        "Rank": 0,
        "Category": "Caution / Benchmark",
        "Drug": "ASPIRIN",
        "Hub Targets Hit": "TNF, TGFB1, PIK3CA, TP53, NFKB1",
        "Target Count": 5,
        "Max Interaction Score": 0.0148,
        "Drug Class": "Non-selective NSAID",
        "Notes": (
            "Highest non-chemo target count (5), but unsuitable as chronic"
            " primary therapy due to GI bleeding risk and potential IBS flares."
        ),
    },
    {
        "Rank": 0,
        "Category": "Caution / Benchmark",
        "Drug": "SIROLIMUS",
        "Hub Targets Hit": "PIK3CA, EGFR, TP53, AKT1",
        "Target Count": 4,
        "Max Interaction Score": 0.0276,
        "Drug Class": "Immunosuppressant (mTOR inhibitor)",
        "Notes": (
            "Validates the PIK3CA/AKT/mTOR axis, but systemic"
            " immunosuppression is generally too aggressive for routine chronic"
            " pain."
        ),
    },
    {
        "Rank": 0,
        "Category": "Bonus / Adjunct",
        "Drug": "RESVERATROL",
        "Hub Targets Hit": "TP53, AKT1, NFKB1",
        "Target Count": 3,
        "Max Interaction Score": 0.0205,
        "Drug Class": "Dietary polyphenol",
        "Notes": (
            "Lower potency than prescription drugs, safe oral adjunct targeting"
            " inflammatory and stress-response hubs."
        ),
    },
    {
        "Rank": 0,
        "Category": "Bonus / Adjunct",
        "Drug": "QUERCETIN",
        "Hub Targets Hit": "PIK3CA, EGFR, NFKB1",
        "Target Count": 3,
        "Max Interaction Score": 0.0105,
        "Drug Class": "Dietary polyphenol",
        "Notes": (
            "Lower potency than prescription drugs, safe adjunct with"
            " anti-inflammatory properties."
        ),
    },
    {
        "Rank": 0,
        "Category": "Positive Control",
        "Drug": "PENTOXIFYLLINE",
        "Hub Targets Hit": "TNF",
        "Target Count": 1,
        "Max Interaction Score": 0.0179,
        "Drug Class": "Oral immunomodulator",
        "Notes": (
            "Tested in clinical trials for endometriosis-associated pain;"
            " validates TNF targeting in this pipeline."
        ),
    },
]

df = pd.DataFrame(drug_data)

docking_data = pd.DataFrame([
    {
        "Pair": "Celecoxib + CTNNB1",
        "Drug": "CELECOXIB",
        "Target": "CTNNB1",
        "PDB ID": "1JDH",
        "PubChem CID": "2662",
        "Pocket": "C1",
        "Vina Score (kcal/mol)": -7.5,
        "Cavity Volume (Å³)": 522,
        "Center (x,y,z)": "-3, 14, 50",
        "Size (x,y,z)": "22, 22, 22",
        "Image": "celecoxib_ctnnb1.jpg",
    },
    {
        "Pair": "Tranilast + TGFB1",
        "Drug": "TRANILAST",
        "Target": "TGFB1",
        "PDB ID": "5VQP",
        "PubChem CID": "5282230",
        "Pocket": "C1",
        "Vina Score (kcal/mol)": -7.4,
        "Cavity Volume (Å³)": 1585,
        "Center (x,y,z)": "101, 40, 59",
        "Size (x,y,z)": "24, 24, 24",
        "Image": "tranilast_tgfb1.jpg",
    },
    {
        "Pair": "Pirfenidone + TGFB1",
        "Drug": "PIRFENIDONE",
        "Target": "TGFB1",
        "PDB ID": "5VQP",
        "PubChem CID": "40632",
        "Pocket": "C1",
        "Vina Score (kcal/mol)": -6.1,
        "Cavity Volume (Å³)": 1585,
        "Center (x,y,z)": "101, 40, 59",
        "Size (x,y,z)": "18, 26, 18",
        "Image": "pirfenidone_tgfb1.jpg",
    },
])

hub_data = pd.DataFrame({
    "Hub Gene": [
        "TP53",
        "EGFR",
        "PIK3CA",
        "TNF",
        "AKT1",
        "NFKB1",
        "MYC",
        "TGFB1",
        "STAT3",
        "CTNNB1",
    ],
    "DGIdb Total Interactions": [
        472,
        329,
        294,
        138,
        109,
        106,
        90,
        61,
        53,
        48,
    ],
})

# --- Sidebar Filters ---
st.sidebar.header("Filter Candidates")
selected_cats = st.sidebar.multiselect(
    "Drug Category",
    options=df["Category"].unique().tolist(),
    default=df["Category"].unique().tolist(),
)
min_targets = st.sidebar.slider("Minimum Hub Targets Hit", 1, 5, 1)

filtered_df = df[
    (df["Category"].isin(selected_cats)) & (df["Target Count"] >= min_targets)
]

# --- Tabs ---
tab1, tab2, tab3, tab4 = st.tabs([
    "Candidate Rankings",
    "Molecular Docking & 3D View",
    "Hub Gene Landscape",
    "Methodology & Limitations",
])

with tab1:
  col_left, col_right = st.columns([3.5, 1.5])
  with col_left:
    st.subheader("Shortlisted & Benchmark Drugs")
    st.dataframe(
        filtered_df[[
            "Category",
            "Drug",
            "Target Count",
            "Max Interaction Score",
            "Hub Targets Hit",
            "Drug Class",
        ]],
        use_container_width=True,
        hide_index=True,
    )
  with col_right:
    st.subheader("Multi-Target Hub Coverage")
    fig_bar = px.bar(
        filtered_df.sort_values("Target Count", ascending=True),
        x="Target Count",
        y="Drug",
        color="Category",
        orientation="h",
        height=380,
    )
    fig_bar.update_layout(
        margin=dict(l=10, r=10, t=20, b=10), legend=dict(orientation="h", y=-0.25)
    )
    st.plotly_chart(fig_bar, use_container_width=True)

  st.subheader("Clinical Reality & Repurposing Notes")
  for _, row in filtered_df.iterrows():
    with st.expander(
        f"**{row['Drug']}** — {row['Category']} ({row['Target Count']} targets"
        f" | Max Score: {row['Max Interaction Score']})"
    ):
      st.write(f"**Targets:** `{row['Hub Targets Hit']}`")
      st.write(f"**Class:** {row['Drug Class']}")
      st.write(f"**Assessment:** {row['Notes']}")

with tab2:
  st.subheader("CB-Dock2 Structure-Based Blind Docking Results")
  col_d1, col_d2 = st.columns([3, 2])
  with col_d1:
    st.dataframe(
        docking_data.drop(columns=["Image"]),
        use_container_width=True,
        hide_index=True,
    )
    st.caption(
        "Note: Etanercept (TNF biologic, ~102.5 kDa) was excluded from"
        " small-molecule docking. In TGFB1 (5VQP) Pocket C1, Tranilast (-7.4"
        " kcal/mol) outperformed Pirfenidone (-6.1 kcal/mol) by 1.3 kcal/mol."
    )
  with col_d2:
    fig_dock = px.bar(
        docking_data.sort_values("Vina Score (kcal/mol)", ascending=False),
        x="Vina Score (kcal/mol)",
        y="Pair",
        orientation="h",
        text="Vina Score (kcal/mol)",
        color="Vina Score (kcal/mol)",
        color_continuous_scale="Teal_r",
        height=280,
    )
    fig_dock.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_dock, use_container_width=True)

  st.divider()
  st.subheader("Interactive 3D Target Protein Viewer (Live RCSB PDB)")
  selected_pair = st.selectbox(
      "Choose a drug–target complex to inspect:",
      docking_data["Pair"].tolist(),
  )
  row_sel = docking_data[docking_data["Pair"] == selected_pair].iloc[0]

  v_col1, v_col2 = st.columns([3, 2])
  with v_col1:
    view = py3Dmol.view(query=f"pdb:{row_sel['PDB ID']}")
    view.setStyle({"cartoon": {"color": "spectrum"}})
    view.addSurface(py3Dmol.VDW, {"opacity": 0.45, "color": "white"})
    view.spin(True)
    view.zoomTo()
    showmol(view, height=450, width=700)
    st.caption(
        f"Live spinning 3D structure of **{row_sel['Target']}** (PDB:"
        f" `{row_sel['PDB ID']}`). Drag to rotate, scroll to zoom."
    )

  with v_col2:
    st.markdown(f"### {row_sel['Pair']}")
    st.write(f"**Best Vina Score:** `{row_sel['Vina Score (kcal/mol)']} kcal/mol`")
    st.write(f"**Top Pocket:** `{row_sel['Pocket']}` ({row_sel['Cavity Volume (Å³)']} Å³)")
    st.write(f"**Docking Center (x,y,z):** `{row_sel['Center (x,y,z)']}`")
    if os.path.exists(row_sel["Image"]):
      st.image(row_sel["Image"], caption=f"CB-Dock2 pose: {row_sel['Pair']}")
    else:
      st.info(
          f"Tip: Upload `{row_sel['Image']}` to your GitHub repo to display"
          " your exact CB-Dock2 docked ligand screenshot here."
      )

with tab3:
  st.subheader("DGIdb Total Drug-Gene Interactions per Top 10 Hub Protein")
  fig_hub = px.bar(
      hub_data.sort_values("DGIdb Total Interactions", ascending=True),
      x="DGIdb Total Interactions",
      y="Hub Gene",
      orientation="h",
      text="DGIdb Total Interactions",
      color="DGIdb Total Interactions",
      color_continuous_scale="Blues",
  )
  fig_hub.update_layout(margin=dict(l=10, r=10, t=20, b=10))
  st.plotly_chart(fig_hub, use_container_width=True)
  st.info(
      "Note: High interaction counts for TP53 (472), EGFR (329), and PIK3CA"
      " (294) largely reflect oncology drug databases—which is why clinical"
      " reality filtering was applied to exclude cytotoxic chemotherapy."
  )

with tab4:
  st.markdown("""
    ### Computational Pipeline Summary
    1. **Target Collection (GeneCards):** Retrieved ~548 protein-coding genes each for Endometriosis and IBS using top Relevance Score filters.
    2. **Overlap Analysis (Excel `COUNTIF`):** Identified **113 shared genes** linking neuroimmune, inflammatory, and visceral pain pathways.
    3. **PPI Network (STRING):** Built interaction network at **0.700 high confidence** (disconnected nodes hidden).
    4. **Hub Gene Ranking (Cytoscape):** Analyzed undirected network degree to isolate the **Top 10 Hub Proteins**.
    5. **Drug Repurposing (DGIdb):** Screened 1,700 total drug-gene interactions → filtered to **560 FDA-approved interactions** → removed antineoplastic/chemotherapy agents.
    6. **Molecular Docking (CB-Dock2):** Blind-docked top 3 small-molecule pairs (`Celecoxib + CTNNB1`, `Tranilast + TGFB1`, `Pirfenidone + TGFB1`).

    ### Honest Limitations
    * **Oncology Bias:** Databases heavily over-represent cancer drugs for hubs like `TP53`, `PIK3CA`, and `EGFR`.
    * **Biologics & Cavity Docking:** `Etanercept` (~102.5 kDa fusion protein) requires protein–protein docking rather than small-molecule cavity docking.
    * **No Template Match:** CB-Dock2 reported no existing templates, so scores are structure-based blind docking predictions (`CurPocket + AutoDock Vina`).
    * **Computational Only:** Requires experimental validation (in-vitro assays, MD simulations under future scope, and clinical studies).
    """)
