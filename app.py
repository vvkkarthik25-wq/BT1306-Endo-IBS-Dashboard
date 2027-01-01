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
    "BT1306 Product Development Project | Network Pharmacology, Clinical"
    " Filtering & Validated Blind Docking"
)

# --- Top Metrics Row ---
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Shared Genes", "113")
c2.metric("STRING Cutoff", "0.700 (High)")
c3.metric("Hub Proteins", "Top 10")
c4.metric("DGIdb Approved Pairs", "560")
c5.metric("Best Candidate Score", "-7.5 kcal/mol")

st.divider()

# --- Color Map for Categories ---
CATEGORY_COLORS = {
    "Top 5 Shortlist": "#2A9D8F",
    "Caution / Benchmark": "#E76F51",
    "Bonus / Adjunct": "#8AB17D",
    "Positive Control": "#6C8EAD",
}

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
            " Control docking on its true target COX-2 (3LN1) scored -11.6"
            " kcal/mol vs. -7.5 kcal/mol on CTNNB1—suggesting any CTNNB1 link"
            " is likely indirect pathway modulation rather than direct binding."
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
            " endometriosis pain. Strongest candidate docking score on TGFB1"
            " Pocket C1 (-7.4 kcal/mol vs. Caffeine decoy -4.2 kcal/mol)."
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
            "Highest non-chemo DGIdb score (0.2093 on TGFB1), ranked 3rd due to"
            " lower hub coverage (2 vs. 3) and GI/photosensitivity trade-offs."
            " Clinically known for reducing TGF-beta signalling rather than"
            " direct binding to TGFB1 itself."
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
        "Role": "Candidate",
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
        "Role": "Candidate",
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
        "Role": "Candidate",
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

