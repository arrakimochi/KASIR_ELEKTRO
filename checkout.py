"""
pages/Checkout.py - Halaman checkout & pembayaran.
"""
import streamlit as st
from datetime import datetime
from utils.helper import (
    format_rupiah,
    calculate_totals,
    calculate_installment,
    generate_invoice,
    generate_receipt_pdf,
)

st.title("💳 Checkout")

cart = st.session_state.cart
if not cart:
    st.warning("🛒 Keranjang kosong. Silakan tambah produk terlebih dahulu.")
    st.stop()

# ==================== DEFENSIVE DB INIT ====================
from utils.database import Database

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

# ==================== RINGKASAN ====================
totals = calculate_totals(cart, st.session_state.promo_code)

st.subheader("🧾 Ringkasan Pesanan")
with st.container(border=True):
    for item in cart:
        final_price = item["price"] * (1 - item["discount"] / 100)
        st.write(
            f"- {item['name']} x{item['quantity']} = "
            f"{format_rupiah(final_price * item['quantity'])}"
        )
    st.divider()
    st.markdown(f"Subtotal: **{format_rupiah(totals['subtotal'])}**")
    st.markdown(f"Diskon: **-{format_rupiah(totals['promo_discount'])}**")
    st.markdown(f"PPN 11%: **{format_rupiah(totals['ppn'])}**")
    st.markdown(f"### Grand Total: {format_rupiah(totals['grand_total'])}")

st.divider()

# ==================== FORM PEMBAYARAN ====================
st.subheader("💰 Metode Pembayaran")

payment_methods = [
    "Tunai", "Transfer", "QRIS", "OVO", "DANA",
    "GoPay", "ShopeePay", "Debit", "Kredit",
]
payment = st.selectbox("Pilih metode pembayaran", payment_methods)

installment_months = 0
monthly_payment = 0.0

# Cicilan hanya untuk Debit/Kredit
if payment in ["Debit", "Kredit"]:
    installment_months = st.selectbox(
        "Metode Cicilan",
        [0, 3, 6, 12, 24],
        format_func=lambda x: "Bayar Lunas" if x == 0 else f"{x} Bulan",
    )
    if installment_months > 0:
        monthly_payment = calculate_installment(totals["grand_total"], installment_months)
        st.info(
            f"💡 Cicilan {installment_months} bulan: "
            f"**{format_rupiah(monthly_payment)} / bulan**"
        )

st.divider()

# ==================== PROSES PEMBAYARAN ====================
if st.button("✅ Proses Pembayaran", type="primary", use_container_width=True):
    with st.spinner("⏳ Memproses transaksi..."):
        db = st.session_state.db
        invoice = generate_invoice()
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Update stok produk
        for item in cart:
            prod = db.get_product(item["id"])
            if prod:
                new_stock = max(0, prod["stock"] - item["quantity"])
                db.update_stock(item["id"], new_stock)

        # Simpan transaksi
        db.add_transaction(
            invoice=invoice,
            date=date,
            items=cart,
            subtotal=totals["subtotal"],
            discount=totals["promo_discount"],
            ppn=totals["ppn"],
            grand_total=totals["grand_total"],
            payment_method=payment,
            installment_months=installment_months,
            monthly_payment=monthly_payment,
            promo_code=st.session_state.promo_code or "",
        )

        # Simpan ke session untuk struk
        last_tx = {
            "invoice": invoice,
            "date": date,
            "items": cart.copy(),
            "subtotal": totals["subtotal"],
            "discount": totals["promo_discount"],
            "ppn": totals["ppn"],
            "grand_total": totals["grand_total"],
            "payment_method": payment,
        }
        st.session_state.last_transaction = last_tx

        # Reset keranjang
        st.session_state.cart = []
        st.session_state.promo_code = None

        st.success(f"✅ Transaksi berhasil! Invoice: **{invoice}**")
        st.balloons()

        # Tombol download struk
        pdf_buffer = generate_receipt_pdf(last_tx)
        st.download_button(
            "📄 Download Struk PDF",
            pdf_buffer,
            file_name=f"struk_{invoice}.pdf",
            mime="application/pdf",
        )
