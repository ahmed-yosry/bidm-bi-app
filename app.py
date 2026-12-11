from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(page_title="Egypt Retail BI", layout="wide")


@st.cache_data
def load_data():
    return pd.read_csv(Path(__file__).parent / "data" / "egypt_retail_sales.csv", parse_dates=["Date"])


df = load_data()
st.title("Egypt Retail Executive Dashboard")
st.caption("Sample data is synthetic and for demonstration only.")

f = df.copy()
for col in ["Branch", "Category", "Channel"]:
    options = sorted(df[col].unique())
    f = f[f[col].isin(st.sidebar.multiselect(col, options, default=options))]
low, high = df["Date"].min().date(), df["Date"].max().date()
dates = st.sidebar.date_input("Date range", (low, high), min_value=low, max_value=high)
if len(dates) == 2:
    f = f[f["Date"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))]
if f.empty:
    st.warning("No rows match these filters. Select more options.")
    st.stop()

revenue, profit = f["Revenue_EGP"].sum(), f["Profit_EGP"].sum()
margin = profit / revenue * 100
roas = revenue / f["Marketing_Spend_EGP"].sum()
rating = f["Rating"].mean()
k = st.columns(5)
k[0].metric("Revenue", f"EGP {revenue/1e6:.2f}M")
k[1].metric("Net profit", f"EGP {profit/1e6:.2f}M")
k[2].metric("Profit margin", f"{margin:.1f}%", f"{margin-24:+.1f} pts vs 24% target")
k[3].metric("Marketing ROAS", f"{roas:.1f}x")
k[4].metric("Customer rating", f"{rating:.2f} / 5", f"{rating-4:+.2f} vs 4.0 target")

branch = f.groupby("Branch")[["Revenue_EGP", "Profit_EGP"]].sum()
branch["Margin"] = branch["Profit_EGP"] / branch["Revenue_EGP"] * 100
top, weak = branch["Revenue_EGP"].idxmax(), branch["Margin"].idxmin()
st.info(f"{top} has the highest revenue. {weak} has the lowest margin ({branch.loc[weak, 'Margin']:.1f}%).")
if margin < 24:
    st.warning("Margin is below the 24% target. Review pricing and costs.")

m = f.groupby(f["Date"].dt.to_period("M").astype(str))[["Revenue_EGP", "Profit_EGP"]].sum()
fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_trace(go.Bar(x=m.index, y=m["Revenue_EGP"], name="Revenue (EGP)"))
fig.add_trace(go.Scatter(x=m.index, y=m["Profit_EGP"] / m["Revenue_EGP"] * 100, name="Margin %"), secondary_y=True)
fig.update_layout(title="Monthly revenue and margin", hovermode="x unified")
st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
cat = f.groupby("Category", as_index=False)[["Revenue_EGP", "Profit_EGP"]].sum().sort_values("Revenue_EGP")
cat["Margin %"] = cat["Profit_EGP"] / cat["Revenue_EGP"] * 100
left.plotly_chart(px.bar(cat, x="Revenue_EGP", y="Category", orientation="h", color="Margin %",
                         title="Revenue by category"), use_container_width=True)
right.plotly_chart(px.scatter(f, x="Marketing_Spend_EGP", y="Revenue_EGP", color="Category",
                              trendline="ols", trendline_scope="overall",
                              title="Marketing spend vs revenue"), use_container_width=True)
st.plotly_chart(px.sunburst(f, path=["Branch", "Category", "Channel"], values="Revenue_EGP",
                            title="Drill down: branch, category, channel"), use_container_width=True)
st.download_button("Download filtered CSV", f.to_csv(index=False), "filtered_sales.csv", "text/csv")
