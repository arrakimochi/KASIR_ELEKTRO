"""
utils/helper.py - Fungsi bantu: format rupiah, invoice, perhitungan, PDF.
"""
import io
import uuid
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

# ==================== KONSTANTA ====================
PROMO_CODES = {
    "WELCOME10": 0.10,
    "HEMAT20": 0.20,
    "NEWUSER": 0.15,
}
PPN_RATE = 0.11


# ==================== FORMAT ====================
def format_rupiah(value: float) -> str:
    """Format angka menjadi format Rupiah (Rp 1.000.000)."""
    return f"Rp {value:,.0f}".replace(",", ".")


# ==================== INVOICE ====================
def generate_invoice() -> str:
    """Generate nomor invoice unik otomatis."""
    now = datetime.now()
    return f"INV-{now.strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4].upper()}"


# ==================== PERHITUNGAN ====================
def calculate_totals(cart: list, promo_code: str = None) -> dict:
    """
    Menghitung subtotal, diskon promo, PPN, dan grand total.
    :param cart: List keranjang.
    :param promo_code: Kode promo (opsional).
    """
    subtotal = 0.0
    for item in cart:
        price = item["price"]
        discount = item.get("discount", 0)
        final_price = price * (1 - discount / 100)
        subtotal += final_price * item["quantity"]

    promo_discount = 0.0
    if promo_code and promo_code.upper() in PROMO_CODES:
        promo_discount = subtotal * PROMO_CODES[promo_code.upper()]

    after_promo = subtotal - promo_discount
    ppn = after_promo * PPN_RATE
    grand_total = after_promo + ppn

    return {
        "subtotal": subtotal,
        "promo_discount": promo_discount,
        "ppn": ppn,
        "grand_total": grand_total,
    }


def calculate_installment(total: float, months: int) -> float:
    """Menghitung cicilan bulanan."""
    return total / months if months > 0 else total


# ==================== PDF STRUK ====================
def generate_receipt_pdf(transaction: dict) -> io.BytesIO:
    """
    Membuat struk pembayaran dalam format PDF.
    :param transaction: Dictionary berisi data transaksi.
    :return: BytesIO berisi PDF.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    # Header
    elements.append(Paragraph("<b>STRUK PEMBELIAN</b>", styles["Title"]))
    elements.append(Paragraph("Electronic Cashier", styles["Normal"]))
    elements.append(Spacer(1, 12))

    # Info transaksi
    elements.append(Paragraph(f"Invoice: {transaction['invoice']}", styles["Normal"]))
    elements.append(Paragraph(f"Tanggal: {transaction['date']}", styles["Normal"]))
    elements.append(Paragraph(f"Metode: {transaction['payment_method']}", styles["Normal"]))
    elements.append(Spacer(1, 12))

    # Tabel item
    data = [["Produk", "Qty", "Harga", "Total"]]
    for item in transaction["items"]:
        final_price = item["price"] * (1 - item.get("discount", 0) / 100)
        data.append([
            item["name"],
            str(item["quantity"]),
            format_rupiah(final_price),
            format_rupiah(final_price * item["quantity"]),
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 12))

    # Ringkasan
    elements.append(Paragraph(f"Subtotal: {format_rupiah(transaction['subtotal'])}", styles["Normal"]))
    elements.append(Paragraph(f"Diskon: {format_rupiah(transaction['discount'])}", styles["Normal"]))
    elements.append(Paragraph(f"PPN 11%: {format_rupiah(transaction['ppn'])}", styles["Normal"]))
    elements.append(Paragraph(
        f"<b>Grand Total: {format_rupiah(transaction['grand_total'])}</b>",
        styles["Normal"],
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer