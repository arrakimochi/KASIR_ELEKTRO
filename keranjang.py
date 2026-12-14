"""
pages/Keranjang.py - Halaman keranjang belanja.
"""
import streamlit as st
from helper import format_rupiah, calculate_totals, PROMO_CODES

st.title("🛒 Keranjang Belanja")

cart = st.session_state.cart

if not cart:
    st.info("🛒 Keranjang masih kosong. Silakan pilih produk di halaman **Produk**.")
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

# ==================== DAFTAR ITEM ====================
st.subheader("📋 Daftar Belanja")

for i, item in enumerate(cart):
    final_price = item["price"] * (1 - item["discount"] / 100)
    with st.container(border=True):
        col1, col2, col3, col4 = st.columns([4, 1, 1, 1])
        col1.markdown(f"**{item['name']}**  \n{format_rupiah(final_price)} / item")
        qty = col2.number_input(
            "Qty",
            min_value=1,
            value=int(item["quantity"]),
            key=f"qty_{i}",
            label_visibility="collapsed",
        )
        item["quantity"] = int(qty)
        col3.markdown(f"**{format_rupiah(final_price * qty)}**")
        if col4.button("🗑️", key=f"del_{i}"):
            cart.pop(i)
            st.rerun()

st.divider()

# ==================== KODE PROMO ====================
st.subheader("🎟️ Kode Promo")
promo_input = st.text_input(
    "Masukkan kode promo",
    value=st.session_state.promo_code or "",
    placeholder="Contoh: WELCOME10",
)

if promo_input:
    if promo_input.upper() in PROMO_CODES:
        st.session_state.promo_code = promo_input.upper()
        st.success(
            f"✅ Promo **{promo_input.upper()}** diterapkan! "
            f"Diskon {int(PROMO_CODES[promo_input.upper()] * 100)}%"
        )
    else:
        st.session_state.promo_code = None
        st.warning(
            f"❌ Kode '{promo_input}' tidak valid. "
            f"Tersedia: {', '.join(PROMO_CODES.keys())}"
        )
else:
    st.session_state.promo_code = None

st.divider()

# ==================== RINGKASAN ====================
st.subheader("🧮 Ringkasan Pembayaran")
totals = calculate_totals(cart, st.session_state.promo_code)

c1, c2 = st.columns(2)
with c1:
    st.markdown(f"**Subtotal:** {format_rupiah(totals['subtotal'])}")
    st.markdown(f"**Diskon Promo:** -{format_rupiah(totals['promo_discount'])}")
    st.markdown(f"**PPN 11%:** {format_rupiah(totals['ppn'])}")
with c2:
    st.metric("💰 Grand Total", format_rupiah(totals["grand_total"]))

st.divider()

# ==================== NAVIGASI ====================
col_l, col_r = st.columns([1, 1])
with col_r:
    if st.button("Lanjut ke Checkout →", type="primary", use_container_width=True):
        st.switch_page("pages/Checkout.py")
