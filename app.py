"""
app.py - Entry point aplikasi Electronic Cashier
Menginisialisasi database, session state, dan sidebar.
"""
import streamlit as st
from database import Database

# ==================== KONFIGURASI HALAMAN ====================
st.set_page_config(
    page_title="Electronic Cashier",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==================== INISIALISASI DATABASE ====================
if "db" not in st.session_state:
    st.session_state.db = Database()

# ==================== INISIALISASI SESSION STATE ====================
if "cart" not in st.session_state:
    st.session_state.cart = []           # List item keranjang
if "promo_code" not in st.session_state:
    st.session_state.promo_code = None   # Kode promo aktif
if "flash_sale_end" not in st.session_state:
    st.session_state.flash_sale_end = None  # Waktu berakhir flash sale
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True
if "last_transaction" not in st.session_state:
    st.session_state.last_transaction = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Definisikan halaman manual
pg = st.navigation({
    "🏠 Utama": [
        st.Page("pages/Dashboard.py", title="Dashboard", icon="📊"),
        st.Page("pages/Produk.py", title="Produk", icon="📦"),
        st.Page("pages/Keranjang.py", title="Keranjang", icon="🛒"),
        st.Page("pages/Checkout.py", title="Checkout", icon="💳"),
    ],
    "📋 Lainnya": [
        st.Page("pages/Riwayat.py", title="Riwayat", icon="📜"),
        st.Page("pages/Testimoni.py", title="Testimoni", icon="⭐"),
        st.Page("pages/Chatbot.py", title="Chatbot", icon="🤖"),
    ],
})

# ==================== SIDEBAR ====================
with st.sidebar:
    st.title("🛒 E-Cashier")
    st.caption("Aplikasi Kasir Elektronik")

    st.divider()

    # Toggle Dark Mode
    dark = st.toggle("🌙 Dark Mode", value=st.session_state.dark_mode)
    st.session_state.dark_mode = dark

    st.divider()

    # Info keranjang
    cart_count = sum(item["quantity"] for item in st.session_state.cart)
    st.metric("🛍️ Item di Keranjang", cart_count)

    # Tombol reset keranjang
    if st.button("🔄 Reset Keranjang", use_container_width=True):
        st.session_state.cart = []
        st.session_state.promo_code = None
        st.toast("Keranjang berhasil direset!")

    st.divider()
    st.caption("© 2024 Electronic Cashier")
    
# Sidebar tambahan
with st.sidebar:
    st.divider()
    st.metric("🛍️ Item Keranjang", sum(i["quantity"] for i in st.session_state.cart))
    if st.button("🔄 Reset Keranjang", use_container_width=True):
        st.session_state.cart = []
        st.session_state.promo_code = None
        st.toast("Keranjang direset!")

# Render halaman terpilih
pg.run()
   

# ==================== TERAPKAN DARK/LIGHT MODE ====================
if st.session_state.dark_mode:
    st.markdown("""
    <style>
        .stApp { background-color: #0E1117; color: #FAFAFA; }
        [data-testid="stMetric"] { background-color: #1E1E1E; padding: 15px; border-radius: 10px; }
        .stButton>button { border-radius: 8px; }
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
        .stApp { background-color: #FFFFFF; color: #000000; }
        [data-testid="stMetric"] { background-color: #F0F2F6; padding: 15px; border-radius: 10px; }
        .stButton>button { border-radius: 8px; }
    </style>
    """, unsafe_allow_html=True)

# ==================== HALAMAN UTAMA ====================
st.title("🛒 Electronic Cashier")
st.markdown("Selamat datang di aplikasi **Kasir Elektronik** berbasis Streamlit.")

st.info("👉 Gunakan **menu di sidebar kiri** untuk navigasi ke halaman Dashboard, Produk, Keranjang, Checkout, Riwayat, Chatbot, dan Testimoni.")

# ==================== QUICK GUIDE ====================
col1, col2, col3 = st.columns(3)
with col1:
    with st.container(border=True):
        st.markdown("### 📦 Produk")
        st.write("Kelola produk, cari, urutkan, dan atur flash sale.")
with col2:
    with st.container(border=True):
        st.markdown("### 🛒 Keranjang")
        st.write("Tambahkan produk lalu lanjut ke checkout.")
with col3:
    with st.container(border=True):
        st.markdown("### 💳 Checkout")
        st.write("Proses pembayaran & cetak struk PDF.")

st.divider()
st.caption("Dibuat dengan ❤️ menggunakan Streamlit + SQLite")