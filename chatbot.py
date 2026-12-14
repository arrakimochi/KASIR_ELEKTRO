"""
pages/Chatbot.py - Chatbot rule-based sederhana.
"""
import streamlit as st

st.title("🤖 Chatbot Toko")
st.caption("Tanyakan tentang: Promo, Cara Membeli, Pembayaran, Flash Sale, atau Kontak.")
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

# ==================== RIWAYAT CHAT ====================
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ==================== RULE-BASED RESPONSE ====================
def get_response(text: str) -> str:
    """Menghasilkan respons berdasarkan kata kunci."""
    t = text.lower()

    if any(w in t for w in ["promo", "diskon", "kode"]):
        return (
            "🎟️ Kode promo tersedia:\n\n"
            "- **WELCOME10** → Diskon 10%\n"
            "- **HEMAT20** → Diskon 20%\n"
            "- **NEWUSER** → Diskon 15%\n\n"
            "Masukkan kode di halaman **Keranjang** ya!"
        )
    if any(w in t for w in ["cara beli", "cara membeli", "pembelian", "beli"]):
        return (
            "🛒 **Cara membeli:**\n\n"
            "1. Pilih produk di halaman **Produk**\n"
            "2. Klik **Tambah ke Keranjang**\n"
            "3. Buka halaman **Keranjang**\n"
            "4. Klik **Lanjut ke Checkout**\n"
            "5. Pilih metode pembayaran\n"
            "6. Selesai! 🎉"
        )
    if any(w in t for w in ["bayar", "pembayaran", "metode"]):
        return (
            "💳 **Metode pembayaran yang tersedia:**\n\n"
            "Tunai, Transfer, QRIS, OVO, DANA, GoPay, ShopeePay, Debit, Kredit.\n\n"
            "Untuk **Debit/Kredit** tersedia cicilan **3, 6, 12, 24 bulan**."
        )
    if "flash sale" in t or "flashsale" in t:
        return (
            "⚡ **Flash Sale** adalah promo terbatas!\n\n"
            "Cek halaman **Produk** untuk produk bertanda "
            "**⚡ FLASH SALE**. Aktifkan countdown flash sale 1 jam "
            "di halaman Produk."
        )
    if any(w in t for w in ["kontak", "hubungi", "wa", "telepon", "email"]):
        return (
            "📞 **Kontak Toko:**\n\n"
            "- WhatsApp: 0812-3456-7890\n"
            "- Email: toko@ecashier.id\n"
            "- Alamat: Jl. Elektronik No. 99, Jakarta"
        )
    if any(w in t for w in ["halo", "hai", "hi", "hello"]):
        return "👋 Halo! Ada yang bisa saya bantu? Tanyakan tentang Promo, Cara Membeli, Pembayaran, Flash Sale, atau Kontak."

    return (
        "🤔 Maaf, saya belum mengerti. Coba tanyakan tentang:\n\n"
        "- 🎟️ Promo\n"
        "- 🛒 Cara membeli\n"
        "- 💳 Cara pembayaran\n"
        "- ⚡ Flash Sale\n"
        "- 📞 Kontak toko"
    )

# ==================== INPUT USER ====================
if prompt := st.chat_input("Tulis pertanyaan Anda..."):
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    response = get_response(prompt)
    st.session_state.chat_history.append({"role": "assistant", "content": response})
    with st.chat_message("assistant"):
        st.markdown(response)

# Tombol reset chat
if st.session_state.chat_history:
    if st.button("🔄 Reset Percakapan"):
        st.session_state.chat_history = []
        st.rerun()
