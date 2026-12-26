import pandas as pd, streamlit as st
st.title("Tomato Boost dashboard")
w, r = pd.read_csv("city_week.csv"), pd.read_csv("restaurant.csv")
ads, rest = st.tabs(["Ads team", "Restaurant view"])
with ads:
    cities = st.multiselect("City", sorted(w.city.unique()), default=sorted(w.city.unique()))
    f = r[r.city.isin(cities)]
    a, b, c = st.columns(3)
    a.metric("Ad spend (₹)", f"{f.spend.sum():,.0f}")
    b.metric("Attributed ROAS", f"{f.ad_revenue.sum()/max(f.spend.sum(),1):.2f}")
    c.metric("Incremental ROAS (all cities)", "0.46", help="95% interval -0.44 to 1.33")
    st.subheader("Weekly delivered GMV (₹)")
    st.line_chart(w[w.city.isin(cities)].pivot(index="week_no", columns="city", values="gmv"))
    st.subheader("Top spenders")
    st.dataframe(f.sort_values("spend", ascending=False).head(20), hide_index=True)
with rest:
    x = r.set_index("restaurant_id").loc[st.selectbox("Restaurant", r.restaurant_id)]
    st.write(f"**{x['name']}**, {x.city}, {x.cuisine}")
    a, b, c = st.columns(3)
    a.metric("Clicks", f"{x.clicks:,}"); b.metric("Spend (₹)", f"{x.spend:,.0f}"); c.metric("Orders after a click", f"{x.ad_orders:,}")
    st.caption("Orders after a click are not all extra orders: some would have happened without the ad.")
