"""
pages/Dashboard.py - Halaman dashboard dengan metric & grafik Plotly.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from helper import format_rupiah

st.title("📊 Dashboard")
# ==================== DEFENSIVE DB INIT ====================
from database import Database

if "db" not in st.session_state:
    st.session_state.db = Database()
if "cart" not in st.session_state:
    st.session_state.cart = []
if "promo_code" not in st.session_state:
    st.session_state.promo_code = None
if "flash_sale_end" not in st.session_state:
    st.session_state.flash_sale_end = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ==================== AMBIL DATA ====================
db = st.session_state.db
products = db.get_products()
transactions = db.get_transactions()

# ==================== HITUNG METRIC ====================
total_products = len(products)
total_transactions = len(transactions)

today = pd.Timestamp.now().strftime("%Y-%m-%d")
this_month = pd.Timestamp.now().strftime("%Y-%m")

if not transactions.empty:
    transactions["date_dt"] = pd.to_datetime(transactions["date"], errors="coerce")
    transactions["date_only"] = transactions["date_dt"].dt.strftime("%Y-%m-%d")
    transactions["month_only"] = transactions["date_dt"].dt.strftime("%Y-%m")
    today_revenue = transactions[transactions["date_only"] == today]["grand_total"].sum()
    month_revenue = transactions[transactions["month_only"] == this_month]["grand_total"].sum()
else:
    today_revenue = 0
    month_revenue = 0

# ==================== METRIC CARDS ====================
c1, c2, c3, c4 = st.columns(4)
c1.metric("📦 Jumlah Produk", total_products)
c2.metric("🧾 Jumlah Transaksi", total_transactions)
c3.metric("💰 Pendapatan Hari Ini", format_rupiah(today_revenue))
c4.metric("📈 Pendapatan Bulan Ini", format_rupiah(month_revenue))

st.divider()

# ==================== GRAFIK PENJUALAN ====================
st.subheader("📈 Grafik Penjualan Harian")

if not transactions.empty:
    daily = transactions.groupby("date_only")["grand_total"].sum().reset_index()
    fig = px.line(
        daily, x="date_only", y="grand_total",
        title="Pendapatan per Hari", markers=True,
    )
    fig.update_layout(
        xaxis_title="Tanggal",
        yaxis_title="Pendapatan (Rp)",
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)

    # Top 5 produk terlaris
    st.subheader("🏆 Top 5 Produk Terlaris")
    all_items = []
    import json
    for _, row in transactions.iterrows():
        try:
            items = json.loads(row["items"])
            for it in items:
                all_items.append({"name": it["name"], "quantity": it["quantity"]})
        except Exception:
            continue

    if all_items:
        df_items = pd.DataFrame(all_items)
        top = df_items.groupby("name")["quantity"].sum().sort_values(ascending=False).head(5).reset_index()
        fig2 = px.bar(top, x="name", y="quantity", title="Top 5 Produk", color="name")
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("Belum ada data produk terjual.")
else:
    st.info("📭 Belum ada transaksi. Mulai berjualan di halaman Produk & Keranjang.")