validation_data = pd.DataFrame([
    {
        "Pair": "Celecoxib + COX-2 (3LN1)",
        "Type": "Positive Control",
        "PDB ID": "3LN1",
        "Pocket": "C5 (active site)",
        "Vina Score (kcal/mol)": -11.6,
        "Note": "True native target (~6 Å from crystal CEL); gap vs. CTNNB1 is 4.1 kcal/mol.",
    },
    {
        "Pair": "Celecoxib + CTNNB1 (1JDH)",
        "Type": "Candidate",
        "PDB ID": "1JDH",
        "Pocket": "C1",
        "Vina Score (kcal/mol)": -7.5,
        "Note": "2.9 kcal/mol stronger than Caffeine in C1 (-4.6).",
    },
    {
        "Pair": "Tranilast + TGFB1 (5VQP)",
        "Type": "Candidate",
        "PDB ID": "5VQP",
        "Pocket": "C1",
        "Vina Score (kcal/mol)": -7.4,
        "Note": "3.2 kcal/mol stronger than Caffeine in C1 (-4.2).",
    },
    {
        "Pair": "Pirfenidone + TGFB1 (5VQP)",
        "Type": "Candidate",
        "PDB ID": "5VQP",
        "Pocket": "C1",
        "Vina Score (kcal/mol)": -6.1,
        "Note": "Similar size to Caffeine; 1.9 kcal/mol stronger than C1 decoy (-4.2).",
    },
    {
        "Pair": "Caffeine + CTNNB1 (1JDH)",
        "Type": "Decoy Control",
        "PDB ID": "1JDH",
        "Pocket": "C1 (top C5: -4.8)",
        "Vina Score (kcal/mol)": -4.6,
        "Note": "Generic flat-ring decoy matching old C1 (-3, 14, 50).",
    },
    {
        "Pair": "Caffeine + TGFB1 (5VQP)",
        "Type": "Decoy Control",
        "PDB ID": "5VQP",
        "Pocket": "C1 (top C3: -5.3)",
        "Vina Score (kcal/mol)": -4.2,
        "Note": "Generic flat-ring decoy matching old C1 (101, 40, 59).",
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
    "Molecular Docking & Controls",
    "Hub Gene Landscape",
    "Methodology & Limitations",
])

with tab1:
  col_left, col_right = st.columns([3, 2])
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
        width="stretch",
        hide_index=True,
    )
    st.caption(
        "Ranking note: Top 5 shortlist ordering reflects multi-target hub"
        " coverage and clinical suitability rather than raw DGIdb score alone"
        " (e.g., Pirfenidone has the highest non-chemo score at 0.2093 but is"
        " ranked 3rd due to covering 2 hubs instead of 3 and GI/photosensitivity"
        " trade-offs)."
    )
  with col_right:
    st.subheader("Hub Coverage by Drug")
    fig_bar = px.bar(
        filtered_df.sort_values("Target Count", ascending=True),
        x="Target Count",
        y="Drug",
        color="Category",
        color_discrete_map=CATEGORY_COLORS,
        orientation="h",
        height=390,
    )
    fig_bar.update_layout(
        yaxis_title=None,
        margin=dict(l=10, r=10, t=20, b=10),
        legend=dict(orientation="h", y=-0.22, title=None),
    )
    st.plotly_chart(fig_bar, width="stretch")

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
        docking_data.drop(columns=["Image", "Role"]),
        width="stretch",
        hide_index=True,
    )
    st.caption(
        "Etanercept (TNF biologic, ~102.5 kDa) was excluded from small-molecule"
        " cavity docking. In TGFB1 (5VQP) Pocket C1, Tranilast (-7.4 kcal/mol)"
        " outperformed Pirfenidone (-6.1 kcal/mol) by 1.3 kcal/mol."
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
        height=260,
    )
    fig_dock.update_layout(
        yaxis_title=None,
        margin=dict(l=10, r=10, t=20, b=10),
    )
    st.plotly_chart(fig_dock, width="stretch")

  st.divider()
  st.subheader("Validation Controls (Positive & Decoy Benchmarks)")
  col_v1, col_v2 = st.columns([3, 2])
  with col_v1:
    st.dataframe(
        validation_data,
        width="stretch",
        hide_index=True,
    )
    st.caption(
        "Positive control: Celecoxib re-docked into COX-2 (PDB 3LN1, Chain A"
        " removed CEL) hit -11.6 kcal/mol in C5 (~6 Å from crystal ligand). Both"
        " TGFB1 and CTNNB1 candidates beat Caffeine decoys in matching C1"
        " pockets, though Celecoxib on CTNNB1 (-7.5) remains 4.1 kcal/mol weaker"
        " than on COX-2."
    )
  with col_v2:
    fig_val = px.bar(
        validation_data.sort_values("Vina Score (kcal/mol)", ascending=False),
        x="Vina Score (kcal/mol)",
        y="Pair",
        color="Type",
        color_discrete_map={
            "Positive Control": "#264653",
            "Candidate": "#2A9D8F",
            "Decoy Control": "#A8A8A8",
        },
        orientation="h",
        text="Vina Score (kcal/mol)",
        height=310,
    )
    fig_val.update_layout(
        yaxis_title=None,
        margin=dict(l=10, r=10, t=20, b=10),
        legend=dict(orientation="h", y=-0.25, title=None),
    )
    st.plotly_chart(fig_val, width="stretch")

  st.divider()
  st.subheader("Interactive 3D Target Protein Viewer (RCSB PDB)")
  view_option = st.selectbox(
      "Choose a structure to inspect:",
      [
          "Celecoxib + COX-2 Positive Control (PDB: 3LN1, Chain A + CEL)",
          "Celecoxib + CTNNB1 (PDB: 1JDH)",
          "Tranilast + TGFB1 (PDB: 5VQP)",
          "Pirfenidone + TGFB1 (PDB: 5VQP)",
      ],
  )
  show_surface = st.checkbox("Show translucent VDW surface (slower)", value=False)

  v_col1, v_col2 = st.columns([3, 2])
  with v_col1:
    if "3LN1" in view_option:
      view = py3Dmol.view(query="pdb:3LN1")
      view.setStyle({"chain": "B"}, {})
      view.setStyle({"chain": "A"}, {"cartoon": {"color": "spectrum"}})
      view.setStyle(
          {"chain": "A", "resn": "CEL"},
          {"stick": {"radius": 0.25, "colorscheme": "greenCarbon"}},
      )
      view.addStyle(
          {"chain": "A", "within": {"distance": 4.5, "sel": {"chain": "A", "resn": "CEL"}}},
          {"stick": {"radius": 0.12}},
      )
      if show_surface:
        view.addSurface(
            py3Dmol.VDW, {"opacity": 0.35, "color": "white"}, {"chain": "A"}
        )
      view.zoomTo({"chain": "A", "resn": "CEL"})
      showmol(view, height=450, width=700)
      st.caption(
          "Chain A of COX-2 (`3LN1`) with native **Celecoxib (`CEL`)** shown"
          " as thick sticks and active-site residues within 4.5 Å as thin"
          " sticks. Chain B hidden for clarity."
      )
    else:
      pdb_id = "1JDH" if "1JDH" in view_option else "5VQP"
      view = py3Dmol.view(query=f"pdb:{pdb_id}")
      view.setStyle({"cartoon": {"color": "spectrum"}})
      if show_surface:
        view.addSurface(py3Dmol.VDW, {"opacity": 0.35, "color": "white"})
      view.zoomTo()
      showmol(view, height=450, width=700)
      st.caption(
          f"Bare crystal structure of **`{pdb_id}`** (no native drug-like"
          " ligand present in PDB). Drag to rotate, scroll to zoom."
      )

  with v_col2:
    if "3LN1" in view_option:
      st.markdown("### Celecoxib + COX-2 (`3LN1`)")
      st.write("**Role:** Positive Control (Native Active Site)")
      st.write("**CB-Dock2 Vina Score:** `-11.6 kcal/mol` (Pocket C5)")
      st.write("**Crystal Check:** Native `CEL` sits ~6 Å from C5 center.")
    else:
      key = view_option.split(" (")[0]
      row_sel = docking_data[docking_data["Pair"] == key].iloc[0]
      st.markdown(f"### {row_sel['Pair']}")
      st.write(f"**Best Vina Score:** `{row_sel['Vina Score (kcal/mol)']} kcal/mol`")
      st.write(
          f"**Top Pocket:** `{row_sel['Pocket']}`"
          f" ({row_sel['Cavity Volume (Å³)']} Å³)"
      )
      st.write(f"**Docking Center (x,y,z):** `{row_sel['Center (x,y,z)']}`")
      if os.path.exists(row_sel["Image"]):
        st.image(row_sel["Image"], caption=f"CB-Dock2 pose: {row_sel['Pair']}")
      else:
        st.write(
            "Static CB-Dock2 pose screenshot not bundled in this repository;"
            " refer to docking coordinates above."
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
  fig_hub.update_layout(
      yaxis_title=None,
      margin=dict(l=10, r=10, t=20, b=10),
  )
  st.plotly_chart(fig_hub, width="stretch")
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
    6. **Molecular Docking & Controls (CB-Dock2):** Blind-docked top 3 small-molecule pairs alongside a **COX-2 positive control (`3LN1`)** and **Caffeine decoy controls** in `1JDH` and `5VQP`.

    ### Honest Limitations & Structural Notes
    * **Target Structure Constraints:** Neither candidate crystal structure contains a native drug-like ligand, so classic redocking was impossible. **`1JDH`** is a beta-catenin/TCF4 protein–protein complex (pockets are surface dents), and **`5VQP`** is latent pro-TGF-β1 (contains only `NAG` sugar units with no established small-molecule drug pocket).
    * **Mechanism Nuance (`Pirfenidone`):** Pirfenidone is clinically known for **reducing TGF-β signalling** broadly, not necessarily for binding directly to TGFB1 itself.
    * **Template-Based Self-Match (FitDock):** For `3LN1`, CB-Dock2's FitDock module returned `-12.3 kcal/mol` using `3LN1` itself as a template (identity `1.0`, RMSD `0.0`). Because that copy is circular and FitDock scores aren't comparable to Vina, only **structure-based CurPocket + Vina scores** (`-11.6 kcal/mol`) are reported as the control.
    * **Control Comparison:** Celecoxib scores **`-11.6 kcal/mol`** on its real target COX-2 (`3LN1`, C5) vs. **`-7.5 kcal/mol`** on CTNNB1 (`1JDH`, C1)—a **4.1 kcal/mol gap** indicating that the CTNNB1 link is likely indirect pathway modulation rather than tight direct binding. Both `Tranilast` (`-7.4`) and `Pirfenidone` (`-6.1`) beat the `Caffeine` decoy in `TGFB1` Pocket C1 (`-4.2`, top C3: `-5.3`), suggesting modest signal above background.
    * **Oncology Bias & Dry-Lab Scope:** Databases heavily over-represent cancer drugs for hubs like `TP53`, `PIK3CA`, and `EGFR`. `Etanercept` (~102.5 kDa biologic) requires protein–protein docking rather than small-molecule cavity docking. All outputs are **hypothesis-generating** and require experimental validation (MD simulations under future scope, followed by in-vitro/clinical testing).
    """)
