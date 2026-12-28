import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Endo-IBS Drug Repurposing Dashboard | BT1306",
    page_icon="🧬",
    layout="wide",
)

# --- Header ---
st.title("Endometriosis + IBS Dual-Disease Drug Repurposing Dashboard")
st.caption(
    "BT1306 Product Development Project | Network Pharmacology Targeting Shared Neuroimmune & Pain Pathways"
)

# --- Top Metrics Row ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Shared Genes (GeneCards)", "113")
c2.metric("STRING Network Cutoff", "0.700 (High)")
c3.metric("Hub Proteins Ranked", "Top 10")
c4.metric("DGIdb Approved Pairs", "560")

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
            " endometriosis pain."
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
            "Strong TGFB1 interaction score (0.2093), relevant to fibrosis and"
            " pelvic adhesions in advanced endometriosis. Trade-offs include GI"
            " upset and photosensitivity."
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
            " Injectable biologic (cost/infection risk)—best framed for severe"
            " refractory cases."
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
tab1, tab2, tab3 = st.tabs(
    ["Candidate Rankings", "Hub Gene Landscape", "Methodology & Limitations"]
)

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
        margin=dict(l=10, r=10, t=20, b=10), legend=dict(orientation="h", y=-0.2)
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

with tab3:
  st.markdown("""
    ### Computational Pipeline Summary
    1. **Target Collection (GeneCards):** Retrieved ~548 protein-coding genes each for Endometriosis and IBS using top Relevance Score filters.
    2. **Overlap Analysis (Excel `COUNTIF`):** Identified **113 shared genes** linking neuroimmune, inflammatory, and visceral pain pathways.
    3. **PPI Network (STRING):** Built interaction network at **0.700 high confidence** (disconnected nodes hidden).
    4. **Hub Gene Ranking (Cytoscape):** Analyzed undirected network degree to isolate the **Top 10 Hub Proteins**.
    5. **Drug Repurposing (DGIdb):** Screened 1,700 total drug-gene interactions → filtered to **560 FDA-approved interactions** → removed antineoplastic/chemotherapy agents.

    ### Honest Limitations
    * **Oncology Bias:** Databases heavily over-represent cancer drugs for hubs like `TP53`, `PIK3CA`, and `EGFR`.
    * **GI Safety Constraints:** High-scoring NSAIDs like `ASPIRIN` can exacerbate IBS symptoms despite hitting 5 shared targets.
    * **Computational Only:** Requires experimental validation (e.g., cell assays / clinical chart review) before therapeutic claims.
    """)
