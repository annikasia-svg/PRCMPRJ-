import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# 1. Configure Page
st.set_page_config(
    page_title="Progress Dashboard", 
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.title("Group 65 - Sinawal Medical Supplies Progress Dashboard")

# 2. Load and Clean Data
@st.cache_data
def load_data():
    df = pd.read_excel("./Progress Report_Sinawal Medical Supplies.xlsx")
    df["Status"] = df["Status"].replace({"Completed": "Complete"})

    # Split "Category: Sub-items" into two clean columns
    split_cols = df["Major Deliverable"].str.split(":", n=1, expand=True)
    df["Category"] = split_cols[0].str.strip()
    df["Included Items"] = split_cols[1].str.strip() if split_cols.shape[1] > 1 else ""

    # Handle duplicate Category names (if any) by making chart labels unique
    df["Chart Label"] = df["Category"]
    dupes = df["Chart Label"].duplicated(keep=False)
    if dupes.any():
        df.loc[dupes, "Chart Label"] = (
            df.loc[dupes, "Category"] + " (" + df.loc[dupes].groupby("Category").cumcount().add(1).astype(str) + ")"
        )

    # Format Progress as plain "100%" text
    if pd.api.types.is_numeric_dtype(df["Progress"]):
        df["Progress"] = (df["Progress"] * 100).round(0).astype(int).astype(str) + "%"

    return df

df = load_data()

# 3. Sidebar Filters
st.sidebar.header("Filters")
selected_categories = st.sidebar.multiselect(
    "Select Deliverable Category:",
    options=df["Chart Label"].unique(),
    default=df["Chart Label"].unique(),
)

search_query = st.sidebar.text_input("Search Sub-items (e.g., Knee, POG, BTS):")

filtered_df = df[df["Chart Label"].isin(selected_categories)]
if search_query:
    filtered_df = filtered_df[
        filtered_df["Major Deliverable"].str.contains(search_query, case=False, na=False)
    ]

# 4. Top-Level KPI Metrics
total_categories = len(filtered_df)
total_outputs = int(filtered_df["Outputs"].sum())
total_completed = int(filtered_df["Completed"].sum())
overall_progress = (total_completed / total_outputs * 100) if total_outputs > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Deliverable Categories", total_categories)
col2.metric("Total Target Outputs", total_outputs)
col3.metric("Outputs Completed", total_completed)
col4.metric("Overall Completion", f"{overall_progress:.1f}%")

st.divider()

# 5. Charts 
chart_col1, chart_col2 = st.columns([1.1, 1])

# Assign a fixed, consistent color to every category
palette = ["#4E79A7", "#F28E2B", "#E15759", "#76B7B2", "#59A14F", "#EDC948", "#B07AA1", "#FF9DA7"]
unique_labels = df["Chart Label"].unique()
color_map = {label: palette[i % len(palette)] for i, label in enumerate(unique_labels)}

with chart_col1:
    st.subheader("Outputs Volume by Category")
    sorted_df = filtered_df.sort_values(by="Outputs", ascending=True)
    bar_colors = [color_map[label] for label in sorted_df["Chart Label"]]

    fig_bar = go.Figure(
        go.Bar(
            x=sorted_df["Outputs"],
            y=sorted_df["Chart Label"],
            orientation="h",
            text=sorted_df["Outputs"],
            textposition="outside",
            textfont=dict(size=14),
            marker=dict(color=bar_colors),
            customdata=sorted_df["Included Items"],
            hovertemplate="<b>%{y}</b><br>Outputs: %{x}<br>Items: %{customdata}<extra></extra>",
        )
    )
    fig_bar.update_layout(
        height=460,
        bargap=0.25,
        xaxis_title="Number of Outputs",
        yaxis_title="",
        xaxis=dict(range=[0, sorted_df["Outputs"].max() * 1.18]),
        yaxis=dict(tickfont=dict(size=13)),
        margin=dict(l=10, r=20, t=10, b=40),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with chart_col2:
    st.subheader("Share of Total Outputs")
    fig_pie = px.pie(
        filtered_df,
        names="Chart Label",
        values="Outputs",
        color="Chart Label",
        color_discrete_map=color_map,
        hole=0.35,
        height=460,
    )
    fig_pie.update_traces(
        textposition="inside",
        textinfo="percent+value",
        textfont_size=14,
    )
    fig_pie.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.02),
    )
    st.plotly_chart(fig_pie, use_container_width=True)


# 6. Structured Breakdown Table
st.divider()
st.subheader("Deliverable Breakdown")
st.dataframe(
    filtered_df[["Category", "Included Items", "Status", "Completed", "Outputs", "Progress"]],
    use_container_width=True,
    hide_index=True,
)
