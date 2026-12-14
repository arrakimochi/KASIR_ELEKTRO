"""
pages/Testimoni.py - Halaman testimoni pelanggan.
"""
import streamlit as st
from datetime import datetime

st.title("⭐ Testimoni Pelanggan")

db = st.session_state.db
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


# ==================== FORM TESTIMONI ====================
st.subheader("📝 Berikan Testimoni Anda")

with st.form("testimonial_form"):
    name = st.text_input("Nama Anda")
    rating = st.slider("Rating Bintang", 1, 5, 5)
    comment = st.text_area("Komentar")
    submitted = st.form_submit_button("📤 Kirim Testimoni")

    if submitted:
        if not name or not comment:
            st.warning("Nama dan komentar wajib diisi.")
        else:
            db.add_testimonial(
                name, rating, comment,
                datetime.now().strftime("%Y-%m-%d %H:%M"),
            )
            st.success("✅ Terima kasih atas testimoni Anda!")
            st.rerun()

st.divider()

# ==================== DAFTAR TESTIMONI ====================
st.subheader("📋 Daftar Testimoni")

testimonials = db.get_testimonials()

if testimonials.empty:
    st.info("📭 Belum ada testimoni. Jadilah yang pertama!")
else:
    for _, row in testimonials.iterrows():
        with st.container(border=True):
            stars = "⭐" * int(row["rating"])
            st.markdown(f"**{row['name']}**  {stars}")
            st.write(row["comment"])
            st.caption(f"📅 {row['date']}")
