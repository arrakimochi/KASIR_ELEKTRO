"""
pages/Riwayat.py - Halaman riwayat transaksi + export Excel/CSV/PDF.
"""
import io
import json
import streamlit as st
import pandas as pd
from helper import format_rupiah, generate_receipt_pdf

st.title("📜 Riwayat Transaksi")

db = st.session_state.db
transactions = db.get_transactions()

if transactions.empty:
    st.info("📭 Belum ada transaksi.")
    st.stop()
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

# ==================== TABEL RIWAYAT ====================
display_df = transactions.copy()
display_df["grand_total_fmt"] = display_df["grand_total"].apply(format_rupiah)
display_df["monthly_payment_fmt"] = display_df["monthly_payment"].apply(
    lambda x: format_rupiah(x) if x > 0 else "-"
)

st.dataframe(
    display_df[[
        "invoice", "date", "payment_method",
        "grand_total_fmt", "promo_code",
    ]].rename(columns={
        "invoice": "Invoice",
        "date": "Tanggal",
        "payment_method": "Metode",
        "grand_total_fmt": "Grand Total",
        "promo_code": "Promo",
    }),
    use_container_width=True,
)

st.divider()

# ==================== EXPORT ====================
st.subheader("📤 Export Data")
col1, col2, col3 = st.columns(3)

# CSV
csv = transactions.drop(columns=["items"], errors="ignore").to_csv(index=False).encode("utf-8")
col1.download_button(
    "📄 Export CSV",
    csv,
    file_name="transactions.csv",
    mime="text/csv",
    use_container_width=True,
)

# Excel
excel_buffer = io.BytesIO()
transactions.drop(columns=["items"], errors="ignore").to_excel(
    excel_buffer, index=False, engine="openpyxl"
)
excel_buffer.seek(0)
col2.download_button(
    "📊 Export Excel",
    excel_buffer,
    file_name="transactions.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    use_container_width=True,
)

# PDF struk terakhir
if st.session_state.get("last_transaction"):
    pdf = generate_receipt_pdf(st.session_state.last_transaction)
    col3.download_button(
        "🧾 Struk PDF Terakhir",
        pdf,
        file_name="struk_terakhir.pdf",
        mime="application/pdf",
        use_container_width=True,
    )

st.divider()

# ==================== DETAIL TRANSAKSI ====================
st.subheader("🔍 Detail & Cetak Struk")

options = {
    f"{r['invoice']} | {r['date']} | {format_rupiah(r['grand_total'])}": int(r["id"])
    for _, r in transactions.iterrows()
}
selected = st.selectbox("Pilih transaksi", list(options.keys()))
tid = options[selected]
row = transactions[transactions["id"] == tid].iloc[0]

try:
    items = json.loads(row["items"])
except Exception:
    items = []

c1, c2 = st.columns(2)
c1.write(f"**Invoice:** {row['invoice']}")
c1.write(f"**Tanggal:** {row['date']}")
c1.write(f"**Metode:** {row['payment_method']}")
c2.write(f"**Subtotal:** {format_rupiah(row['subtotal'])}")
c2.write(f"**Diskon:** {format_rupiah(row['discount'])}")
c2.write(f"**PPN:** {format_rupiah(row['ppn'])}")
c2.write(f"**Grand Total:** {format_rupiah(row['grand_total'])}")

if row["installment_months"] > 0:
    st.info(
        f"💳 Cicilan {row['installment_months']} bulan: "
        f"{format_rupiah(row['monthly_payment'])} / bulan"
    )

st.markdown("#### 📦 Item")
st.dataframe(pd.DataFrame(items), use_container_width=True)

# Cetak Struk PDF
tx_data = {
    "invoice": row["invoice"],
    "date": row["date"],
    "items": items,
    "subtotal": row["subtotal"],
    "discount": row["discount"],
    "ppn": row["ppn"],
    "grand_total": row["grand_total"],
    "payment_method": row["payment_method"],
}
pdf = generate_receipt_pdf(tx_data)
st.download_button(
    "📄 Cetak Struk PDF",
    pdf,
    file_name=f"struk_{row['invoice']}.pdf",
    mime="application/pdf",
)
