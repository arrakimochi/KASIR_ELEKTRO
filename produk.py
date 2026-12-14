"""
pages/Produk.py - Halaman kelola produk (CRUD, search, sort, flash sale).
"""
import os
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from helper import format_rupiah

st.title("📦 Produk")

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


# ==================== FLASH SALE COUNTDOWN ====================
flash_end = st.session_state.get("flash_sale_end")
flash_active = False
if flash_end:
    remaining = flash_end - datetime.now()
    if remaining.total_seconds() > 0:
        flash_active = True
        st.markdown(
            f"### ⚡ FLASH SALE berakhir dalam: "
            f"`{str(remaining).split('.')[0]}`"
        )
    else:
        st.session_state.flash_sale_end = None

# Tombol aktifkan flash sale 1 jam
col_a, col_b = st.columns([3, 1])
with col_b:
    if st.button("⚡ Aktifkan Flash Sale 1 Jam", use_container_width=True):
        st.session_state.flash_sale_end = datetime.now() + timedelta(hours=1)
        st.toast("Flash Sale diaktifkan selama 1 jam!")
        st.rerun()

st.divider()

# ==================== SEARCH & SORT ====================
col1, col2 = st.columns([3, 1])
search = col1.text_input("🔍 Cari produk (nama / brand / kategori)...", "")
sort_by = col2.selectbox(
    "Urutkan",
    ["Default", "Harga Termurah", "Harga Termahal", "Nama", "Brand", "Kategori", "Flash Sale"],
)

products = db.get_products()

# Filter pencarian
if search:
    mask = (
        products["name"].str.contains(search, case=False, na=False) |
        products["brand"].str.contains(search, case=False, na=False) |
        products["category"].str.contains(search, case=False, na=False)
    )
    products = products[mask]

# Sort
if sort_by == "Harga Termurah":
    products = products.sort_values("price")
elif sort_by == "Harga Termahal":
    products = products.sort_values("price", ascending=False)
elif sort_by == "Nama":
    products = products.sort_values("name")
elif sort_by == "Brand":
    products = products.sort_values("brand")
elif sort_by == "Kategori":
    products = products.sort_values("category")
elif sort_by == "Flash Sale":
    products = products.sort_values("flash_sale", ascending=False)

# ==================== FUNGSI KERANJANG ====================
def add_to_cart(row):
    """Menambahkan produk ke keranjang (session_state)."""
    cart = st.session_state.cart
    for item in cart:
        if item["id"] == row["id"]:
            item["quantity"] += 1
            return
    cart.append({
        "id": int(row["id"]),
        "name": row["name"],
        "price": float(row["price"]),
        "discount": float(row.get("discount", 0)),
        "quantity": 1,
    })

def display_price(price, discount):
    """Menampilkan harga dengan coretan jika ada diskon."""
    if discount and discount > 0:
        final = price * (1 - discount / 100)
        return f"~~{format_rupiah(price)}~~ **{format_rupiah(final)}**"
    return f"**{format_rupiah(price)}**"

# ==================== TAMPIL PRODUK ====================
if products.empty:
    st.warning("📭 Tidak ada produk ditemukan.")
else:
    cols = st.columns(3)
    for idx, (_, row) in enumerate(products.iterrows()):
        with cols[idx % 3]:
            with st.container(border=True):
                # Gambar produk
                img_path = row.get("image_path") or ""
                if img_path and os.path.exists(img_path):
                    st.image(img_path, use_container_width=True)
                else:
                    st.image(
                        "https://via.placeholder.com/300x200?text=No+Image",
                        use_container_width=True,
                    )

                # Badge flash sale
                if row.get("flash_sale") == 1 and flash_active:
                    st.markdown("⚡ **FLASH SALE**")

                st.subheader(row["name"])
                st.caption(f"{row.get('brand', '-')} • {row.get('category', '-')}")
                st.markdown(display_price(row["price"], row.get("discount", 0)))
                st.caption(f"📦 Stok: {row['stock']}")

                # Tombol tambah ke keranjang
                if st.button(
                    "➕ Tambah ke Keranjang",
                    key=f"add_{row['id']}",
                    use_container_width=True,
                    disabled=row["stock"] <= 0,
                ):
                    if row["stock"] > 0:
                        add_to_cart(row)
                        st.toast(f"✅ {row['name']} ditambahkan!")
                    else:
                        st.warning("Stok habis.")

st.divider()

# ==================== TAMBAH PRODUK ====================
with st.expander("➕ Tambah Produk Baru", expanded=False):
    with st.form("add_product_form"):
        c1, c2 = st.columns(2)
        name = c1.text_input("Nama Produk")
        brand = c2.text_input("Brand")
        c3, c4 = st.columns(2)
        category = c3.text_input("Kategori")
        price = c4.number_input("Harga (Rp)", min_value=0.0, step=1000.0)

        c5, c6 = st.columns(2)
        discount = c5.number_input("Diskon (%)", min_value=0.0, max_value=100.0)
        stock = c6.number_input("Stok", min_value=0, step=1)

        image_file = st.file_uploader("Upload Foto Produk", type=["png", "jpg", "jpeg"])
        flash_sale = st.checkbox("Tandai sebagai Flash Sale")

        if st.form_submit_button("💾 Simpan Produk"):
            if not name:
                st.warning("Nama produk wajib diisi.")
            else:
                img_path = ""
                if image_file:
                    os.makedirs("assets/uploads", exist_ok=True)
                    img_path = f"assets/uploads/{image_file.name}"
                    with open(img_path, "wb") as f:
                        f.write(image_file.getbuffer())
                db.add_product(name, brand, category, price, discount, stock, img_path, int(flash_sale))
                st.success("✅ Produk berhasil ditambahkan!")
                st.rerun()

# ==================== EDIT / HAPUS PRODUK ====================
with st.expander("✏️ Edit / Hapus Produk", expanded=False):
    product_list = db.get_products()
    if product_list.empty:
        st.info("Belum ada produk untuk diedit.")
    else:
        options = {f"#{r['id']} - {r['name']}": int(r["id"]) for _, r in product_list.iterrows()}
        selected = st.selectbox("Pilih Produk", list(options.keys()), key="edit_select")
        pid = options[selected]
        prod = db.get_product(pid)

        if prod:
            with st.form("edit_form"):
                ename = st.text_input("Nama", value=prod["name"])
                ebrand = st.text_input("Brand", value=prod["brand"] or "")
                ecategory = st.text_input("Kategori", value=prod["category"] or "")
                eprice = st.number_input("Harga", value=float(prod["price"]), min_value=0.0)
                ediscount = st.number_input("Diskon (%)", value=float(prod["discount"]), min_value=0.0, max_value=100.0)
                estock = st.number_input("Stok", value=int(prod["stock"]), min_value=0)
                eflash = st.checkbox("Flash Sale", value=bool(prod["flash_sale"]))

                if st.form_submit_button("💾 Update Produk"):
                    db.update_product(
                        pid, ename, ebrand, ecategory, eprice, ediscount,
                        estock, prod.get("image_path", ""), int(eflash),
                    )
                    st.success("✅ Produk berhasil diupdate!")
                    st.rerun()

            if st.button("🗑️ Hapus Produk", type="primary"):
                db.delete_product(pid)
                st.success("🗑️ Produk berhasil dihapus!")
                st.rerun()
