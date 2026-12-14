# --- 0.DEV0 GEÇERSİZ SÜRÜM HATASINI ÇÖZEN GLOBAL MONKEYPATCH ---
try:
    import packaging.version
    original_init = packaging.version.Version.__init__
    def patched_init(self, version):
        try:
            original_init(self, version)
        except Exception:
            original_init(self, "0.0.0")
    packaging.version.Version.__init__ = patched_init
except Exception:
    pass

import os
import base64
import streamlit as st
import pandas as pd
import datetime
import urllib.request
import urllib.parse
import json
import hashlib
from PIL import Image
import io
import tempfile

# --- SAYFA YAPILANDIRMASI ---
st.set_page_config(page_title="AS43 Grup | Metal & Asansör ERP", layout="wide", page_icon="💠")

# --- LOGO ARKA PLANINI ŞEFFAFLAŞTIRAN YARDIMCI FONKSİYON ---
def get_transparent_logo_base64():
    logo_path = "asansor_logo.png" if os.path.exists("asansor_logo.png") else ("logo.png" if os.path.exists("logo.png") else "")
    if not logo_path:
        return None
    try:
        img = Image.open(logo_path).convert("RGBA")
        datas = img.getdata()
        new_data = []
        # Make dark blue background transparent, white text dark slate, and keep orange elements intact
        for item in datas:
            # 1. If it's already transparent, keep it transparent
            if len(item) == 4 and item[3] < 50:
                new_data.append((255, 255, 255, 0))
            # 2. If it's the dark blue/slate background color (typically RGB values under 35, 45, 65)
            elif item[0] < 35 and item[1] < 45 and item[2] < 65:
                new_data.append((255, 255, 255, 0)) # make background transparent
            # 3. If it's the white text (RGB values over 200)
            elif item[0] > 200 and item[1] > 200 and item[2] > 200:
                new_data.append((15, 23, 42, 255)) # convert white text to dark slate
            # 4. Keep other colors (like the orange emblem) unchanged
            else:
                new_data.append(item)
        img.putdata(new_data)
        
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode()
    except Exception:
        try:
            with open(logo_path, "rb") as f:
                return base64.b64encode(f.read()).decode()
        except Exception:
            return None

# --- PDF İÇİN LOGO ŞEFFAFLAŞTIRAN VE RENK DÜZELTEN YARDIMCI FONKSİYON ---
def get_processed_logo_path():
    logo_path = "asansor_logo.png" if os.path.exists("asansor_logo.png") else ("logo.png" if os.path.exists("logo.png") else "")
    if not logo_path:
        return None
    try:
        img = Image.open(logo_path).convert("RGBA")
        datas = img.getdata()
        new_data = []
        for item in datas:
            # 1. Transparent pixels
            if len(item) == 4 and item[3] < 50:
                new_data.append((255, 255, 255, 0))
            # 2. Dark blue background
            elif item[0] < 35 and item[1] < 45 and item[2] < 65:
                new_data.append((255, 255, 255, 0))
            # 3. White text -> black/dark slate
            elif item[0] > 200 and item[1] > 200 and item[2] > 200:
                new_data.append((15, 23, 42, 255))
            else:
                new_data.append(item)
        img.putdata(new_data)
        
        # Save to temp file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
        img.save(temp_file.name, format="PNG")
        return temp_file.name
    except Exception:
        return logo_path

def get_next_siparis_no(df_is_emirleri):
    current_year = datetime.datetime.now().year
    prefix = f"AS43-{current_year}-"
    # Find matching siparis_no in the dataframe
    if df_is_emirleri.empty or "Siparis_No" not in df_is_emirleri.columns:
        return f"{prefix}0001"
    matching = df_is_emirleri[df_is_emirleri["Siparis_No"].astype(str).str.startswith(prefix)]
    if not matching.empty:
        max_seq = 0
        for val in matching["Siparis_No"].astype(str):
            try:
                seq_str = val.split(prefix)[-1]
                seq_val = int(seq_str)
                if seq_val > max_seq:
                    max_seq = seq_val
            except Exception:
                pass
        next_seq = max_seq + 1
    else:
        next_seq = 1
    return f"{prefix}{next_seq:04d}"

# --- KURUMSAL BRANDING & PREMIUM CSS (Soft Light Theme) ---
st.markdown("""
    <style>
    /* Global sayfa arka planı (Soft Light Theme) */
    html, body {
        background-color: #f8fafc;
        color: #334155;
        margin: 0 !important;
        padding: 0 !important;
        overscroll-behavior-y: contain !important;
    }
    
    /* App view container */
    [data-testid="stAppViewContainer"], [data-testid="stApp"] {
        background-color: #f8fafc;
        color: #334155;
        overflow-y: auto !important;
        -webkit-overflow-scrolling: touch !important;
        overscroll-behavior-y: contain !important;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #ffffff !important;
        border-right: 1px solid #e2e8f0 !important;
    }
    
    /* GPU Donanım Hızlandırması */
    .main .block-container {
        transform: translateZ(0);
        -webkit-transform: translateZ(0);
        will-change: transform;
    }
    
    /* Üst Kurumsal Çizgi (Premium Turuncu) */
    header[data-testid="stHeader"] {
        border-top: 6px solid #f97316;
        background-color: #f8fafc;
    }
    
    /* Başlık stili */
    .main-title {
        background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-family: 'Montserrat', sans-serif;
        text-align: center;
        font-weight: 850;
        font-size: 2.3rem;
        margin-bottom: 0.2rem;
    }
    .main-subtitle {
        color: #64748b;
        font-family: 'Montserrat', sans-serif;
        text-align: center;
        font-size: 0.95rem;
        margin-bottom: 1.8rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Gelişmiş Bilgi Kartları (KPI Cards) */
    .metric-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 1.3rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        text-align: center;
        transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
        color: #334155;
    }
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 20px -3px rgba(249, 115, 22, 0.15);
        border-color: #f97316;
    }
    .metric-val {
        font-size: 2.0rem;
        font-weight: 800;
        margin: 0.3rem 0;
        color: #0f172a;
    }
    .metric-label {
        font-size: 0.8rem;
        color: #64748b;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    
    /* Stok Kart Stilleri */
    .stock-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.2rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
        margin-bottom: 1rem;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
        color: #334155;
    }
    .stock-card:hover {
        border-color: #f97316;
        box-shadow: 0 4px 12px rgba(249, 115, 22, 0.1);
    }
    
    /* Teklif Sihirbazı Fiyat Özet Kartı (Turuncu Glow) */
    .quote-result-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border: 2px solid #f97316;
        border-radius: 14px;
        padding: 1.5rem;
        box-shadow: 0 8px 30px rgba(249, 115, 22, 0.08);
        color: #334155;
    }
    
    /* Şeffaf Logo Stili */
    .logo-container {
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 10px;
        margin-bottom: 5px;
        background: transparent !important;
    }
    .logo-img {
        max-width: 200px;
        background: transparent !important;
    }
    
    /* Özelleştirilmiş Buton Stili (Turuncu Gradyan) */
    div.stButton > button { 
        background: linear-gradient(135deg, #ea580c 0%, #f97316 100%) !important; 
        color: white !important; 
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.6rem 1.8rem !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 4px 6px -1px rgba(249, 115, 22, 0.2) !important;
        width: 100%;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 15px -3px rgba(249, 115, 22, 0.3) !important;
    }
    [data-testid="stSidebar"] div.stButton {
        width: 100% !important;
    }
    [data-testid="stSidebar"] div.stButton > button {
        width: 100% !important;
        display: block !important;
    }
    
    /* Durum Etiketleri */
    .badge {
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: bold;
        font-size: 0.85rem;
        display: inline-block;
        text-align: center;
    }
    .badge-onay { background-color: #dcfce7; color: #166534; }
    .badge-bekle { background-color: #fef3c7; color: #92400e; }
    .badge-red { background-color: #fee2e2; color: #991b1b; }
    
    .badge-odeme-alindi { background-color: #dbeafe; color: #1e40af; }
    .badge-odeme-bekliyor { background-color: #f3f4f6; color: #374151; }
    .badge-odeme-gecikti { background-color: #fee2e2; color: #991b1b; }
    </style>
    """, unsafe_allow_html=True)

# --- VERİ TABANI DOSYA YOLLARI ---
FILE_ASANSOR = "asansor_verileri.csv"
FILE_STOK = "metal_stok.csv"
FILE_GIDERLER = "metal_giderler.csv"
FILE_GELIRLER = "metal_gelirler.csv"
FILE_SAC_FIYATLARI = "sac_fiyatlari.csv"
FILE_TEKLIFLER = "teklifler.csv"
FILE_IS_EMIRLERI = "is_emirleri.csv"
FILE_REVIZYON_TEKLIFLER = "revizyon_teklifler.csv"

def generate_pdf(teklif_no, hazirlayan, musteri_adi, sablon, secilen_sac, sac_kalinligi, net_agirlik, fire_orani, hammadde_maliyeti_eur, lazer_suresi, lazer_maliyeti_eur, bukum_suresi, bukum_maliyeti_eur, iscilik_suresi, iscilik_maliyeti_eur, sabit_gider_payi, sabit_gider_maliyeti_eur, toplam_maliyet_eur, liste_fiyati_eur, liste_fiyati_try, active_rate, iskonto_orani, iskonto_tutari_eur, kdv_orani, kdv_tutari_eur, genel_toplam_eur, detay_data=None, images_paths=None):
    from fpdf import FPDF
    
    class PDF(FPDF):
        def header(self):
            # Only draw header on Page 1
            if self.page != 1:
                return
            # One-page unified header
            logo_path = get_processed_logo_path()
            if logo_path:
                self.image(logo_path, 10, 6, 35, 13)
            else:
                self.set_font('Helvetica', 'B', 12)
                self.set_text_color(245, 158, 11)
                self.set_xy(10, 8)
                self.cell(35, 10, "AS43 GRUP", align="L")
                
            self.set_xy(48, 6)
            self.set_font('Helvetica', 'B', 12)
            self.set_text_color(245, 158, 11)
            self.cell(0, 6, 'AS43 GRUP LAZER & METAL ERP', ln=True, align='L')
            self.set_x(48)
            self.set_font('Helvetica', '', 8)
            self.set_text_color(100, 116, 139)
            self.cell(0, 4, 'Sac Kesim, Bukum, Operasyon ve Asansor Imalat Raporu', ln=True, align='L')
            
            self.set_draw_color(245, 158, 11)
            self.line(10, 21, 200, 21)
            
        def footer(self):
            self.set_y(-12)
            self.set_font('Helvetica', 'I', 7)
            self.set_text_color(148, 163, 184)
            self.cell(0, 5, 'AS43 ERP Raporlama ve Teklif Hizmetleri | Sayfa 1/1', align='C')

    def clean(t):
        if not t: return ""
        t = str(t)
        replacements = {
            'ı': 'i', 'İ': 'I', 'ş': 's', 'Ş': 'S',
            'ğ': 'g', 'Ğ': 'G', 'ü': 'u', 'Ü': 'U',
            'ö': 'o', 'Ö': 'O', 'ç': 'c', 'Ç': 'C',
            '€': 'EUR'
        }
        for k, v in replacements.items():
            t = t.replace(k, v)
        return t

    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Document Metadata (Right aligned in Header space)
    pdf.set_text_color(30, 41, 59)
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.set_xy(145, 5)
    pdf.cell(55, 4.5, f"Teklif No: {clean(teklif_no)}", ln=True, align='R')
    pdf.set_font('Helvetica', '', 7.5)
    pdf.set_x(145)
    pdf.cell(55, 4, f"Tarih: {datetime.date.today().strftime('%d.%m.%Y')}", ln=True, align='R')
    pdf.set_x(145)
    pdf.cell(55, 4, f"Hazirlayan: {clean(hazirlayan)}", ln=True, align='R')
    
    has_specs = detay_data and images_paths
    
    if has_specs:
        pdf.set_x(145)
        pdf.cell(55, 4, "Dokuman No: AS43-FRM-026 | Rev: 1", ln=True, align='R')
        
    pdf.ln(5)
    
    # Customer Details Block
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_text_color(245, 158, 11)
    pdf.cell(0, 6, "MUSTERI VE TEKLIF BILGILERI", ln=True)
    pdf.set_draw_color(245, 158, 11)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)
    
    y_detail = pdf.get_y() + 3
    
    # Line 1 details
    pdf.set_xy(12, y_detail)
    pdf.set_font('Helvetica', '', 8.5)
    pdf.cell(35, 5, "Musteri Adi:")
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.cell(60, 5, clean(musteri_adi))
    
    pdf.set_xy(110, y_detail)
    pdf.set_font('Helvetica', '', 8.5)
    pdf.cell(35, 5, "Sac Tipi & Kalinlik:")
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.cell(50, 5, f"{clean(secilen_sac)} ({sac_kalinligi} mm)")
    
    # Line 2 details
    y_detail += 5.5
    pdf.set_xy(12, y_detail)
    pdf.set_font('Helvetica', '', 8.5)
    pdf.cell(35, 5, "Urun Sablonu:")
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.cell(60, 5, clean(sablon))
    
    pdf.set_xy(110, y_detail)
    pdf.set_font('Helvetica', '', 8.5)
    pdf.cell(35, 5, "Net Agirlik & Fire:")
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.cell(50, 5, f"{net_agirlik:.2f} kg (Fire: %{fire_orani:.0f})")
    
    pdf.set_y(y_detail + 8)
    
    # Costs Table
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_text_color(245, 158, 11)
    pdf.cell(0, 6, "MALIYET VE OPERASYON DETAYLARI", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2.5)
    
    # Table Header
    pdf.set_fill_color(245, 158, 11)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.cell(85, 6.5, "   Maliyet Kalemi / Operasyon", 1, 0, 'L', fill=True)
    pdf.cell(50, 6.5, "Detay", 1, 0, 'C', fill=True)
    pdf.cell(55, 6.5, "Tutar (EUR)  ", 1, 1, 'R', fill=True)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', '', 8.5)
    pdf.set_fill_color(255, 251, 240) # Light cream fill
    
    pdf.cell(85, 5.5, "   Hammadde Maliyeti", 1, 0, 'L', fill=True)
    pdf.cell(50, 5.5, "", 1, 0, 'C', fill=True)
    pdf.cell(55, 5.5, f"{hammadde_maliyeti_eur:.2f} EUR  ", 1, 1, 'R', fill=True)
    
    pdf.cell(85, 5.5, "   Lazer Kesim Maliyeti", 1, 0, 'L', fill=False)
    pdf.cell(50, 5.5, "", 1, 0, 'C', fill=False)
    pdf.cell(55, 5.5, f"{lazer_maliyeti_eur:.2f} EUR  ", 1, 1, 'R', fill=False)
    
    pdf.cell(85, 5.5, "   Bukum Maliyeti", 1, 0, 'L', fill=True)
    pdf.cell(50, 5.5, "", 1, 0, 'C', fill=True)
    pdf.cell(55, 5.5, f"{bukum_maliyeti_eur:.2f} EUR  ", 1, 1, 'R', fill=True)
    
    pdf.cell(85, 5.5, "   Iscilik & Montaj Maliyeti", 1, 0, 'L', fill=False)
    pdf.cell(50, 5.5, "", 1, 0, 'C', fill=False)
    pdf.cell(55, 5.5, f"{iscilik_maliyeti_eur:.2f} EUR  ", 1, 1, 'R', fill=False)
    
    pdf.cell(85, 5.5, f"   Enerji & Sabit Giderler Payi (%{sabit_gider_payi})", 1, 0, 'L', fill=True)
    pdf.cell(50, 5.5, "", 1, 0, 'C', fill=True)
    pdf.cell(55, 5.5, f"{sabit_gider_maliyeti_eur:.2f} EUR  ", 1, 1, 'R', fill=True)
    
    # Totals rows
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.cell(135, 6, "Toplam Net Maliyet:  ", 1, 0, 'R')
    pdf.cell(55, 6, f"{toplam_maliyet_eur:.2f} EUR  ", 1, 1, 'R')
    
    pdf.cell(135, 5.5, "Liste Satis Fiyati (Brut):  ", 1, 0, 'R')
    pdf.cell(55, 5.5, f"{liste_fiyati_eur:.2f} EUR  ", 1, 1, 'R')
    
    pdf.cell(135, 5.5, f"Uygulanan Iskonto (%{iskonto_orani}):  ", 1, 0, 'R')
    pdf.cell(55, 5.5, f"- {iskonto_tutari_eur:.2f} EUR  ", 1, 1, 'R')
    
    pdf.cell(135, 5.5, "KDV Dahil Olmayan Ara Toplam:  ", 1, 0, 'R')
    pdf.cell(55, 5.5, f"{(liste_fiyati_eur - iskonto_tutari_eur):.2f} EUR  ", 1, 1, 'R')
    
    pdf.cell(135, 5.5, f"KDV (%{kdv_orani}):  ", 1, 0, 'R')
    pdf.cell(55, 5.5, f"{kdv_tutari_eur:.2f} EUR  ", 1, 1, 'R')
    
    # Grand Total
    pdf.set_fill_color(255, 237, 204) # Soft orange fill
    pdf.set_text_color(245, 158, 11)
    pdf.set_font('Helvetica', 'B', 9.5)
    pdf.cell(135, 8.5, "GENEL TOPLAM (KDV DAHIL):  ", 1, 0, 'R', fill=True)
    pdf.cell(55, 8.5, f"{genel_toplam_eur:.2f} EUR  ", 1, 1, 'R', fill=True)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', 'I', 7.5)
    pdf.cell(0, 5, f"Euro Kuru: {active_rate:.2f} TRY | TL Karsiligi: {(genel_toplam_eur * active_rate):,.2f} TL", ln=True, align='R')
    
    # ----------------------------------------------------
    # SECTION FOR ELEVATOR MODELS & SPECS (Only if active)
    # ----------------------------------------------------
    if has_specs:
        pdf.ln(2.5)
        
        # 1. Models Header
        pdf.set_fill_color(245, 158, 11)
        pdf.rect(10, pdf.get_y(), 190, 4.5, 'F')
        pdf.rect(10, pdf.get_y(), 190, 4.5)
        pdf.line(57.5, pdf.get_y(), 57.5, pdf.get_y() + 4.5)
        pdf.line(105, pdf.get_y(), 105, pdf.get_y() + 4.5)
        pdf.line(152.5, pdf.get_y(), 152.5, pdf.get_y() + 4.5)
        
        pdf.set_font("Helvetica", "B", 7)
        pdf.set_text_color(255, 255, 255)
        y_hdr = pdf.get_y()
        pdf.set_xy(10, y_hdr)
        pdf.cell(47.5, 4.5, "TABAN MODELI RESMI", align="C")
        pdf.set_xy(57.5, y_hdr)
        pdf.cell(47.5, 4.5, "KABIN MODELI RESMI", align="C")
        pdf.set_xy(105, y_hdr)
        pdf.cell(47.5, 4.5, "TAVAN MODELI RESMI", align="C")
        pdf.set_xy(152.5, y_hdr)
        pdf.cell(47.5, 4.5, "KUYU KESITI / OZEL", align="C")
        pdf.set_text_color(0, 0, 0)
        
        # 2. Image boxes
        pdf.rect(10, y_hdr + 4.5, 190, 20)
        pdf.line(57.5, y_hdr + 4.5, 57.5, y_hdr + 24.5)
        pdf.line(105, y_hdr + 4.5, 105, y_hdr + 24.5)
        pdf.line(152.5, y_hdr + 4.5, 152.5, y_hdr + 24.5)
        
        image_keys = ["taban", "kabin", "tavan", "kuyu"]
        for idx, key in enumerate(image_keys):
            img_path = images_paths.get(key)
            x_start = 10 + (idx * 47.5)
            if img_path and os.path.exists(img_path):
                try:
                    pdf.image(img_path, x_start + 2.5, y_hdr + 5.5, 42.5, 18)
                except Exception:
                    pass
                    
        # 3. Model labels
        pdf.rect(10, y_hdr + 24.5, 190, 5)
        pdf.line(57.5, y_hdr + 24.5, 57.5, y_hdr + 29.5)
        pdf.line(105, y_hdr + 24.5, 105, y_hdr + 29.5)
        pdf.line(152.5, y_hdr + 24.5, 152.5, y_hdr + 29.5)
        
        pdf.set_font("Helvetica", "B", 6)
        pdf.set_xy(10, y_hdr + 25)
        pdf.cell(47.5, 4, clean(f"Doseme: {detay_data.get('taban_modeli', '')}"), align="C")
        pdf.set_xy(57.5, y_hdr + 25)
        pdf.cell(47.5, 4, clean(f"Kabin: {detay_data.get('dim_kabin', 'Olcu Yok')}"), align="C")
        pdf.set_xy(105, y_hdr + 25)
        pdf.cell(47.5, 4, clean(f"Tavan: {detay_data.get('tavan_modeli', '')}"), align="C")
        pdf.set_xy(152.5, y_hdr + 25)
        pdf.cell(47.5, 4, clean(f"Kuyu: {detay_data.get('dim_kuyu', 'Olcu Yok')}"), align="C")
        
        # 4. Specifications
        pdf.ln(5.5)
        pdf.set_fill_color(245, 158, 11)
        pdf.rect(10, pdf.get_y(), 190, 4.5, 'F')
        pdf.rect(10, pdf.get_y(), 190, 4.5)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(255, 255, 255)
        pdf.set_xy(10, pdf.get_y())
        pdf.cell(190, 4.5, "TEKNIK ASANSOR SPECIFIKASYONLARI", align="C")
        pdf.set_text_color(0, 0, 0)
        
        y_spec_start = pdf.get_y() + 4.5
        pdf.rect(10, y_spec_start, 190, 28)
        pdf.line(105, y_spec_start, 105, y_spec_start + 28)
        for i in range(1, 8):
            y_l = y_spec_start + (i * 3.5)
            pdf.line(10, y_l, 200, y_l)
            
        left_specs = [
            ("Kapasite", clean(detay_data.get("kapasite", "")) + " kg"),
            ("Hiz", clean(detay_data.get("hiz", "")) + " m/s"),
            ("Durak", clean(detay_data.get("durak", "")) + " Ad."),
            ("Giris Sayisi", clean(detay_data.get("giris_sayisi", ""))),
            ("Aski Tipi", clean(detay_data.get("aski_tipi", ""))),
            ("Kuyu Tipi", clean(detay_data.get("kuyu_tipi", ""))),
            ("Ana Ray Olcusu", clean(detay_data.get("ana_ray", ""))),
            ("Ana Ray Arasi Mesafesi", clean(detay_data.get("ana_ray_arasi", "")))
        ]
        right_specs = [
            ("Kabin Modeli", clean(detay_data.get("kabin_modeli", ""))),
            ("Kabin Kaplamasi", clean(detay_data.get("kabin_kaplama", ""))),
            ("Doseme Tipi", clean(detay_data.get("doseme_tipi", ""))),
            ("Aksesuar Kaplamasi", clean(detay_data.get("aksesuar_kaplama", ""))),
            ("Kapi Giris Kaplamasi", clean(detay_data.get("kapi_giris_kaplama", ""))),
            ("Tavan Modeli", clean(detay_data.get("tavan_modeli", ""))),
            ("Taban Modeli", clean(detay_data.get("taban_modeli", ""))),
            ("Ayna Yeri ve Olcusu", clean(detay_data.get("ayna_detay", "")))
        ]
        
        pdf.set_font("Helvetica", "B", 6.5)
        for idx, (label, val) in enumerate(left_specs):
            y_pos = y_spec_start + 0.5 + (idx * 3.5)
            pdf.set_xy(12, y_pos)
            pdf.cell(45, 3, label + ":")
            
            val_str = str(val)
            font_size = 6.5
            if len(val_str) > 30:
                font_size = 5.2
            elif len(val_str) > 24:
                font_size = 5.8
                
            pdf.set_font("Helvetica", "", font_size)
            pdf.set_xy(54, y_pos)
            pdf.cell(45, 3, val_str)
            pdf.set_font("Helvetica", "B", 6.5)
            
        for idx, (label, val) in enumerate(right_specs):
            y_pos = y_spec_start + 0.5 + (idx * 3.5)
            pdf.set_xy(107, y_pos)
            pdf.cell(45, 3, label + ":")
            
            val_str = str(val)
            font_size = 6.5
            if len(val_str) > 30:
                font_size = 5.2
            elif len(val_str) > 24:
                font_size = 5.8
                
            pdf.set_font("Helvetica", "", font_size)
            pdf.set_xy(149, y_pos)
            pdf.cell(45, 3, val_str)
            pdf.set_font("Helvetica", "B", 6.5)
            
        # 5. Note
        pdf.set_xy(10, y_spec_start + 28.5)
        pdf.rect(10, pdf.get_y(), 190, 10)
        pdf.set_font("Helvetica", "B", 6.5)
        pdf.set_xy(12, pdf.get_y() + 0.5)
        pdf.cell(10, 3, "NOT:")
        pdf.set_font("Helvetica", "", 6)
        pdf.set_xy(22, pdf.get_y())
        pdf.multi_cell(176, 2.5, clean(detay_data.get("not", "")))
        
    # ----------------------------------------------------
    # SIGNATURE BLOCK (Unified bottom of page 1)
    # ----------------------------------------------------
    y_sig = pdf.get_y() + 8
    
    pdf.set_y(y_sig)
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.set_text_color(245, 158, 11)
    pdf.cell(0, 5, "KASE VE IMZA ONAY ALANI", ln=True)
    pdf.set_draw_color(245, 158, 11)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(2.5)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', 'B', 8.5)
    y_start = pdf.get_y()
    
    pdf.set_xy(15, y_start)
    pdf.cell(80, 4, "AS43 GRUP LAZER & METAL", ln=True, align='C')
    pdf.set_x(15)
    pdf.set_font('Helvetica', '', 7.5)
    pdf.cell(80, 3.5, "(Firma Kase & Yetkili Imza)", ln=True, align='C')
    pdf.ln(9)
    pdf.set_x(15)
    pdf.cell(80, 3.5, "____________________________", ln=True, align='C')
    
    pdf.set_xy(110, y_start)
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.cell(80, 4, clean(musteri_adi), ln=True, align='C')
    pdf.set_xy(110, pdf.get_y())
    pdf.set_font('Helvetica', '', 7.5)
    pdf.cell(80, 3.5, "(Alici Firma Kase & Imza)", ln=True, align='C')
    pdf.ln(9)
    pdf.set_xy(110, pdf.get_y())
    pdf.cell(80, 3.5, "____________________________", ln=True, align='C')
    
    # --- PAGE 2: GENEL SARTLAR & ISVEREN SORUMLULUKLARI ---
    pdf.add_page()
    pdf.set_margins(15, 15, 15)
    pdf.set_xy(15, 15)
    
    # Header box on Page 2
    pdf.set_draw_color(0, 0, 0)
    pdf.rect(15, 15, 180, 15)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(180, 15, "EK-1: GENEL SARTLAR VE ISVEREN SORUMLULUKLARI", 0, 1, "C")
    pdf.ln(5)
    
    # Section 1: Montaj Öncesi İşverene Ait İşler
    pdf.set_fill_color(245, 158, 11)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(180, 6, "  1. MONTAJ ONCESI ISVERENE AIT ISLER (Karsi Tarafin Yapmasi Gerekenler)", 0, 1, "L", fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.ln(2)
    
    items = [
        "1. Asansor kuyu icerisinde yapilmasi gereken siva, alci, iskele ve boya isleri.",
        "2. Asansor kapi kenarlarinin tamirat, boya ve kaplama islemleri.",
        "3. Kumanda panosunun yanina 380V besleme enerjisinin getirilmesi.",
        "4. Kuyu dibi temizligi, kuyu dibi merdiveni ve kuyu bolunmesi profillerinin saglamlastirilmasi.",
        "5. Montaji biten tesislerin, teslim/gecici kabul tarihine kadar korunmasi isverene aittir."
    ]
    for item in items:
        pdf.set_x(15)
        pdf.multi_cell(180, 4.5, clean(item))
    pdf.ln(4)
    
    # Section 2: Emniyet ile İlgili Hususlar
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_x(15)
    pdf.cell(180, 6, "  2. EMNIYET ILE ILGILI HUSUSLAR", 0, 1, "L", fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.ln(2)
    
    safety_text = (
        "ISVEREN, is ve isci guvenligi ile ilgili bilumum gorevleri yapmakla yukumludur. "
        "Calisma Bakanligi'nin is guvenligi talimatlari geregi saniyede alinmasi gereken "
        "tedbirlerin korunmasi ve uygulanmasi isverenin sorumlulugundadir."
    )
    pdf.set_x(15)
    pdf.multi_cell(180, 4.5, clean(safety_text))
    pdf.ln(4)
    
    # Section 3: Bakım ve Garanti Süresi
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_x(15)
    pdf.cell(180, 6, "  3. BAKIM VE GARANTI SURESI", 0, 1, "L", fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.ln(2)
    
    warranty_text = (
        "Teslim edilen tum ekipmanlar malzeme, iscilik ve montaj hatalarina karsi gecici kabulden itibaren "
        "36 (Otuz alti) ay sureyle garanti kapsamindadir. Garanti suresinin gecerli kalabilmesi icin "
        "bedeli mukabili bakim anlasmasinin asansoru monte eden yetkili firma ile yapilmis olmasi sarttir."
    )
    pdf.set_x(15)
    pdf.multi_cell(180, 4.5, clean(warranty_text))
    
    # EK-1 Kaşe ve İmza Onay Alanı
    pdf.ln(10)
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.set_text_color(245, 158, 11)
    pdf.set_x(15)
    pdf.cell(0, 5, "EK-1 SORUMLULUK ONAY ALANI", ln=True)
    pdf.set_draw_color(245, 158, 11)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(2.5)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', 'B', 8)
    y_sig_p2 = pdf.get_y()
    
    pdf.set_xy(15, y_sig_p2)
    pdf.cell(85, 4, "AS43 GRUP LAZER & METAL", ln=True, align='C')
    pdf.set_x(15)
    pdf.set_font('Helvetica', '', 7)
    pdf.cell(85, 3.5, "(Yuklenici Kase & Yetkili Imza)", ln=True, align='C')
    pdf.ln(6)
    pdf.set_x(15)
    pdf.cell(85, 3.5, "____________________________", ln=True, align='C')
    
    pdf.set_xy(110, y_sig_p2)
    pdf.set_font('Helvetica', 'B', 8)
    pdf.cell(85, 4, clean(musteri_adi), ln=True, align='C')
    pdf.set_xy(110, pdf.get_y())
    pdf.set_font('Helvetica', '', 7)
    pdf.cell(85, 3.5, "(Alici Kase & Yetkili Imza)", ln=True, align='C')
    pdf.ln(6)
    pdf.set_xy(110, pdf.get_y())
    pdf.cell(85, 3.5, "____________________________", ln=True, align='C')
    
    out = pdf.output(dest='S')
    if isinstance(out, str):
        return out.encode('latin1')
    return bytes(out)

def generate_asansor_imalat_pdf(data, images):
    from fpdf import FPDF
    
    class PDF(FPDF):
        def header(self):
            pass
        def footer(self):
            pass

    def clean(t):
        if not t: return ""
        t = str(t)
        replacements = {
            'ı': 'i', 'İ': 'I', 'ş': 's', 'Ş': 'S',
            'ğ': 'g', 'Ğ': 'G', 'ü': 'u', 'Ü': 'U',
            'ö': 'o', 'Ö': 'O', 'ç': 'c', 'Ç': 'C',
            '€': 'EUR', '’': "'", '‘': "'", '”': '"', '“': '"'
        }
        for k, v in replacements.items():
            t = t.replace(k, v)
        return t

    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_margins(10, 10, 10)
    pdf.set_auto_page_break(False)
    
    # 1. HEADER SECTION
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(0.3)
    pdf.rect(10, 10, 190, 22) # Main header rect
    pdf.line(75, 10, 75, 32)
    
    logo_path = get_processed_logo_path()
    if logo_path:
        pdf.image(logo_path, 20, 14, 45)
    else:
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_xy(12, 18)
        pdf.cell(58, 8, "AS43 GRUP", align="C")
        
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_xy(75, 18)
    pdf.cell(70, 6, "KABIN URETIM IS EMRI", align="C")
    
    # Sağ Bölüm Çizgileri
    pdf.line(145, 10, 145, 32)
    pdf.line(145, 15.5, 200, 15.5)
    pdf.line(145, 21, 200, 21)
    pdf.line(145, 26.5, 200, 26.5)
    pdf.line(175, 10, 175, 21) # Row 1 dikey çizgi
    
    # Satır 1 - Sol (Döküman No)
    pdf.set_font("Helvetica", "B", 5.5)
    pdf.set_xy(146, 10.5)
    pdf.cell(28, 2.5, "DOKUMAN NO:", align="L")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(146, 12.8)
    pdf.cell(28, 2.5, "AS43-FRM-026", align="L")
    
    # Satır 1 - Sağ (Revizyon No)
    pdf.set_font("Helvetica", "B", 5.5)
    pdf.set_xy(176, 10.5)
    pdf.cell(23, 2.5, "REVIZYON NO:", align="L")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(176, 12.8)
    pdf.cell(23, 2.5, "1", align="L")
    
    # Satır 2 - Yayın Tarihi
    pdf.set_font("Helvetica", "B", 5.5)
    pdf.set_xy(146, 16)
    pdf.cell(52, 2.5, "YAYIN TARIHI:", align="L")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(146, 18.2)
    pdf.cell(52, 2.5, "15.12.2022", align="L")
    
    # Satır 3 - Revizyon Tarihi
    pdf.set_font("Helvetica", "B", 5.5)
    pdf.set_xy(146, 21.5)
    pdf.cell(52, 2.5, "REVIZYON TARIHI:", align="L")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(146, 23.7)
    pdf.cell(52, 2.5, "01.06.2023", align="L")
    
    # Satır 4 - Sayfa No
    pdf.set_font("Helvetica", "B", 5.5)
    pdf.set_xy(146, 27)
    pdf.cell(52, 2.5, "SAYFA NO:", align="L")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(146, 29.2)
    pdf.cell(52, 2.5, "1 / 1", align="L")
    
    # 2. IMALAT TEKLIF TALEP FORMU HEADER BAR
    pdf.set_fill_color(245, 158, 11) # Orange Header
    pdf.rect(10, 32, 190, 5, 'F')
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(10, 32)
    pdf.cell(190, 5, "KABIN URETIM IS EMRI", align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.rect(10, 32, 190, 5)
    
    # 3. FIRMA / SIPARIS NO (Referans kaldırıldı)
    pdf.rect(10, 37, 190, 12)
    pdf.line(100, 37, 100, 49)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_xy(12, 39)
    pdf.cell(20, 4, "Firma:")
    pdf.set_xy(12, 44)
    pdf.cell(20, 4, "Siparis No:")
    
    pdf.set_font("Helvetica", "", 7)
    pdf.set_xy(35, 39)
    pdf.cell(60, 4, clean(data.get("firma", "")))
    pdf.set_xy(35, 44)
    pdf.cell(60, 4, clean(data.get("siparis_no", "")))
    
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_xy(110, 40)
    pdf.cell(80, 6, clean(data.get("teklif_no", "")), align="C")
    
    # 4. KABIN OZELLIKLERI HEADER
    pdf.set_fill_color(245, 158, 11)
    pdf.rect(10, 49, 190, 5, 'F')
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(10, 49)
    pdf.cell(190, 5, "KABIN OZELLIKLERI", align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.rect(10, 49, 190, 5)
    
    # 5. KABIN OZELLIKLERI GRID
    pdf.rect(10, 54, 190, 50)
    pdf.line(105, 54, 105, 104)
    
    for i in range(1, 10):
        y_line = 54 + (i * 5)
        pdf.line(10, y_line, 200, y_line)
        
    left_specs = [
        ("Kapasite", clean(data.get("kapasite", "")) + " kg"),
        ("Hiz", clean(data.get("hiz", "")) + " m/s"),
        ("Kabin Genislik x Derinlik", clean(data.get("kabin_gen_der", ""))),
        ("Seyir / Son Kat / Kuyu D.", clean(data.get("seyir_detay", ""))),
        ("Durak", clean(data.get("durak", "")) + " Ad."),
        ("Giris Sayisi", clean(data.get("giris_sayisi", ""))),
        ("Aski Tipi", clean(data.get("aski_tipi", ""))),
        ("Kuyu Tipi", clean(data.get("kuyu_tipi", ""))),
        ("Ana Ray Olcusu", clean(data.get("ana_ray", ""))),
        ("Ana Ray Arasi Mesafesi", clean(data.get("ana_ray_arasi", "")))
    ]
    right_specs = [
        ("Kabin Modeli", clean(data.get("kabin_modeli", ""))),
        ("Kabin Kaplamasi", clean(data.get("kabin_kaplama", ""))),
        ("Doseme Tipi", clean(data.get("doseme_tipi", ""))),
        ("Aksesuar Kaplamasi", clean(data.get("aksesuar_kaplama", ""))),
        ("Kapi Giris Kaplamasi", clean(data.get("kapi_giris_kaplama", ""))),
        ("Tavan Modeli", clean(data.get("tavan_modeli", ""))),
        ("Taban Modeli", clean(data.get("taban_modeli", ""))),
        ("Ayna Yeri ve Olcusu", clean(data.get("ayna_detay", ""))),
        ("Kabin Sabitleme Kiti", clean(data.get("sabitleme_kit", ""))),
        ("Asiri Yuk Sistemi", clean(data.get("asiri_yuk", "")))
    ]
    
    pdf.set_font("Helvetica", "B", 7)
    for idx, (label, val) in enumerate(left_specs):
        y_pos = 55 + (idx * 5)
        pdf.set_xy(12, y_pos)
        pdf.cell(45, 4, label + ":")
        pdf.set_font("Helvetica", "", 7)
        pdf.set_xy(57, y_pos)
        pdf.cell(45, 4, str(val))
        pdf.set_font("Helvetica", "B", 7)
        
    for idx, (label, val) in enumerate(right_specs):
        y_pos = 55 + (idx * 5)
        pdf.set_xy(107, y_pos)
        pdf.cell(45, 4, label + ":")
        pdf.set_font("Helvetica", "", 7)
        pdf.set_xy(152, y_pos)
        pdf.cell(45, 4, str(val))
        pdf.set_font("Helvetica", "B", 7)
        
    # 6. NOT SECTION
    pdf.rect(10, 104, 190, 12)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_xy(12, 105)
    pdf.cell(10, 4, "NOT:")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(22, 105)
    pdf.multi_cell(176, 3, clean(data.get("not", "")))
    
    # 7. IMAGE SLOTS
    pdf.set_fill_color(245, 158, 11)
    pdf.rect(10, 116, 190, 5, 'F')
    pdf.rect(10, 116, 190, 5)
    pdf.line(57.5, 116, 57.5, 121)
    pdf.line(105, 116, 105, 121)
    pdf.line(152.5, 116, 152.5, 121)
    
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(10, 116)
    pdf.cell(47.5, 5, "TABAN MODELI RESMI", align="C")
    pdf.set_xy(57.5, 116)
    pdf.cell(47.5, 5, "KABIN MODELI RESMI", align="C")
    pdf.set_xy(105, 116)
    pdf.cell(47.5, 5, "TAVAN MODELI RESMI", align="C")
    pdf.set_xy(152.5, 116)
    pdf.cell(47.5, 5, "KUYU KESITI / OZEL", align="C")
    pdf.set_text_color(0, 0, 0)
    
    pdf.rect(10, 121, 190, 30)
    pdf.line(57.5, 121, 57.5, 151)
    pdf.line(105, 121, 105, 151)
    pdf.line(152.5, 121, 152.5, 151)
    
    image_keys = ["taban", "kabin", "tavan", "kuyu"]
    for idx, key in enumerate(image_keys):
        img_path = images.get(key)
        x_start = 10 + (idx * 47.5)
        if img_path and os.path.exists(img_path):
            try:
                pdf.image(img_path, x_start + 2, 122, 43.5, 28)
            except Exception:
                pass
            
    pdf.rect(10, 151, 190, 6)
    pdf.line(57.5, 151, 57.5, 157)
    pdf.line(105, 151, 105, 157)
    pdf.line(152.5, 151, 152.5, 157)
    pdf.set_font("Helvetica", "B", 6.5)
    
    pdf.set_xy(10, 152)
    pdf.cell(47.5, 4, clean(f"Doseme: {data.get('taban_modeli', '')}"), align="C")
    pdf.set_xy(57.5, 152)
    pdf.cell(47.5, 4, clean(f"Kabin: {data.get('dim_kabin', 'Olcu Yok')}"), align="C")
    pdf.set_xy(105, 152)
    pdf.cell(47.5, 4, clean(f"Tavan: {data.get('tavan_modeli', '')}"), align="C")
    pdf.set_xy(152.5, 152)
    pdf.cell(47.5, 4, clean(f"Kuyu: {data.get('dim_kuyu', 'Olcu Yok')}"), align="C")
    
    # 8. AGIRLIK SASESI & MAKINE MOTOR BILGILERI
    pdf.set_fill_color(245, 158, 11)
    pdf.rect(10, 157, 190, 5, 'F')
    pdf.rect(10, 157, 190, 5)
    pdf.line(105, 157, 105, 162)
    
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_xy(10, 157)
    pdf.cell(95, 5, "Agirlik Sasesi", align="C")
    pdf.set_xy(105, 157)
    pdf.cell(95, 5, "Makine-Motor ve Makine Sasesi Bilgileri", align="C")
    pdf.set_text_color(0, 0, 0)
    
    pdf.rect(10, 162, 190, 16)
    pdf.line(105, 162, 105, 178)
    pdf.line(10, 170, 200, 170)
    
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_xy(12, 163)
    pdf.cell(40, 3, "Agirlik Sasesi:")
    pdf.set_xy(12, 166)
    pdf.cell(40, 3, "Agirlik Ray Arasi:")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(42, 163)
    pdf.cell(50, 3, clean(data.get("agirlik_sasesi", "")))
    pdf.set_xy(42, 166)
    pdf.cell(50, 3, clean(data.get("agirlik_ray_arasi", "")) + " cm")
    
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_xy(107, 163)
    pdf.cell(40, 3, "Makine Sasesi:")
    pdf.set_xy(107, 166)
    pdf.cell(40, 3, "Motor Marka:")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(137, 163)
    pdf.cell(50, 3, clean(data.get("makine_sasesi", "")))
    pdf.set_xy(137, 166)
    pdf.cell(50, 3, clean(data.get("motor_marka", "")))
    
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_xy(12, 171)
    pdf.cell(40, 3, "Agirlik Adet:")
    pdf.set_xy(12, 174)
    pdf.cell(40, 3, "Agirlik Ray Olcusu:")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(42, 171)
    pdf.cell(50, 3, clean(data.get("agirlik_adet", "")))
    pdf.set_xy(42, 174)
    pdf.cell(50, 3, clean(data.get("agirlik_ray_olcu", "")))
    
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_xy(107, 171)
    pdf.cell(40, 3, "Kasnak Olculeri:")
    pdf.set_xy(107, 174)
    pdf.cell(40, 3, "Seperator (K. Agirlik):")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(137, 171)
    pdf.cell(50, 3, clean(data.get("kasnak_olculeri", "")))
    pdf.set_xy(137, 174)
    pdf.cell(50, 3, clean(data.get("seperator", "")))
    
    # 9. KAPI OLCU VE OZELLIKLERI
    pdf.set_fill_color(245, 158, 11)
    pdf.rect(10, 178, 190, 5, 'F')
    pdf.rect(10, 178, 190, 5)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_xy(10, 178)
    pdf.cell(190, 5, "Kapi Olcu ve Ozellikleri", align="C")
    pdf.set_text_color(0, 0, 0)
    
    pdf.rect(10, 183, 190, 20)
    pdf.line(105, 183, 105, 203)
    pdf.line(10, 193, 200, 193)
    
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_xy(12, 184)
    pdf.cell(45, 3, "Genislik x Yukseklik:")
    pdf.set_xy(12, 187)
    pdf.cell(45, 3, "Kabin Kapi Adedi:")
    pdf.set_xy(12, 190)
    pdf.cell(45, 3, "Model:")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(57, 184)
    pdf.cell(45, 3, clean(data.get("kapi_gen_yuk", "")))
    pdf.set_xy(57, 187)
    pdf.cell(45, 3, clean(data.get("kabin_kapi_adedi", "")))
    pdf.set_xy(57, 190)
    pdf.cell(45, 3, clean(data.get("kapi_model", "")))
    
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_xy(107, 184)
    pdf.cell(45, 3, "Kat Kapi Adedi:")
    pdf.set_xy(107, 187)
    pdf.cell(45, 3, "Yon 1:")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(152, 184)
    pdf.cell(45, 3, clean(data.get("kat_kapi_adedi", "")))
    pdf.set_xy(152, 187)
    pdf.cell(45, 3, clean(data.get("kapi_yon", "")))
    
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_xy(12, 194)
    pdf.cell(45, 3, "Yon 1 / Kaplama:")
    pdf.set_xy(12, 197)
    pdf.cell(45, 3, "NOT:")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(57, 194)
    pdf.cell(45, 3, clean(data.get("kapi_kaplama", "")))
    pdf.set_xy(57, 197)
    pdf.cell(45, 3, clean(data.get("kapi_not", "")))
    
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_xy(107, 194)
    pdf.cell(45, 3, "Kasa Kaplama:")
    pdf.set_xy(107, 197)
    pdf.cell(45, 3, "Panel Kaplama:")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(152, 194)
    pdf.cell(45, 3, clean(data.get("kasa_kaplama", "")))
    pdf.set_xy(152, 197)
    pdf.cell(45, 3, clean(data.get("panel_kaplama", "")))
    
    # 10. KUMANDA PANOSU
    pdf.set_fill_color(245, 158, 11)
    pdf.rect(10, 203, 190, 5, 'F')
    pdf.rect(10, 203, 190, 5)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_xy(10, 203)
    pdf.cell(190, 5, "Kumanda Panosu", align="C")
    pdf.set_text_color(0, 0, 0)
    
    pdf.rect(10, 208, 190, 15)
    pdf.line(105, 208, 105, 223)
    pdf.line(10, 215.5, 200, 215.5)
    
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_xy(12, 209)
    pdf.cell(45, 3, "Adet:")
    pdf.set_xy(12, 212)
    pdf.cell(45, 3, "Guc:")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(57, 209)
    pdf.cell(45, 3, clean(data.get("pano_adet", "")))
    pdf.set_xy(57, 212)
    pdf.cell(45, 3, clean(data.get("pano_guc", "")))
    
    # Pano Tipi ve Surucu imalattan kaldırıldı
    
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_xy(12, 216.5)
    pdf.cell(45, 3, "Kumanda Karti:")
    pdf.set_xy(12, 219.5)
    pdf.cell(45, 3, "Salt Malzeme:")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(57, 216.5)
    pdf.cell(45, 3, clean(data.get("pano_kart", "")))
    pdf.set_xy(57, 219.5)
    pdf.cell(45, 3, clean(data.get("pano_salt", "")))
    
    pdf.set_font("Helvetica", "B", 6.5)
    pdf.set_xy(107, 216.5)
    pdf.cell(45, 3, "Konum Yeri:")
    pdf.set_xy(107, 219.5)
    pdf.cell(45, 3, "NOT:")
    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_xy(152, 216.5)
    pdf.cell(45, 3, clean(data.get("pano_konum", "")))
    pdf.set_xy(152, 219.5)
    pdf.cell(45, 3, clean(data.get("pano_not", "")))
    
    # 11. MUSTERI TEMSILCISI & IMALAT MUDURU SIGNATURE AREA
    pdf.set_fill_color(245, 158, 11)
    pdf.rect(10, 223, 190, 5, 'F')
    pdf.rect(10, 223, 190, 5)
    pdf.line(105, 223, 105, 228)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_xy(10, 223)
    pdf.cell(95, 5, "Musteri Temsilcisi", align="C")
    pdf.set_xy(105, 223)
    pdf.cell(95, 5, "Imalat Muduru", align="C")
    pdf.set_text_color(0, 0, 0)
    
    pdf.rect(10, 228, 190, 25)
    pdf.line(105, 228, 105, 253)
    
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_xy(12, 230)
    pdf.cell(50, 4, "Adi Soyadi:")
    pdf.set_xy(12, 234)
    pdf.cell(50, 4, "Tarih / Imza:")
    pdf.set_font("Helvetica", "", 7)
    pdf.set_xy(32, 230)
    pdf.cell(60, 4, clean(data.get("musteri_temsilcisi", "")))
    pdf.set_xy(12, 245)
    pdf.set_font("Helvetica", "B", 7)
    pdf.cell(80, 4, "**Bilgilerin Dogru Oldugunu Onayliyorum.**", align="C")
    
    pdf.set_xy(107, 230)
    pdf.cell(50, 4, "Adi Soyadi:")
    pdf.set_xy(107, 234)
    pdf.cell(50, 4, "Tarih / Imza:")
    pdf.set_font("Helvetica", "", 7)
    pdf.set_xy(127, 230)
    pdf.cell(60, 4, clean(data.get("imalat_muduru", "")))
    pdf.set_xy(107, 245)
    pdf.set_font("Helvetica", "B", 7)
    pdf.cell(80, 4, "**Imalata Engel Durum Tespit Edilmemistir.**", align="C")
    
    # Planlanan Imalat Teslim Tarihleri imalattan kaldirildi
        
    # --- PAGE 2: GENEL SARTLAR & ISVEREN SORUMLULUKLARI ---
    pdf.add_page()
    pdf.set_margins(15, 15, 15)
    pdf.set_xy(15, 15)
    
    # Header box on Page 2
    pdf.set_draw_color(0, 0, 0)
    pdf.rect(15, 15, 180, 15)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(180, 15, "EK-1: GENEL SARTLAR VE ISVEREN SORUMLULUKLARI", 0, 1, "C")
    pdf.ln(5)
    
    # Section 1: Montaj Öncesi İşverene Ait İşler
    pdf.set_fill_color(245, 158, 11)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(180, 6, "  1. MONTAJ ONCESI ISVERENE AIT ISLER (Karsi Tarafin Yapmasi Gerekenler)", 0, 1, "L", fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.ln(2)
    
    items = [
        "1. Asansor kuyu icerisinde yapilmasi gereken siva, alci, iskele ve boya isleri.",
        "2. Asansor kapi kenarlarinin tamirat, boya ve kaplama islemleri.",
        "3. Kumanda panosunun yanina 380V besleme enerjisinin getirilmesi.",
        "4. Kuyu dibi temizligi, kuyu dibi merdiveni ve kuyu bolunmesi profillerinin saglamlastirilmasi.",
        "5. Montaji biten tesislerin, teslim/gecici kabul tarihine kadar korunmasi isverene aittir."
    ]
    for item in items:
        pdf.set_x(15)
        pdf.multi_cell(180, 4.5, clean(item))
    pdf.ln(4)
    
    # Section 2: Emniyet ile İlgili Hususlar
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_x(15)
    pdf.cell(180, 6, "  2. EMNIYET ILE ILGILI HUSUSLAR", 0, 1, "L", fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.ln(2)
    
    safety_text = (
        "ISVEREN, is ve isci guvenligi ile ilgili bilumum gorevleri yapmakla yukumludur. "
        "Calisma Bakanligi'nin is guvenligi talimatlari geregi saniyede alinmasi gereken "
        "tedbirlerin korunmasi ve uygulanmasi isverenin sorumlulugundadir."
    )
    pdf.set_x(15)
    pdf.multi_cell(180, 4.5, clean(safety_text))
    pdf.ln(4)
    
    # Section 3: Bakım ve Garanti Süresi
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_x(15)
    pdf.cell(180, 6, "  3. BAKIM VE GARANTI SURESI", 0, 1, "L", fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.ln(2)
    
    warranty_text = (
        "Teslim edilen tum ekipmanlar malzeme, iscilik ve montaj hatalarina karsi gecici kabulden itibaren "
        "36 (Otuz alti) ay sureyle garanti kapsamindadir. Garanti suresinin gecerli kalabilmesi icin "
        "bedeli mukabili bakim anlasmasinin asansoru monte eden yetkili firma ile yapilmis olmasi sarttir."
    )
    pdf.set_x(15)
    pdf.multi_cell(180, 4.5, clean(warranty_text))
    
    # EK-1 Kaşe ve İmza Onay Alanı
    pdf.ln(10)
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.set_text_color(245, 158, 11)
    pdf.set_x(15)
    pdf.cell(0, 5, "EK-1 SORUMLULUK ONAY ALANI", ln=True)
    pdf.set_draw_color(245, 158, 11)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(2.5)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', 'B', 8)
    y_sig_p2 = pdf.get_y()
    
    pdf.set_xy(15, y_sig_p2)
    pdf.cell(85, 4, "AS43 GRUP LAZER & METAL", ln=True, align='C')
    pdf.set_x(15)
    pdf.set_font('Helvetica', '', 7)
    pdf.cell(85, 3.5, "(Yuklenici Kase & Yetkili Imza)", ln=True, align='C')
    pdf.ln(6)
    pdf.set_x(15)
    pdf.cell(85, 3.5, "____________________________", ln=True, align='C')
    
    pdf.set_xy(110, y_sig_p2)
    pdf.set_font('Helvetica', 'B', 8)
    pdf.cell(85, 4, clean(data.get("firma", "Isveren")), ln=True, align='C')
    pdf.set_xy(110, pdf.get_y())
    pdf.set_font('Helvetica', '', 7)
    pdf.cell(85, 3.5, "(Isveren Kase & Yetkili Imza)", ln=True, align='C')
    pdf.ln(6)
    pdf.set_xy(110, pdf.get_y())
    pdf.cell(85, 3.5, "____________________________", ln=True, align='C')
    
    out = pdf.output(dest='S')
    if isinstance(out, str):
        return out.encode('latin1')
    return bytes(out)

def generate_revizyon_pdf(data, rows):
    from fpdf import FPDF
    
    class PDF(FPDF):
        def header(self):
            pass
        def footer(self):
            pass

    def clean(t):
        if not t: return ""
        t = str(t)
        replacements = {
            'ı': 'i', 'İ': 'I', 'ş': 's', 'Ş': 'S',
            'ğ': 'g', 'Ğ': 'G', 'ü': 'u', 'Ü': 'U',
            'ö': 'o', 'Ö': 'O', 'ç': 'c', 'Ç': 'C',
            '€': 'EUR', '’': "'", '‘': "'", '”': '"', '“': '"'
        }
        for k, v in replacements.items():
            t = t.replace(k, v)
        return t

    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_margins(10, 10, 10)
    pdf.set_auto_page_break(False)
    
    # 1. LOGO AND COMPANY TITLE HEADER
    logo_path = get_processed_logo_path()
    if logo_path:
        pdf.image(logo_path, 12, 10, 32)
    else:
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_xy(12, 12)
        pdf.cell(32, 10, "AS43 GRUP")
        
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_xy(48, 8)
    pdf.cell(140, 5, "REVIZYON TEKLIFI", ln=True, align="C")
    
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_x(48)
    pdf.cell(140, 4.2, "Pirler Mh. A.Mustafa Pasa Sk. 13 Turkel Apt. K.1 D.13 KUTAHYA", ln=True, align="C")
    pdf.set_x(48)
    pdf.cell(140, 4.2, "AS 43 ULUCA KARDESLER ASANSOR IMALAT MONTAJ INSAAT SAN.TIC.PAZ.LTD.STI.", ln=True, align="C")
    pdf.set_x(48)
    pdf.cell(140, 4.2, "TEL: 0274 216 30 81  FAX: 0274 216 30 43  E-posta: asulu43@gmail.com", ln=True, align="C")
    
    pdf.ln(5)
    
    # 2. METADATA TABLE (Double column)
    y_meta = pdf.get_y()
    pdf.rect(10, y_meta, 190, 24)
    # Draw grid lines
    pdf.line(10, y_meta + 6, 200, y_meta + 6)
    pdf.line(10, y_meta + 12, 200, y_meta + 12)
    pdf.line(10, y_meta + 18, 200, y_meta + 18)
    pdf.line(125, y_meta, 125, y_meta + 24) # Column split
    
    # Labels
    pdf.set_font("Helvetica", "B", 6.5)
    # Row 1
    pdf.set_xy(11, y_meta + 1)
    pdf.cell(35, 4, "BINA ADI / ADRESI:")
    pdf.set_xy(126, y_meta + 1)
    pdf.cell(35, 4, "KONTROL RAPOR NUMARASI:")
    # Row 2
    pdf.set_xy(11, y_meta + 7)
    pdf.cell(35, 4, "BINA SORUMLUSU / TEL NO:")
    pdf.set_xy(126, y_meta + 7)
    pdf.cell(35, 4, "KONTROL RAPOR TARIHI:")
    # Row 3
    pdf.set_xy(11, y_meta + 13)
    pdf.cell(35, 4, "TEKLIF NUMARASI:")
    pdf.set_xy(126, y_meta + 13)
    pdf.cell(35, 4, "ASANSOR SERI NUMARASI:")
    # Row 4
    pdf.set_xy(11, y_meta + 19)
    pdf.cell(35, 4, "TEKLIF TARIHI:")
    pdf.set_xy(126, y_meta + 19)
    pdf.cell(35, 4, "TEKLIFI HAZIRLAYAN:")
    
    # Values
    pdf.set_font("Helvetica", "", 7)
    # Row 1
    pdf.set_xy(48, y_meta + 1)
    pdf.cell(75, 4, clean(data.get("bina_adi_adresi", "")))
    pdf.set_xy(163, y_meta + 1)
    pdf.cell(35, 4, clean(data.get("rapor_no", "")))
    # Row 2
    pdf.set_xy(48, y_meta + 7)
    pdf.cell(75, 4, clean(data.get("bina_sorumlusu_tel", "")))
    pdf.set_xy(163, y_meta + 7)
    pdf.cell(35, 4, clean(data.get("rapor_tarihi", "")))
    # Row 3
    pdf.set_xy(48, y_meta + 13)
    pdf.cell(75, 4, clean(data.get("teklif_no", "")))
    pdf.set_xy(163, y_meta + 13)
    pdf.cell(35, 4, clean(data.get("seri_no", "")))
    # Row 4
    pdf.set_xy(48, y_meta + 19)
    pdf.cell(75, 4, clean(data.get("teklif_tarihi", "")))
    pdf.set_xy(163, y_meta + 19)
    pdf.cell(35, 4, clean(data.get("hazirlayan", "")))
    
    pdf.ln(7)
    
    # 3. REVISION DETAILS GRID (Nezih Apt style table)
    # Headers
    y_table = pdf.get_y()
    pdf.set_fill_color(240, 240, 240)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_xy(10, y_table)
    pdf.cell(15, 6, "SIRA NO", 1, 0, "C")
    pdf.cell(90, 6, "   YAPILACAK ISLEM / ACIKLAMA", 1, 0, "L")
    pdf.cell(35, 6, "KONTROL RAPORU MD", 1, 0, "C")
    pdf.cell(12, 6, "BIRIM", 1, 0, "C")
    pdf.cell(10, 6, "MIKTAR", 1, 0, "C")
    pdf.cell(28, 6, "TOPLAM (TL)", 1, 1, "R")
    
    pdf.set_font("Helvetica", "", 7)
    total_tl = 0.0
    for idx, row in enumerate(rows):
        y_row = pdf.get_y()
        pdf.set_xy(10, y_row)
        pdf.cell(15, 6, str(idx + 1), 1, 0, "C")
        
        desc_str = clean(row.get("Yapılacak İşlem / Açıklama", ""))
        pdf.set_font("Helvetica", "", 6.5 if len(desc_str) > 45 else 7)
        pdf.cell(90, 6, "   " + desc_str, 1, 0, "L")
        pdf.set_font("Helvetica", "", 7)
        
        pdf.cell(35, 6, clean(row.get("Kontrol Raporu Madde No", "")), 1, 0, "C")
        pdf.cell(12, 6, clean(row.get("Birim", "AD")), 1, 0, "C")
        
        qty = float(row.get("Miktar", 1))
        pdf.cell(10, 6, f"{qty:.0f}", 1, 0, "C")
        
        line_tot = float(row.get("Toplam Fiyat (TL)", 0))
        total_tl += line_tot
        pdf.cell(28, 6, f"{line_tot:,.2f} TL", 1, 1, "R")
        
    # Totals Section
    kdv_rate = float(data.get("kdv_orani", 20)) / 100.0
    kdv_tl = total_tl * kdv_rate
    grand_tot_tl = total_tl + kdv_tl
    
    active_rate = float(data.get("kur", 1.0))
    grand_tot_eur = grand_tot_tl / active_rate
    
    y_sum = pdf.get_y()
    pdf.set_x(10)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_fill_color(255, 255, 0)
    
    pdf.set_xy(10, y_sum)
    pdf.cell(40, 5, " ODEME SEKLI :", 1, 0, "L", fill=True)
    pdf.set_font("Helvetica", "", 7)
    pdf.cell(100, 5, clean(data.get("odeme_sekli", "")), 1, 0, "L")
    pdf.set_font("Helvetica", "B", 7)
    pdf.cell(22, 5, "TOPLAM :", 1, 0, "R")
    pdf.cell(28, 5, f"{total_tl:,.2f} TL", 1, 1, "R")
    
    pdf.set_x(10)
    pdf.set_font("Helvetica", "B", 7)
    pdf.cell(40, 5, " NOT :", 1, 0, "L", fill=True)
    pdf.set_font("Helvetica", "", 7)
    pdf.cell(100, 5, clean(data.get("not", "")), 1, 0, "L")
    pdf.set_font("Helvetica", "B", 7)
    pdf.cell(22, 5, f"KDV (%{data.get('kdv_orani', 20)}) :", 1, 0, "R")
    pdf.cell(28, 5, f"{kdv_tl:,.2f} TL", 1, 1, "R")
    
    pdf.set_x(10)
    pdf.set_font("Helvetica", "B", 7)
    pdf.cell(140, 6.5, "TEKLIF GENEL SARTLARI (EUR Esdegeri: " + f"{grand_tot_eur:,.2f} EUR" + ")", 1, 0, "C", fill=True)
    pdf.cell(22, 6.5, "GENEL TOPLAM :", 1, 0, "R")
    pdf.cell(28, 6.5, f"{grand_tot_tl:,.2f} TL", 1, 1, "R")
    
    pdf.ln(3)
    
    pdf.set_font("Helvetica", "I", 7.5)
    pdf.set_x(10)
    pdf.cell(190, 4, "Revizyon teklif formumuzun onaylanmasi halinde yukaridaki sartlarin hepsi kabul edilmis sayilir.", ln=True)
    
    # Page 2: General Terms & Safety
    pdf.add_page()
    pdf.set_margins(15, 15, 15)
    pdf.set_xy(15, 15)
    
    pdf.set_draw_color(0, 0, 0)
    pdf.rect(15, 15, 180, 15)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(180, 15, "EK-1: GENEL SARTLAR VE ISVEREN SORUMLULUKLARI", 0, 1, "C")
    pdf.ln(5)
    
    pdf.set_fill_color(245, 158, 11)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_x(15)
    pdf.cell(180, 6, "  1. MONTAJ ONCESI ISVERENE AIT ISLER (Karsi Tarafin Yapmasi Gerekenler)", 0, 1, "L", fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.ln(2)
    
    items = [
        "1. Asansor kuyu icerisinde yapilmasi gereken siva, alci, iskele ve boya isleri.",
        "2. Asansor kapi kenarlarinin tamirat, boya ve kaplama islemleri.",
        "3. Kumanda panosunun yanina 380V besleme enerjisinin getirilmesi.",
        "4. Kuyu dibi temizligi, kuyu dibi merdiveni ve kuyu bolunmesi profillerinin saglamlastirilmasi.",
        "5. Montaji biten tesislerin, teslim/gecici kabul tarihine kadar korunmasi isverene aittir."
    ]
    for item in items:
        pdf.set_x(15)
        pdf.multi_cell(180, 4.5, clean(item))
    pdf.ln(4)
    
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_x(15)
    pdf.cell(180, 6, "  2. EMNIYET ILE ILGILI HUSUSLAR", 0, 1, "L", fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.ln(2)
    
    safety_text = (
        "ISVEREN, is ve isci guvenligi ile ilgili bilumum gorevleri yapmakla yukumludur. "
        "Calisma Bakanligi'nin is guvenligi talimatlari geregi saniyede alinmasi gereken "
        "tedbirlerin korunmasi ve uygulanmasi isverenin sorumlulugundadir."
    )
    pdf.set_x(15)
    pdf.multi_cell(180, 4.5, clean(safety_text))
    pdf.ln(4)
    
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_x(15)
    pdf.cell(180, 6, "  3. BAKIM VE GARANTI SURESI", 0, 1, "L", fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.ln(2)
    
    warranty_text = (
        "Teslim edilen tum ekipmanlar malzeme, iscilik ve montaj hatalarina karsi gecici kabulden itibaren "
        "36 (Otuz alti) ay sureyle garanti kapsamindadir. Garanti suresinin gecerli kalabilmesi icin "
        "bedeli mukabili bakim anlasmasinin asansoru monte eden yetkili firma ile yapilmis olmasi sarttir."
    )
    pdf.set_x(15)
    pdf.multi_cell(180, 4.5, clean(warranty_text))
    
    pdf.ln(10)
    pdf.set_font('Helvetica', 'B', 8.5)
    pdf.set_text_color(245, 158, 11)
    pdf.set_x(15)
    pdf.cell(0, 5, "EK-1 SORUMLULUK ONAY ALANI", ln=True)
    pdf.set_draw_color(245, 158, 11)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(2.5)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Helvetica', 'B', 8)
    y_sig_p2 = pdf.get_y()
    
    pdf.set_xy(15, y_sig_p2)
    pdf.cell(85, 4, "AS43 GRUP LAZER & METAL", ln=True, align='C')
    pdf.set_x(15)
    pdf.set_font('Helvetica', '', 7)
    pdf.cell(85, 3.5, "(Yuklenici Kase & Yetkili Imza)", ln=True, align='C')
    pdf.ln(6)
    pdf.set_x(15)
    pdf.cell(85, 3.5, "____________________________", ln=True, align='C')
    
    pdf.set_xy(110, y_sig_p2)
    pdf.set_font('Helvetica', 'B', 8)
    pdf.cell(85, 4, clean(data.get("bina_adi_adresi", "Isveren")), ln=True, align='C')
    pdf.set_xy(110, pdf.get_y())
    pdf.set_font('Helvetica', '', 7)
    pdf.cell(85, 3.5, "(Isveren Kase & Paraf)", ln=True, align='C')
    pdf.ln(6)
    pdf.set_xy(110, pdf.get_y())
    pdf.cell(85, 3.5, "____________________________", ln=True, align='C')
    
    out = pdf.output(dest='S')
    if isinstance(out, str):
        return out.encode('latin1')
    return bytes(out)

def num_to_words_tr(num):
    num = int(num)
    if num == 0:
        return "SIFIR"
    
    birler = ["", "BIR", "IKI", "UC", "DORT", "BES", "ALTI", "YEDI", "SEKIZ", "DOKUZ"]
    onlar = ["", "ON", "YIRMI", "OTUZ", "KIRK", "ELLI", "ALTMIŞ", "YETMIŞ", "SEKSEN", "DOKSAN"]
    binler = ["", "BIN", "MILYON", "MILYAR", "TRILYON"]
    
    def convert_group(n):
        s = ""
        yuzler_digit = n // 100
        onlar_digit = (n % 100) // 10
        birler_digit = n % 10
        
        if yuzler_digit > 0:
            if yuzler_digit == 1:
                s += "YUZ "
            else:
                s += birler[yuzler_digit] + " YUZ "
        if onlar_digit > 0:
            s += onlar[onlar_digit] + " "
        if birler_digit > 0:
            s += birler[birler_digit] + " "
        return s.strip()
    
    num_str = str(num)
    groups = []
    while num_str:
        groups.append(int(num_str[-3:]))
        num_str = num_str[:-3]
    
    words = []
    for idx, val in enumerate(groups):
        if val == 0:
            continue
        group_words = convert_group(val)
        if idx == 1 and val == 1:
            words.append("BIN")
        else:
            suffix = binler[idx]
            if suffix:
                words.append(group_words + " " + suffix)
            else:
                words.append(group_words)
                
    return " ".join(reversed(words)).strip() + " TURK LIRASI"

def generate_komple_satis_pdf(data, rows):
    from fpdf import FPDF
    
    class PDF(FPDF):
        def header(self):
            pass
        def footer(self):
            pass

    def clean(t):
        if not t: return ""
        t = str(t)
        replacements = {
            'ı': 'i', 'İ': 'I', 'ş': 's', 'Ş': 'S',
            'ğ': 'g', 'Ğ': 'G', 'ü': 'u', 'Ü': 'U',
            'ö': 'o', 'Ö': 'O', 'ç': 'c', 'Ç': 'C',
            '€': 'EUR', '’': "'", '‘': "'", '”': '"', '“': '"'
        }
        for k, v in replacements.items():
            t = t.replace(k, v)
        return t

    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_margins(12, 12, 12)
    pdf.set_auto_page_break(False)
    
    # Header company name
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_xy(12, 10)
    pdf.cell(0, 5, "AS 43 ULUCA KARDESLER ASANSOR IML MONJ INS SAN TIC PAZ LTD STI", ln=True, align="L")
    pdf.line(12, 16, 198, 16)
    
    # Metadata Block
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_xy(12, 19)
    pdf.cell(30, 4, "BINA ADRESI:")
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(70, 4, clean(data.get("bina_adresi", "")))
    
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(30, 4, "TEKLIF / PROJE NO:")
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(0, 4, clean(data.get("teklif_no", "")), ln=True)
    
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_x(12)
    pdf.cell(30, 4, "TEKLIF TARIHI:")
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(70, 4, clean(data.get("teklif_tarihi", "")))
    
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(30, 4, "HAZIRLAYAN:")
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(0, 4, clean(data.get("hazirlayan", "")), ln=True)
    
    pdf.ln(4)
    
    # Table headers
    y_tbl = pdf.get_y()
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_fill_color(240, 240, 240)
    pdf.set_xy(12, y_tbl)
    pdf.cell(20, 8, "ASANSOR NO", 1, 0, "C", fill=True)
    pdf.cell(22, 8, "KAPASITE (KG)", 1, 0, "C", fill=True)
    pdf.cell(16, 8, "HIZ (M/S)", 1, 0, "C", fill=True)
    pdf.cell(14, 8, "DURAK", 1, 0, "C", fill=True)
    pdf.cell(62, 8, "ACIKLAMALAR", 1, 0, "L", fill=True)
    pdf.cell(10, 8, "ADET", 1, 0, "C", fill=True)
    pdf.cell(20, 8, "BIRIM FIYAT", 1, 0, "R", fill=True)
    pdf.cell(22, 8, "TOPLAM (TL)", 1, 1, "R", fill=True)
    
    pdf.set_font("Helvetica", "", 7)
    total_tl = 0.0
    for row in rows:
        y_r = pdf.get_y()
        pdf.set_xy(12, y_r)
        pdf.cell(20, 10, clean(data.get("teklif_no", "")), 1, 0, "C")
        
        cap_val = clean(data.get("kapasite", "800")) + " KG"
        pdf.cell(22, 10, cap_val, 1, 0, "C")
        pdf.cell(16, 10, clean(data.get("hiz", "1")), 1, 0, "C")
        pdf.cell(14, 10, clean(data.get("durak", "2")), 1, 0, "C")
        
        # Multiline description cell
        pdf.set_font("Helvetica", "", 6.2)
        x_desc = pdf.get_x()
        desc_txt = clean(row.get("Aciklama", ""))
        pdf.multi_cell(62, 3.2, desc_txt, 1, "L")
        # reset position
        pdf.set_xy(x_desc + 62, y_r)
        pdf.set_font("Helvetica", "", 7)
        
        pdf.cell(10, 10, f"{row.get('Adet', 1):.0f}", 1, 0, "C")
        
        b_fiyat = float(row.get("Birim_Fiyat", 0))
        pdf.cell(20, 10, f"{b_fiyat:,.2f}", 1, 0, "R")
        
        l_tot = b_fiyat * float(row.get('Adet', 1))
        total_tl += l_tot
        pdf.cell(22, 10, f"{l_tot:,.2f}", 1, 1, "R")
        
    # Total row
    pdf.set_x(12)
    pdf.set_font("Helvetica", "B", 7)
    pdf.cell(164, 5, "TOPLAM", 1, 0, "C")
    pdf.cell(22, 5, f"{total_tl:,.2f} TL", 1, 1, "R")
    
    pdf.ln(3)
    
    # Price in words (UPPERCASE bold underlined)
    pdf.set_font("Helvetica", "BU", 8.5)
    pdf.set_x(12)
    words_val = num_to_words_tr(total_tl) + " KDV HARIC."
    pdf.cell(0, 5, clean(words_val), ln=True, align="C")
    
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_x(12)
    pdf.cell(0, 5, "Yukarida ki fiyatimiza MALZEME, MONTAJ ve NAKLIYE dahil, KDV HARIC TIR.", ln=True, align="C")
    
    pdf.ln(3)
    
    # Specs & payment terms
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_x(12)
    pdf.cell(40, 4.5, "ODEME SEKLI:")
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(0, 4.5, clean(data.get("odeme_sekli", "")), ln=True)
    
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_x(12)
    pdf.cell(40, 4.5, "TESLIM VE MONTAJ SURESI:")
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(0, 4.5, clean(data.get("teslim_suresi", "2 Ay")), ln=True)
    
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_x(12)
    pdf.cell(40, 4.5, "OPSIYON:")
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(0, 4.5, clean(data.get("opsiyon", "10 Gun")), ln=True)
    
    # Genel Şartlar
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_x(12)
    pdf.cell(0, 4, "GENEL SARTLAR:", ln=True)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_x(12)
    pdf.multi_cell(186, 3.5, clean(
        "Teklif ve diger dokumanlarin telif hakki YUKLENICI'ye aittir. Ucuncu sahislara verilemez. "
        "Teklif verildigi tarihte yururlukte olan T.S.E standartlari ve bu hususta yasalara uygun olarak hazirlanmistir."
    ))
    
    pdf.ln(2)
    
    # Technical ray info
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_x(12)
    pdf.cell(0, 4.5, f"Durak Sayisi: {clean(data.get('durak_sayisi', ''))} | Kabin Modeli: {clean(data.get('kabin_modeli', ''))}", ln=True)
    pdf.set_x(12)
    pdf.cell(0, 4.5, f"Raylar: {clean(data.get('raylar', ''))}", ln=True)
    
    # Signatures
    pdf.ln(5)
    y_sig = pdf.get_y()
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_xy(20, y_sig)
    pdf.cell(75, 4, "AS43 GRUP LAZER & METAL", align="C")
    pdf.set_xy(110, y_sig)
    pdf.cell(75, 4, clean(data.get("firma", "ALICI")), align="C")
    
    pdf.set_font("Helvetica", "", 7)
    pdf.set_xy(20, y_sig + 4)
    pdf.cell(75, 3.5, "(Yuklenici Yetkili Imza)", align="C")
    pdf.set_xy(110, y_sig + 4)
    pdf.cell(75, 3.5, "(Alici Yetkili Imza)", align="C")
    
    # Page 2: Safety, Warranty, and Safety Systems
    pdf.add_page()
    pdf.set_margins(15, 15, 15)
    pdf.set_xy(15, 15)
    
    # Title Page 2
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(180, 5, "AS 43 ULUCA KARDESLER ASANSOR IML MONJ INS SAN TIC PAZ LTD STI", ln=True, align="L")
    pdf.line(15, 21, 195, 21)
    pdf.ln(4)
    
    # Section 1: EMNIYET ILE ILGILI HUSUSLAR
    pdf.set_font("Helvetica", "BU", 8.5)
    pdf.cell(0, 5, "EMNIYET ILE ILGILI HUSUSLAR :", ln=True)
    pdf.set_font("Helvetica", "", 8)
    pdf.multi_cell(180, 4, clean(
        "ISVEREN , is ve isci guvenligi ile ilgili butun gorevleri yapmalidir. Calisma Bakanligi'nin is "
        "guvenligi talimatlari geregi YUKLENICI'nin almak zorunda oldugu bilumum tedbirlerin, "
        "YUKLENICI personelinin santiyede bulunmadigi donemde korunmasini saglamalidir."
    ))
    pdf.ln(3)
    
    # Section 2: BAKIM VE GARANTI SÜRESİ
    pdf.set_font("Helvetica", "BU", 8.5)
    pdf.cell(0, 5, "BAKIM VE GARANTI SURESI :", ln=True)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.multi_cell(180, 3.8, clean(
        "YUKLENICI teslim ettigi butun malzemenin ve techizatin yuksek bir kalitede oldugunu ve "
        "sozlesme sartlarina tam uygun oldugunu garanti eder. Tum asansorler malzeme, iscilik ve montaj "
        "hatalarina karsi gecici kabulden itibaren 36 (Otuz alti) ay sureyle garanti kapsamindadir. Garanti "
        "kapsami ve suresi, bedeli mukabili bakim antlasmasi yapilmasiyla gecerli olacaktir. Gecici kabulü "
        "yapilarak ekipmanlar kapatilir. ISVEREN'in istegi uzerine daha calismaya acilir ve bakim sozlesmesi yapilir. "
        "Bu bekleme suresi 3 ayi gecemez. Montaji biten tesislerin, teslim tarihine kadar korunmasi ISVERENE aittir. "
        "Yanlis veya kotu kullanimlar, rutubet, yangin, hirsizlik, tahrip, kirlilik, yetersiz havalandirma, "
        "+/-%5'i asan gerilim farklari, binanin oturmasi veya dis etkenlerden meydana gelecek zararlar garanti disidir.\n"
        "Sanayi ve Ticaret Bakanliginin ASANSORLER 2014/33/AB ASANSOR YONETMELIGI STANDARDINA UYGUN OLARAK IMAL EDILECEKTIR."
    ))
    pdf.ln(3)
    
    # Section 3: EMNİYET SİSTEMLERİ
    pdf.set_font("Helvetica", "BU", 8.5)
    pdf.cell(0, 5, "EMNIYET SISTEMLERI :", ln=True)
    pdf.set_font("Helvetica", "", 8)
    
    safety_items = [
        "Mekanik Parasut Sistemi: Normal hiz uzerine cikildiginda kabini raylara sabitleyerek durdurur.",
        "Parasut Kontagi: Parasut calistiginda sistem gerilimini keser.",
        "Sinir Emniyet Salterleri: Asansor en alt veya en ust kati gecmesi halinde gerilimi keser.",
        "Kapi Kapama Kilitleri: Kapilar kapanmadan asansorun harekete gecmesini engeller.",
        "Mekanik Emniyet Kilitleri: Kapilarin ancak kabin acma bolgesine geldiginde acilmasini saglar.",
        "Isik Perdesi: Otomatik kapi kapanirken arada kalan sahis veya cisimleri sezerek kapiyi acar."
    ]
    for sit in safety_items:
        pdf.set_x(15)
        pdf.multi_cell(180, 4, clean("- " + sit))
        
    # Bottom page 2 signatures
    pdf.ln(6)
    y_sig2 = pdf.get_y()
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_xy(20, y_sig2)
    pdf.cell(75, 4, "AS43 GRUP LAZER & METAL", align="C")
    pdf.set_xy(110, y_sig2)
    pdf.cell(75, 4, clean(data.get("firma", "ALICI")), align="C")
    
    pdf.set_font("Helvetica", "", 7)
    pdf.set_xy(20, y_sig2 + 4)
    pdf.cell(75, 3.5, "(Yuklenici Yetkili Imza)", align="C")
    pdf.set_xy(110, y_sig2 + 4)
    pdf.cell(75, 3.5, "(Alici Yetkili Imza)", align="C")
    
    out = pdf.output(dest='S')
    if isinstance(out, str):
        return out.encode('latin1')
    return bytes(out)

DEFAULT_HEADERS_ASANSOR = ["Asansör_ID", "Konum", "Durum (Etiket)", "Son_Bakım_Notları", "Bekleyen_Eksikler", "Adres"]

def init_databases():
    if not os.path.exists(FILE_ASANSOR):
        df = pd.DataFrame(columns=DEFAULT_HEADERS_ASANSOR)
        df.to_csv(FILE_ASANSOR, index=False, encoding='utf-8-sig')

    if not os.path.exists(FILE_STOK):
        df_stok_template = pd.DataFrame({
            "Malzeme_Tipi": [
                "Paslanmaz Çelik",
                "Aynalı Paslanmaz",
                "Desenli / Dekoratif Paslanmaz",
                "Satine Paslanmaz",
                "Laminat / Kompakt Laminat Kaplama",
                "Elektrostatik Boyalı Sac"
            ],
            "Miktar_kg": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        })
        df_stok_template.to_csv(FILE_STOK, index=False, encoding='utf-8-sig')

    if not os.path.exists(FILE_GIDERLER):
        df_gider_template = pd.DataFrame(columns=["Tarih", "Kategori", "Alt_Kategori", "Tutar_TL", "Açıklama"])
        df_gider_template.to_csv(FILE_GIDERLER, index=False, encoding='utf-8-sig')

    if not os.path.exists(FILE_GELIRLER):
        df_gelir_template = pd.DataFrame(columns=["Tarih", "Müşteri", "Ödeme_Yöntemi", "Tutar_TL", "Çek_Vadesi", "Açıklama"])
        df_gelir_template.to_csv(FILE_GELIRLER, index=False, encoding='utf-8-sig')

    if not os.path.exists(FILE_SAC_FIYATLARI):
        df_sac_template = pd.DataFrame({
            "Malzeme_Tipi": [
                "Paslanmaz Çelik",
                "Aynalı Paslanmaz",
                "Desenli / Dekoratif Paslanmaz",
                "Satine Paslanmaz",
                "Laminat / Kompakt Laminat Kaplama",
                "Elektrostatik Boyalı Sac"
            ],
            "Birim_Fiyat_EUR_kg": [3.20, 4.50, 5.50, 3.80, 6.00, 1.80]
        })
        df_sac_template.to_csv(FILE_SAC_FIYATLARI, index=False, encoding='utf-8-sig')

    if not os.path.exists(FILE_TEKLIFLER):
        df_teklif_template = pd.DataFrame(columns=[
            "Teklif_ID", "Tarih", "Musteri", "Sablon", "Malzeme_Tipi", "Kalinlik_mm", 
            "Net_Agirlik_kg", "Fire_Orani", "Tutar_EUR", "Tutar_TRY", "Durum", 
            "Hazirlayan", "Iletim_Durumu", "Odeme_Durumu"
        ])
        df_teklif_template.to_csv(FILE_TEKLIFLER, index=False, encoding='utf-8-sig')

    if not os.path.exists(FILE_IS_EMIRLERI):
        df_is_emri_template = pd.DataFrame(columns=[
            "Siparis_No", "Tarih", "Musteri", "Form_Ref_No", "Hazirlayan"
        ])
        df_is_emri_template.to_csv(FILE_IS_EMIRLERI, index=False, encoding='utf-8-sig')

    if not os.path.exists(FILE_REVIZYON_TEKLIFLER):
        df_rev_template = pd.DataFrame(columns=[
            "Teklif_ID", "Tarih", "Musteri", "Bina_Adi", "Bina_Sorumlusu", "Bina_Telefon",
            "Rapor_No", "Rapor_Tarihi", "Seri_No", "Hazirlayan", "Satirlar_JSON",
            "Toplam_TL", "Toplam_EUR", "KDV_TL", "KDV_EUR", "Genel_Toplam_TL", "Genel_Toplam_EUR",
            "Odeme_Sekli", "Not", "KDV_Orani"
        ])
        df_rev_template.to_csv(FILE_REVIZYON_TEKLIFLER, index=False, encoding='utf-8-sig')

init_databases()

try:
    df_asansor = pd.read_csv(FILE_ASANSOR, encoding='utf-8-sig').dropna(how='all')
    df_asansor.columns = [c.strip() for c in df_asansor.columns]
    
    df_stok = pd.read_csv(FILE_STOK, encoding='utf-8-sig').dropna(how='all')
    
    df_gider = pd.read_csv(FILE_GIDERLER, encoding='utf-8-sig').dropna(how='all')
    df_gider["Tarih"] = pd.to_datetime(df_gider["Tarih"])
    df_gider["Tutar_TL"] = df_gider["Tutar_TL"].astype(float)
    
    df_gelir = pd.read_csv(FILE_GELIRLER, encoding='utf-8-sig').dropna(how='all')
    df_gelir["Tarih"] = pd.to_datetime(df_gelir["Tarih"])
    df_gelir["Tutar_TL"] = df_gelir["Tutar_TL"].astype(float)

    df_sac_fiyatlari = pd.read_csv(FILE_SAC_FIYATLARI, encoding='utf-8-sig').dropna(how='all')
    df_teklifler = pd.read_csv(FILE_TEKLIFLER, encoding='utf-8-sig').dropna(how='all')
    df_is_emirleri = pd.read_csv(FILE_IS_EMIRLERI, encoding='utf-8-sig').dropna(how='all')
    df_revizyon_teklifler = pd.read_csv(FILE_REVIZYON_TEKLIFLER, encoding='utf-8-sig').dropna(how='all')
except Exception as e:
    st.error(f"Veritabanı yükleme hatası: {e}")
    st.stop()

# Eksik sütun düzeltmeleri
if "Iletim_Durumu" not in df_teklifler.columns:
    df_teklifler["Iletim_Durumu"] = "Gönderilmedi"
if "Odeme_Durumu" not in df_teklifler.columns:
    df_teklifler["Odeme_Durumu"] = "Ödeme Bekleniyor"
if "Hazirlayan" not in df_teklifler.columns:
    df_teklifler["Hazirlayan"] = "Bilinmiyor"
if "Durum" not in df_teklifler.columns:
    df_teklifler["Durum"] = "Bekliyor"

# --- 📖 AS 43 LAZER MERKEZİ DİJİTAL KATALOG HTML ---
def get_katalog_card_media_html(filename, tag_label, alt_text, fallback_svg, visual_class="card-visual", tag_class="card-tag", icon_class="card-icon"):
    base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
    candidates = [
        os.path.join("katalog_gorselleri", filename),
        os.path.join(base_dir, "katalog_gorselleri", filename),
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                with open(path, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("ascii")
                return f'''
                <div class="{visual_class} has-photo">
                    <img src="data:image/jpeg;base64,{b64}" alt="{alt_text}">
                    <span class="{tag_class}">{tag_label}</span>
                </div>'''
            except Exception:
                pass
    return f'''
    <div class="{visual_class}">
        <span class="{tag_class}">{tag_label}</span>
        <div class="{icon_class}" aria-hidden="true">{fallback_svg}</div>
    </div>'''

LAZER_KATALOG_TEMPLATE = """<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AS 43 Lazer Merkezi | Dijital Fason Üretim Kataloğu</title>
    <meta name="description" content="AS 43 Lazer Merkezi - Lazer kesim, abkant büküm, pano/kabin kasaları, asansör ve endüstriyel parça üretimi dijital kataloğu.">
    <style>
        :root {
            --bg-page: #f8fafc;
            --bg-surface: #ffffff;
            --bg-dark: #0f172a;
            --bg-dark-soft: #1e293b;
            --text-main: #0f172a;
            --text-body: #334155;
            --text-muted: #64748b;
            --accent: #f97316;
            --accent-hover: #ea580c;
            --accent-soft: #fff7ed;
            --border: #e2e8f0;
            --whatsapp: #16a34a;
            --whatsapp-hover: #15803d;
            --radius-sm: 10px;
            --radius-md: 16px;
            --radius-lg: 22px;
            --shadow-sm: 0 2px 10px rgba(15, 23, 42, 0.04);
            --shadow-md: 0 12px 30px rgba(15, 23, 42, 0.08);
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        html {
            scroll-behavior: smooth;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background-color: var(--bg-page);
            color: var(--text-body);
            line-height: 1.65;
            -webkit-font-smoothing: antialiased;
        }

        a {
            color: inherit;
            text-decoration: none;
        }

        .container {
            width: 100%;
            max-width: 1140px;
            margin: 0 auto;
            padding: 0 20px;
        }

        /* Üst Menü */
        .site-header {
            position: sticky;
            top: 0;
            z-index: 100;
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(12px);
            border-top: 4px solid var(--accent);
            border-bottom: 1px solid var(--border);
        }

        .header-inner {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
            min-height: 70px;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .brand-mark {
            width: 42px;
            height: 42px;
            border-radius: 10px;
            background: linear-gradient(135deg, var(--bg-dark), var(--bg-dark-soft));
            color: #ffffff;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 0.95rem;
            letter-spacing: 0.04em;
            border-bottom: 3px solid var(--accent);
            flex-shrink: 0;
        }

        .brand-text strong {
            display: block;
            font-size: 1.05rem;
            color: var(--text-main);
            font-weight: 700;
            line-height: 1.2;
        }

        .brand-text span {
            display: block;
            font-size: 0.78rem;
            color: var(--text-muted);
        }

        .nav-links {
            display: flex;
            align-items: center;
            gap: 24px;
            font-size: 0.94rem;
            font-weight: 500;
            color: var(--text-body);
        }

        .nav-links a:hover {
            color: var(--accent-hover);
        }

        .header-cta {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 10px 18px;
            border-radius: var(--radius-sm);
            background-color: var(--accent);
            color: #ffffff;
            font-weight: 600;
            font-size: 0.9rem;
            transition: background-color 0.2s ease, transform 0.2s ease;
            white-space: nowrap;
        }

        .header-cta:hover {
            background-color: var(--accent-hover);
            transform: translateY(-1px);
        }

        /* Üst Katalog Giriş Alanı */
        .hero {
            padding: 44px 0 36px;
            background: radial-gradient(circle at top right, #fff7ed 0%, #f8fafc 58%);
            border-bottom: 1px solid var(--border);
        }

        .hero-box {
            background: var(--bg-surface);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            padding: 36px;
            box-shadow: var(--shadow-md);
            display: grid;
            grid-template-columns: 1.4fr 0.9fr;
            gap: 32px;
            align-items: center;
        }

        .hero-badge {
            display: inline-flex;
            align-items: center;
            padding: 6px 14px;
            border-radius: 999px;
            background-color: var(--accent-soft);
            color: var(--accent-hover);
            font-size: 0.8rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin-bottom: 14px;
        }

        .hero h1 {
            font-size: clamp(1.9rem, 3.8vw, 2.65rem);
            color: var(--text-main);
            font-weight: 800;
            line-height: 1.15;
            letter-spacing: -0.02em;
            margin-bottom: 8px;
        }

        .hero-subtitle {
            font-size: clamp(1.05rem, 2vw, 1.24rem);
            font-weight: 600;
            color: var(--accent-hover);
            margin-bottom: 14px;
        }

        .hero-desc {
            font-size: 0.98rem;
            color: var(--text-body);
            margin-bottom: 24px;
            max-width: 580px;
        }

        .hero-actions {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
        }

        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            padding: 12px 20px;
            border-radius: var(--radius-sm);
            font-weight: 600;
            font-size: 0.94rem;
            transition: all 0.2s ease;
            cursor: pointer;
        }

        .btn-primary {
            background-color: var(--accent);
            color: #ffffff;
        }

        .btn-primary:hover {
            background-color: var(--accent-hover);
            transform: translateY(-1px);
        }

        .btn-whatsapp {
            background-color: var(--whatsapp);
            color: #ffffff;
        }

        .btn-whatsapp:hover {
            background-color: var(--whatsapp-hover);
            transform: translateY(-1px);
        }

        .btn-outline {
            background-color: #ffffff;
            color: var(--text-main);
            border: 1px solid var(--border);
        }

        .btn-outline:hover {
            border-color: var(--accent);
            color: var(--accent-hover);
        }

        /* Sağ Üst Koyu Bilgi Kutusu */
        .hero-panel {
            background: linear-gradient(155deg, var(--bg-dark), var(--bg-dark-soft));
            color: #f8fafc;
            border-radius: var(--radius-md);
            padding: 26px;
            border-left: 5px solid var(--accent);
        }

        .hero-panel h2 {
            font-size: 1.02rem;
            font-weight: 700;
            margin-bottom: 16px;
            color: #ffffff;
        }

        .trust-list {
            list-style: none;
            display: flex;
            flex-direction: column;
            gap: 13px;
        }

        .trust-list li {
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 0.94rem;
            color: #e2e8f0;
        }

        .trust-icon {
            color: var(--accent);
            flex-shrink: 0;
        }

        /* Ortak Bölüm Başlıkları */
        section {
            padding: 54px 0;
        }

        .section-head {
            margin-bottom: 28px;
        }

        .section-kicker {
            display: inline-block;
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--accent-hover);
            margin-bottom: 6px;
        }

        .section-title {
            font-size: clamp(1.45rem, 2.8vw, 1.95rem);
            color: var(--text-main);
            font-weight: 800;
            letter-spacing: -0.015em;
        }

        .section-lead {
            margin-top: 6px;
            font-size: 0.98rem;
            color: var(--text-muted);
            max-width: 660px;
        }

        /* Katalog Bölümü (Ana Odak) */
        .catalog-section {
            background-color: #ffffff;
            border-bottom: 1px solid var(--border);
        }

        .catalog-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 24px;
        }

        .catalog-card {
            background: var(--bg-surface);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            overflow: hidden;
            box-shadow: var(--shadow-sm);
            display: flex;
            flex-direction: column;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }

        .catalog-card:hover {
            transform: translateY(-4px);
            box-shadow: var(--shadow-md);
            border-color: var(--accent);
        }

        /* Kart Görsel / İkon Yer Tutucu Alanı */
        .catalog-visual {
            position: relative;
            height: 170px;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
            border-bottom: 3px solid var(--accent);
        }

        .catalog-visual.has-photo {
            display: block;
            height: 215px;
        }

        .catalog-visual.has-photo img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }

        .catalog-visual.has-photo::before {
            display: none;
        }

        .catalog-visual.has-photo::after {
            content: "";
            position: absolute;
            inset: 0;
            background: linear-gradient(180deg, rgba(15, 23, 42, 0.45) 0%, rgba(15, 23, 42, 0.05) 55%);
            pointer-events: none;
        }

        .catalog-visual.has-photo .catalog-tag {
            z-index: 2;
            background: rgba(15, 23, 42, 0.82);
            color: #ffffff;
            border-color: rgba(249, 115, 22, 0.75);
        }

        .catalog-visual::before {
            content: "";
            position: absolute;
            inset: 0;
            background-image:
                linear-gradient(rgba(255, 255, 255, 0.05) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255, 255, 255, 0.05) 1px, transparent 1px);
            background-size: 24px 24px;
        }

        .catalog-tag {
            position: absolute;
            top: 14px;
            left: 14px;
            padding: 4px 11px;
            border-radius: 999px;
            background: rgba(249, 115, 22, 0.16);
            border: 1px solid rgba(249, 115, 22, 0.4);
            color: #fdba74;
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            z-index: 1;
        }

        .catalog-icon-frame {
            position: relative;
            z-index: 1;
            width: 74px;
            height: 74px;
            border-radius: 18px;
            background: rgba(255, 255, 255, 0.07);
            border: 1px solid rgba(255, 255, 255, 0.14);
            color: #fb923c;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        .catalog-body {
            padding: 24px;
            display: flex;
            flex-direction: column;
            flex: 1;
            gap: 12px;
        }

        .catalog-body h3 {
            font-size: 1.2rem;
            color: var(--text-main);
            font-weight: 700;
            line-height: 1.3;
        }

        .catalog-body p {
            font-size: 0.95rem;
            color: var(--text-body);
            flex: 1;
        }

        .catalog-action {
            margin-top: 8px;
        }

        .btn-card {
            width: 100%;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            padding: 12px 16px;
            border-radius: var(--radius-sm);
            background-color: var(--accent-soft);
            color: var(--accent-hover);
            border: 1px solid #fed7aa;
            font-weight: 700;
            font-size: 0.92rem;
            transition: all 0.2s ease;
        }

        .btn-card:hover {
            background-color: var(--accent);
            color: #ffffff;
            border-color: var(--accent);
        }

        /* Hakkımızda (Tek ve Kısa Bölüm) */
        .about-card {
            background: var(--bg-surface);
            border: 1px solid var(--border);
            border-left: 5px solid var(--accent);
            border-radius: var(--radius-md);
            padding: 28px 32px;
            box-shadow: var(--shadow-sm);
        }

        .about-card p {
            font-size: 1.03rem;
            color: var(--text-body);
            max-width: 880px;
        }

        /* İletişim ve Teklif Bilgileri */
        .contact-section {
            padding-top: 0;
        }

        .contact-grid {
            display: grid;
            grid-template-columns: 1fr 1.15fr;
            gap: 24px;
            align-items: stretch;
        }

        .quote-banner {
            background: linear-gradient(155deg, var(--bg-dark), var(--bg-dark-soft));
            color: #f8fafc;
            border-radius: var(--radius-md);
            padding: 30px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            gap: 22px;
        }

        .quote-banner h3 {
            font-size: 1.3rem;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 10px;
        }

        .quote-banner p {
            color: #cbd5e1;
            font-size: 0.96rem;
        }

        .contact-card {
            background: var(--bg-surface);
            border: 1px solid var(--border);
            border-radius: var(--radius-md);
            padding: 28px;
            box-shadow: var(--shadow-sm);
            display: flex;
            flex-direction: column;
            gap: 14px;
        }

        .contact-item {
            display: flex;
            align-items: flex-start;
            gap: 14px;
            padding: 13px 15px;
            border-radius: var(--radius-sm);
            background: var(--bg-page);
            border: 1px solid var(--border);
        }

        .contact-icon {
            width: 40px;
            height: 40px;
            border-radius: 10px;
            background: var(--accent-soft);
            color: var(--accent-hover);
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }

        .contact-label {
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--text-muted);
            margin-bottom: 2px;
        }

        .contact-value {
            font-size: 0.98rem;
            font-weight: 600;
            color: var(--text-main);
            word-break: break-word;
        }

        .contact-value a:hover {
            color: var(--accent-hover);
        }

        /* Footer */
        .site-footer {
            background: var(--bg-dark);
            color: #94a3b8;
            padding: 24px 0;
            font-size: 0.88rem;
        }

        .footer-inner {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
        }

        .footer-inner strong {
            color: #ffffff;
        }

        /* Mobil Uyum */
        @media (max-width: 900px) {
            .hero-box,
            .catalog-grid,
            .contact-grid {
                grid-template-columns: 1fr;
            }
        }

        @media (max-width: 680px) {
            .nav-links {
                display: none;
            }

            .hero {
                padding: 28px 0;
            }

            .hero-box {
                padding: 24px 18px;
            }

            section {
                padding: 38px 0;
            }

            .catalog-visual {
                height: 145px;
            }

            .catalog-body,
            .about-card,
            .quote-banner,
            .contact-card {
                padding: 20px 18px;
            }

            .hero-actions .btn {
                width: 100%;
            }
        }
    </style>
</head>
<body>

    <!-- Üst Menü -->
    <header class="site-header">
        <div class="container header-inner">
            <a href="#" class="brand">
                <div class="brand-mark">AS 43</div>
                <div class="brand-text">
                    <strong>AS 43 Lazer Merkezi</strong>
                    <span>Fason Üretim Kataloğu</span>
                </div>
            </a>

            <nav class="nav-links" aria-label="Ana Menü">
                <a href="#katalog">Ürün Kataloğu</a>
                <a href="#hakkimizda">Hakkımızda</a>
                <a href="#iletisim">Teklif &amp; İletişim</a>
            </nav>

            <a href="https://wa.me/905555555555" target="_blank" rel="noopener noreferrer" class="header-cta">
                Hızlı Teklif Al
            </a>
        </div>
    </header>

    <main>
        <!-- Üst Giriş -->
        <section class="hero">
            <div class="container">
                <div class="hero-box">
                    <div>
                        <span class="hero-badge">Dijital Fason Üretim Kataloğu</span>
                        <h1>AS 43 Lazer Merkezi</h1>
                        <p class="hero-subtitle">Lazer Kesim, Abkant Büküm ve Fason Üretim</p>
                        <p class="hero-desc">
                            İhtiyacınıza uygun ürün ve fason iş gruplarımızı katalog üzerinden inceleyebilir, seçtiğiniz alan için doğrudan teklif talebi iletebilirsiniz.
                        </p>
                        <div class="hero-actions">
                            <a href="#katalog" class="btn btn-primary">Kataloğu İncele</a>
                            <a href="https://wa.me/905555555555" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp">
                                WhatsApp ile Teklif Al
                            </a>
                        </div>
                    </div>

                    <aside class="hero-panel" aria-label="Çalışma Yaklaşımımız">
                        <h2>Üretim ve Teslimat Yaklaşımımız</h2>
                        <ul class="trust-list">
                            <li>
                                <svg class="trust-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>
                                <span>Çizime ve ölçüye uygun üretim</span>
                            </li>
                            <li>
                                <svg class="trust-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>
                                <span>Düzenli ve zamanında iş teslimi</span>
                            </li>
                            <li>
                                <svg class="trust-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>
                                <span>Teklif taleplerine hızlı dönüş</span>
                            </li>
                        </ul>
                    </aside>
                </div>
            </div>
        </section>

        <!-- Ana Odak: Fason Ürün ve Hizmet Kataloğu -->
        <section id="katalog" class="catalog-section">
            <div class="container">
                <div class="section-head">
                    <span class="section-kicker">Dijital Katalog</span>
                    <h2 class="section-title">Katalog / Ürün ve İş Alanları</h2>
                    <p class="section-lead">Fason imalat gruplarımızı inceleyerek projenize uygun alan için hızlıca teklif alabilirsiniz.</p>
                </div>

                <div class="catalog-grid">
                    <!-- Kart 1 -->
                    <article class="catalog-card">
                        {k1}
                        <div class="catalog-body">
                            <h3>Asansör ve Endüstriyel Parçalar</h3>
                            <p>Asansör aksamları, bağlantı elemanları ve sanayi kullanımına yönelik sac parçalar. Çizimlerinize uygun temiz ve düzenli seri üretim desteği sağlıyoruz.</p>
                            <div class="catalog-action">
                                <a href="https://wa.me/905555555555?text=Merhaba%2C%20Asans%C3%B6r%20ve%20End%C3%BCstriyel%20Par%C3%A7alar%20i%C3%A7in%20teklif%20almak%20istiyorum." target="_blank" rel="noopener noreferrer" class="btn-card">
                                    Bu Ürün İçin Teklif Al
                                </a>
                            </div>
                        </div>
                    </article>

                    <!-- Kart 2 -->
                    <article class="catalog-card">
                        {k2}
                        <div class="catalog-body">
                            <h3>Pano, Kabin ve Kasa Üretimleri</h3>
                            <p>Elektrik panoları, makine muhafazaları, kontrol kutuları ve özel sac kasalar. Montaja hazır, temiz bükümlü ve ölçülü gövde üretimleri gerçekleştiriyoruz.</p>
                            <div class="catalog-action">
                                <a href="https://wa.me/905555555555?text=Merhaba%2C%20Pano%2C%20Kabin%20ve%20Kasa%20%C3%9Cretimleri%20i%C3%A7in%20teklif%20almak%20istiyorum." target="_blank" rel="noopener noreferrer" class="btn-card">
                                    Bu Ürün İçin Teklif Al
                                </a>
                            </div>
                        </div>
                    </article>

                    <!-- Kart 3 -->
                    <article class="catalog-card">
                        {k3}
                        <div class="catalog-body">
                            <h3>Mimari, Dekoratif ve Özel Fason İşler</h3>
                            <p>Dekoratif seperatörler, cephe ve iç mekan metal detayları ile talebe özel fason projeler. Projeye özel tasarım kesimleri ve tamamlayıcı işlemleri uyguluyoruz.</p>
                            <div class="catalog-action">
                                <a href="https://wa.me/905555555555?text=Merhaba%2C%20Mimari%2C%20Dekoratif%20ve%20%C3%96zel%20Fason%20%C4%B0%C5%9Fler%20i%C3%A7in%20teklif%20almak%20istiyorum." target="_blank" rel="noopener noreferrer" class="btn-card">
                                    Bu Ürün İçin Teklif Al
                                </a>
                            </div>
                        </div>
                    </article>

                    <!-- Kart 4 -->
                    <article class="catalog-card">
                        {k4}
                        <div class="catalog-body">
                            <h3>Lazer Kesim ve Abkant Büküm İşleri</h3>
                            <p>İhtiyaca ve çizime göre sac kesim ile farklı form ve ölçülerde tekrarlanabilir büküm işlemleri. Tekli parçalardan düzenli fason işlere kadar hizmet veriyoruz.</p>
                            <div class="catalog-action">
                                <a href="https://wa.me/905555555555?text=Merhaba%2C%20Lazer%20Kesim%20ve%20Abkant%20B%C3%BCk%C3%BCm%20%C4%B0%C5%9Fleri%20i%C3%A7in%20teklif%20almak%20istiyorum." target="_blank" rel="noopener noreferrer" class="btn-card">
                                    Bu Ürün İçin Teklif Al
                                </a>
                            </div>
                        </div>
                    </article>
                </div>
            </div>
        </section>

        <!-- Hakkımızda (Tek ve Kısa Bölüm) -->
        <section id="hakkimizda">
            <div class="container">
                <div class="section-head">
                    <span class="section-kicker">Kurumsal</span>
                    <h2 class="section-title">Hakkımızda</h2>
                </div>
                <div class="about-card">
                    <p>
                        Asansör üretimi ve sac işçiliğindeki tecrübemizle; lazer kesim, abkant büküm ve tamamlayıcı işlemlerle özel fason ürünler üretiyoruz. İşletmelere hızlı, ölçülü ve güvenilir fason üretim desteği sunuyoruz.
                    </p>
                </div>
            </div>
        </section>

        <!-- İletişim ve Teklif Bilgileri -->
        <section id="iletisim" class="contact-section">
            <div class="container">
                <div class="section-head">
                    <span class="section-kicker">İletişim &amp; Teklif</span>
                    <h2 class="section-title">Teklif ve İletişim Bilgileri</h2>
                </div>

                <div class="contact-grid">
                    <div class="quote-banner">
                        <div>
                            <h3>Hızlı Fiyat Teklifi Alın</h3>
                            <p>
                                Çizim, ölçü veya adet bilgilerinizi paylaşarak hızlı fiyat teklifi alabilir; dijital kataloğumuza bağlantı veya QR kod üzerinden ulaşabilirsiniz.
                            </p>
                        </div>

                        <div class="hero-actions">
                            <a href="https://wa.me/905555555555" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp">
                                WhatsApp'tan Yazın
                            </a>
                            <a href="mailto:as43lazer@gmail.com" class="btn btn-primary">
                                E-posta Gönder
                            </a>
                        </div>
                    </div>

                    <div class="contact-card">
                        <div class="contact-item">
                            <div class="contact-icon" aria-hidden="true">
                                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path>
                                    <circle cx="12" cy="10" r="3"></circle>
                                </svg>
                            </div>
                            <div>
                                <div class="contact-label">Adres</div>
                                <div class="contact-value">Kütahya Ali Baba Sitesi No: 13</div>
                            </div>
                        </div>

                        <div class="contact-item">
                            <div class="contact-icon" aria-hidden="true">
                                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"></path>
                                </svg>
                            </div>
                            <div>
                                <div class="contact-label">Telefon / WhatsApp</div>
                                <div class="contact-value">
                                    <a href="tel:+905555555555">0555 555 55 55</a>
                                </div>
                            </div>
                        </div>

                        <div class="contact-item">
                            <div class="contact-icon" aria-hidden="true">
                                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                    <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path>
                                    <polyline points="22,6 12,13 2,6"></polyline>
                                </svg>
                            </div>
                            <div>
                                <div class="contact-label">E-posta</div>
                                <div class="contact-value">
                                    <a href="mailto:as43lazer@gmail.com">as43lazer@gmail.com</a>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>
    </main>

    <!-- Alt Bilgi -->
    <footer class="site-footer">
        <div class="container footer-inner">
            <span><strong>AS 43 Lazer Merkezi</strong> &mdash; Lazer Kesim, Abkant Büküm ve Fason Üretim</span>
            <span>Kütahya Ali Baba Sitesi No: 13</span>
        </div>
    </footer>

</body>
</html>"""

def build_lazer_katalog_html():
    k1 = get_katalog_card_media_html(
        "asansor_endustriyel.jpg",
        "Endüstriyel Ürün Grubu",
        "Asansör ve Endüstriyel Parçalar",
        '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="16" height="18" rx="2"></rect><line x1="12" y1="3" x2="12" y2="21"></line><path d="M8 9l-2 3 2 3"></path><path d="M16 9l2 3-2 3"></path></svg>',
        visual_class="catalog-visual", tag_class="catalog-tag", icon_class="catalog-icon-frame"
    )
    k2 = get_katalog_card_media_html(
        "pano_kabin_kasa.jpg",
        "Muhafaza &amp; Gövde",
        "Pano, Kabin ve Kasa Üretimleri",
        '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"></rect><rect x="8" y="8" width="8" height="8" rx="1"></rect><line x1="16" y1="12" x2="17" y2="12"></line></svg>',
        visual_class="catalog-visual", tag_class="catalog-tag", icon_class="catalog-icon-frame"
    )
    k3 = get_katalog_card_media_html(
        "mimari_dekoratif.jpg",
        "Özel Tasarım",
        "Mimari, Dekoratif ve Özel Fason İşler",
        '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 19 8.5 19 15.5 12 22 5 15.5 5 8.5 12 2"></polygon><line x1="12" y1="22" x2="12" y2="15.5"></line><polyline points="19 8.5 12 15.5 5 8.5"></polyline></svg>',
        visual_class="catalog-visual", tag_class="catalog-tag", icon_class="catalog-icon-frame"
    )
    k4 = get_katalog_card_media_html(
        "lazer_abkant.jpg",
        "Fason İşlem",
        "Lazer Kesim ve Abkant Büküm İşleri",
        '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v7"></path><path d="M12 9l-3 5h6l-3-5z"></path><path d="M3 19h10l6-7"></path></svg>',
        visual_class="catalog-visual", tag_class="catalog-tag", icon_class="catalog-icon-frame"
    )
    return (
        LAZER_KATALOG_TEMPLATE
        .replace("{k1}", k1)
        .replace("{k2}", k2)
        .replace("{k3}", k3)
        .replace("{k4}", k4)
    )

def get_cropped_dark_logo_b64():
    logo_path = "asansor_logo.png" if os.path.exists("asansor_logo.png") else ("logo.png" if os.path.exists("logo.png") else "")
    if not logo_path:
        return get_transparent_logo_base64()
    try:
        img = Image.open(logo_path).convert("RGBA")
        datas = img.getdata()
        new_data = []
        for item in datas:
            if len(item) == 4 and item[3] < 50:
                new_data.append((255, 255, 255, 0))
            elif item[0] < 35 and item[1] < 45 and item[2] < 65:
                new_data.append((255, 255, 255, 0))
            elif item[0] > 200 and item[1] > 200 and item[2] > 200:
                new_data.append((15, 23, 42, 255))
            else:
                new_data.append(item)
        img.putdata(new_data)
        bbox = img.getbbox()
        if bbox:
            img = img.crop(bbox)
        w, h = img.size
        if w > 460:
            img = img.resize((460, int(h * (460 / w))), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        return base64.b64encode(buf.getvalue()).decode("ascii")
    except Exception:
        return get_transparent_logo_base64()

STATIC_KATALOG_QR_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 37 37" shape-rendering="crispEdges" role="img" aria-label="AS 43 Lazer Merkezi Dijital Katalog QR Kodu"><rect width="37" height="37" fill="#ffffff"/><path d="M4,4h1v1h-1zM5,4h1v1h-1zM6,4h1v1h-1zM7,4h1v1h-1zM8,4h1v1h-1zM9,4h1v1h-1zM10,4h1v1h-1zM12,4h1v1h-1zM13,4h1v1h-1zM19,4h1v1h-1zM20,4h1v1h-1zM21,4h1v1h-1zM24,4h1v1h-1zM26,4h1v1h-1zM27,4h1v1h-1zM28,4h1v1h-1zM29,4h1v1h-1zM30,4h1v1h-1zM31,4h1v1h-1zM32,4h1v1h-1zM4,5h1v1h-1zM10,5h1v1h-1zM17,5h1v1h-1zM18,5h1v1h-1zM20,5h1v1h-1zM22,5h1v1h-1zM24,5h1v1h-1zM26,5h1v1h-1zM32,5h1v1h-1zM4,6h1v1h-1zM6,6h1v1h-1zM7,6h1v1h-1zM8,6h1v1h-1zM10,6h1v1h-1zM12,6h1v1h-1zM13,6h1v1h-1zM15,6h1v1h-1zM18,6h1v1h-1zM19,6h1v1h-1zM20,6h1v1h-1zM21,6h1v1h-1zM22,6h1v1h-1zM24,6h1v1h-1zM26,6h1v1h-1zM28,6h1v1h-1zM29,6h1v1h-1zM30,6h1v1h-1zM32,6h1v1h-1zM4,7h1v1h-1zM6,7h1v1h-1zM7,7h1v1h-1zM8,7h1v1h-1zM10,7h1v1h-1zM13,7h1v1h-1zM16,7h1v1h-1zM18,7h1v1h-1zM21,7h1v1h-1zM24,7h1v1h-1zM26,7h1v1h-1zM28,7h1v1h-1zM29,7h1v1h-1zM30,7h1v1h-1zM32,7h1v1h-1zM4,8h1v1h-1zM6,8h1v1h-1zM7,8h1v1h-1zM8,8h1v1h-1zM10,8h1v1h-1zM13,8h1v1h-1zM14,8h1v1h-1zM15,8h1v1h-1zM17,8h1v1h-1zM18,8h1v1h-1zM19,8h1v1h-1zM21,8h1v1h-1zM26,8h1v1h-1zM28,8h1v1h-1zM29,8h1v1h-1zM30,8h1v1h-1zM32,8h1v1h-1zM4,9h1v1h-1zM10,9h1v1h-1zM12,9h1v1h-1zM14,9h1v1h-1zM16,9h1v1h-1zM19,9h1v1h-1zM21,9h1v1h-1zM24,9h1v1h-1zM26,9h1v1h-1zM32,9h1v1h-1zM4,10h1v1h-1zM5,10h1v1h-1zM6,10h1v1h-1zM7,10h1v1h-1zM8,10h1v1h-1zM9,10h1v1h-1zM10,10h1v1h-1zM12,10h1v1h-1zM14,10h1v1h-1zM16,10h1v1h-1zM18,10h1v1h-1zM20,10h1v1h-1zM22,10h1v1h-1zM24,10h1v1h-1zM26,10h1v1h-1zM27,10h1v1h-1zM28,10h1v1h-1zM29,10h1v1h-1zM30,10h1v1h-1zM31,10h1v1h-1zM32,10h1v1h-1zM15,11h1v1h-1zM18,11h1v1h-1zM19,11h1v1h-1zM20,11h1v1h-1zM22,11h1v1h-1zM4,12h1v1h-1zM6,12h1v1h-1zM10,12h1v1h-1zM11,12h1v1h-1zM13,12h1v1h-1zM14,12h1v1h-1zM15,12h1v1h-1zM17,12h1v1h-1zM18,12h1v1h-1zM22,12h1v1h-1zM23,12h1v1h-1zM24,12h1v1h-1zM27,12h1v1h-1zM30,12h1v1h-1zM32,12h1v1h-1zM4,13h1v1h-1zM5,13h1v1h-1zM8,13h1v1h-1zM11,13h1v1h-1zM12,13h1v1h-1zM13,13h1v1h-1zM14,13h1v1h-1zM16,13h1v1h-1zM17,13h1v1h-1zM18,13h1v1h-1zM21,13h1v1h-1zM23,13h1v1h-1zM24,13h1v1h-1zM25,13h1v1h-1zM26,13h1v1h-1zM27,13h1v1h-1zM31,13h1v1h-1zM32,13h1v1h-1zM6,14h1v1h-1zM10,14h1v1h-1zM14,14h1v1h-1zM15,14h1v1h-1zM19,14h1v1h-1zM21,14h1v1h-1zM23,14h1v1h-1zM26,14h1v1h-1zM28,14h1v1h-1zM29,14h1v1h-1zM30,14h1v1h-1zM32,14h1v1h-1zM4,15h1v1h-1zM5,15h1v1h-1zM6,15h1v1h-1zM9,15h1v1h-1zM17,15h1v1h-1zM22,15h1v1h-1zM23,15h1v1h-1zM24,15h1v1h-1zM25,15h1v1h-1zM28,15h1v1h-1zM29,15h1v1h-1zM4,16h1v1h-1zM5,16h1v1h-1zM7,16h1v1h-1zM10,16h1v1h-1zM11,16h1v1h-1zM12,16h1v1h-1zM14,16h1v1h-1zM15,16h1v1h-1zM17,16h1v1h-1zM19,16h1v1h-1zM20,16h1v1h-1zM24,16h1v1h-1zM26,16h1v1h-1zM32,16h1v1h-1zM4,17h1v1h-1zM6,17h1v1h-1zM9,17h1v1h-1zM12,17h1v1h-1zM16,17h1v1h-1zM20,17h1v1h-1zM21,17h1v1h-1zM23,17h1v1h-1zM25,17h1v1h-1zM26,17h1v1h-1zM27,17h1v1h-1zM31,17h1v1h-1zM32,17h1v1h-1zM5,18h1v1h-1zM8,18h1v1h-1zM9,18h1v1h-1zM10,18h1v1h-1zM11,18h1v1h-1zM12,18h1v1h-1zM13,18h1v1h-1zM14,18h1v1h-1zM17,18h1v1h-1zM18,18h1v1h-1zM20,18h1v1h-1zM22,18h1v1h-1zM23,18h1v1h-1zM25,18h1v1h-1zM26,18h1v1h-1zM27,18h1v1h-1zM32,18h1v1h-1zM4,19h1v1h-1zM5,19h1v1h-1zM7,19h1v1h-1zM8,19h1v1h-1zM9,19h1v1h-1zM16,19h1v1h-1zM18,19h1v1h-1zM19,19h1v1h-1zM20,19h1v1h-1zM22,19h1v1h-1zM24,19h1v1h-1zM26,19h1v1h-1zM27,19h1v1h-1zM28,19h1v1h-1zM5,20h1v1h-1zM8,20h1v1h-1zM9,20h1v1h-1zM10,20h1v1h-1zM12,20h1v1h-1zM13,20h1v1h-1zM15,20h1v1h-1zM16,20h1v1h-1zM17,20h1v1h-1zM18,20h1v1h-1zM20,20h1v1h-1zM24,20h1v1h-1zM26,20h1v1h-1zM27,20h1v1h-1zM32,20h1v1h-1zM6,21h1v1h-1zM11,21h1v1h-1zM12,21h1v1h-1zM14,21h1v1h-1zM15,21h1v1h-1zM16,21h1v1h-1zM17,21h1v1h-1zM18,21h1v1h-1zM23,21h1v1h-1zM24,21h1v1h-1zM26,21h1v1h-1zM27,21h1v1h-1zM30,21h1v1h-1zM31,21h1v1h-1zM32,21h1v1h-1zM4,22h1v1h-1zM5,22h1v1h-1zM6,22h1v1h-1zM8,22h1v1h-1zM10,22h1v1h-1zM11,22h1v1h-1zM13,22h1v1h-1zM15,22h1v1h-1zM19,22h1v1h-1zM21,22h1v1h-1zM22,22h1v1h-1zM23,22h1v1h-1zM28,22h1v1h-1zM29,22h1v1h-1zM32,22h1v1h-1zM7,23h1v1h-1zM8,23h1v1h-1zM9,23h1v1h-1zM11,23h1v1h-1zM12,23h1v1h-1zM13,23h1v1h-1zM14,23h1v1h-1zM15,23h1v1h-1zM17,23h1v1h-1zM19,23h1v1h-1zM20,23h1v1h-1zM22,23h1v1h-1zM23,23h1v1h-1zM24,23h1v1h-1zM28,23h1v1h-1zM4,24h1v1h-1zM5,24h1v1h-1zM8,24h1v1h-1zM9,24h1v1h-1zM10,24h1v1h-1zM11,24h1v1h-1zM12,24h1v1h-1zM14,24h1v1h-1zM17,24h1v1h-1zM19,24h1v1h-1zM20,24h1v1h-1zM24,24h1v1h-1zM25,24h1v1h-1zM26,24h1v1h-1zM27,24h1v1h-1zM28,24h1v1h-1zM29,24h1v1h-1zM31,24h1v1h-1zM12,25h1v1h-1zM13,25h1v1h-1zM15,25h1v1h-1zM19,25h1v1h-1zM20,25h1v1h-1zM22,25h1v1h-1zM24,25h1v1h-1zM28,25h1v1h-1zM29,25h1v1h-1zM30,25h1v1h-1zM32,25h1v1h-1zM4,26h1v1h-1zM5,26h1v1h-1zM6,26h1v1h-1zM7,26h1v1h-1zM8,26h1v1h-1zM9,26h1v1h-1zM10,26h1v1h-1zM12,26h1v1h-1zM13,26h1v1h-1zM14,26h1v1h-1zM17,26h1v1h-1zM18,26h1v1h-1zM19,26h1v1h-1zM21,26h1v1h-1zM24,26h1v1h-1zM26,26h1v1h-1zM28,26h1v1h-1zM32,26h1v1h-1zM4,27h1v1h-1zM10,27h1v1h-1zM14,27h1v1h-1zM16,27h1v1h-1zM18,27h1v1h-1zM19,27h1v1h-1zM20,27h1v1h-1zM23,27h1v1h-1zM24,27h1v1h-1zM28,27h1v1h-1zM4,28h1v1h-1zM6,28h1v1h-1zM7,28h1v1h-1zM8,28h1v1h-1zM10,28h1v1h-1zM13,28h1v1h-1zM15,28h1v1h-1zM16,28h1v1h-1zM17,28h1v1h-1zM18,28h1v1h-1zM20,28h1v1h-1zM23,28h1v1h-1zM24,28h1v1h-1zM25,28h1v1h-1zM26,28h1v1h-1zM27,28h1v1h-1zM28,28h1v1h-1zM29,28h1v1h-1zM31,28h1v1h-1zM32,28h1v1h-1zM4,29h1v1h-1zM6,29h1v1h-1zM7,29h1v1h-1zM8,29h1v1h-1zM10,29h1v1h-1zM14,29h1v1h-1zM16,29h1v1h-1zM17,29h1v1h-1zM18,29h1v1h-1zM19,29h1v1h-1zM20,29h1v1h-1zM23,29h1v1h-1zM24,29h1v1h-1zM28,29h1v1h-1zM29,29h1v1h-1zM30,29h1v1h-1zM32,29h1v1h-1zM4,30h1v1h-1zM6,30h1v1h-1zM7,30h1v1h-1zM8,30h1v1h-1zM10,30h1v1h-1zM12,30h1v1h-1zM14,30h1v1h-1zM15,30h1v1h-1zM16,30h1v1h-1zM19,30h1v1h-1zM20,30h1v1h-1zM21,30h1v1h-1zM22,30h1v1h-1zM23,30h1v1h-1zM24,30h1v1h-1zM25,30h1v1h-1zM28,30h1v1h-1zM31,30h1v1h-1zM32,30h1v1h-1zM4,31h1v1h-1zM10,31h1v1h-1zM13,31h1v1h-1zM17,31h1v1h-1zM20,31h1v1h-1zM22,31h1v1h-1zM24,31h1v1h-1zM25,31h1v1h-1zM26,31h1v1h-1zM29,31h1v1h-1zM4,32h1v1h-1zM5,32h1v1h-1zM6,32h1v1h-1zM7,32h1v1h-1zM8,32h1v1h-1zM9,32h1v1h-1zM10,32h1v1h-1zM12,32h1v1h-1zM14,32h1v1h-1zM15,32h1v1h-1zM16,32h1v1h-1zM17,32h1v1h-1zM20,32h1v1h-1zM24,32h1v1h-1zM25,32h1v1h-1zM28,32h1v1h-1zM32,32h1v1h-1z" fill="#0f172a"/></svg>'

def generate_katalog_qr_svg(qr_filename="as43-lazer-katalog-qr.png"):
    base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
    candidates = [
        qr_filename,
        os.path.join("katalog_gorselleri", qr_filename),
        os.path.join("assets", qr_filename),
        os.path.join(base_dir, qr_filename),
        os.path.join(base_dir, "katalog_gorselleri", qr_filename),
        os.path.join(base_dir, "assets", qr_filename),
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                with open(path, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("ascii")
                return f'<img src="data:image/png;base64,{b64}" alt="AS 43 Lazer Merkezi Dijital Katalog QR Kodu">'
            except Exception:
                pass
    return STATIC_KATALOG_QR_SVG

def build_brosur_a4_html():
    logo_b64 = get_cropped_dark_logo_b64()
    logo_html = f'<img src="data:image/png;base64,{logo_b64}" alt="AS 43 Logo">' if logo_b64 else '<strong style="font-size:20px;color:#0f172a;">AS 43 ASANSÖR</strong>'
    qr_svg = generate_katalog_qr_svg("as43-lazer-katalog-qr.png")

    v1 = get_katalog_card_media_html(
        "asansor_endustriyel.jpg",
        "Endüstriyel Grubu",
        "Asansör ve Endüstriyel Parçalar",
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="4" y="3" width="16" height="18" rx="2"></rect><line x1="12" y1="3" x2="12" y2="21"></line></svg>'
    )
    v2 = get_katalog_card_media_html(
        "pano_kabin_kasa.jpg",
        "Muhafaza &amp; Gövde",
        "Pano, Kabin ve Kasa Üretimleri",
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="4" y="4" width="16" height="16" rx="2"></rect><rect x="8" y="8" width="8" height="8" rx="1"></rect></svg>'
    )
    v3 = get_katalog_card_media_html(
        "mimari_dekoratif.jpg",
        "Özel Tasarım",
        "Mimari, Dekoratif ve Özel Fason İşler",
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><polygon points="12 2 19 8.5 19 15.5 12 22 5 15.5 5 8.5 12 2"></polygon></svg>'
    )
    v4 = get_katalog_card_media_html(
        "lazer_abkant.jpg",
        "Fason İşlem",
        "Lazer Kesim ve Abkant Büküm İşleri",
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M12 2v7"></path><path d="M12 9l-3 5h6l-3-5z"></path><path d="M3 19h10l6-7"></path></svg>'
    )

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AS 43 Lazer Merkezi — A4 Katalog Broşür</title>
    <style>
        @page {{
            size: A4 portrait;
            margin: 0;
        }}
        :root {{
            --bg-studio: #f1f5f9;
            --bg-white: #ffffff;
            --bg-soft: #f8fafc;
            --bg-dark: #0f172a;
            --bg-dark-2: #1e293b;
            --text-main: #0f172a;
            --text-body: #334155;
            --text-muted: #64748b;
            --accent: #f97316;
            --accent-dark: #ea580c;
            --accent-soft: #fff7ed;
            --border: #e2e8f0;
        }}
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background-color: var(--bg-studio);
            color: var(--text-body);
            -webkit-print-color-adjust: exact;
            print-color-adjust: exact;
            padding: 12px 12px 28px;
        }}
        .print-toolbar {{
            max-width: 21cm;
            margin: 0 auto 14px;
            background: var(--bg-white);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 12px 18px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
        }}
        .print-toolbar span {{ font-size: 0.9rem; color: var(--text-body); font-weight: 500; }}
        .print-btn {{
            border: none;
            background: var(--accent);
            color: #ffffff;
            font-weight: 700;
            font-size: 0.92rem;
            padding: 10px 18px;
            border-radius: 8px;
            cursor: pointer;
            white-space: nowrap;
        }}
        .print-btn:hover {{ background: var(--accent-dark); }}
        .a4-page {{
            width: 21cm;
            height: 29.7cm;
            margin: 0 auto;
            background: var(--bg-white);
            box-shadow: 0 18px 45px rgba(15, 23, 42, 0.16);
            padding: 0.95cm 1.15cm;
            display: flex;
            flex-direction: column;
            gap: 11px;
            position: relative;
            overflow: hidden;
            border-top: 6px solid var(--accent);
        }}
        .header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 18px;
            padding-bottom: 10px;
            border-bottom: 2px solid var(--border);
        }}
        .logo-wrap {{ flex-shrink: 0; display: flex; align-items: center; }}
        .logo-wrap img {{ height: 48px; width: auto; display: block; }}
        .header-title {{ text-align: right; }}
        .header-kicker {{
            display: inline-block;
            font-size: 9px;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: var(--accent-dark);
            background: var(--accent-soft);
            padding: 3px 9px;
            border-radius: 999px;
            margin-bottom: 3px;
        }}
        .header-title h1 {{ font-size: 21px; font-weight: 800; color: var(--text-main); line-height: 1.15; letter-spacing: -0.02em; }}
        .header-title p {{ font-size: 12px; font-weight: 600; color: var(--accent-dark); margin-top: 2px; }}
        .about-box {{
            background: var(--bg-soft);
            border: 1px solid var(--border);
            border-left: 4px solid var(--accent);
            border-radius: 10px;
            padding: 10px 14px;
        }}
        .section-label {{
            font-size: 9.5px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--accent-dark);
            margin-bottom: 3px;
        }}
        .about-box p {{ font-size: 11px; line-height: 1.5; color: var(--text-body); }}
        .catalog-section {{ display: flex; flex-direction: column; gap: 7px; }}
        .section-heading {{ display: flex; align-items: baseline; justify-content: space-between; gap: 10px; }}
        .section-heading h2 {{ font-size: 14.5px; font-weight: 800; color: var(--text-main); }}
        .section-heading span {{ font-size: 10px; color: var(--text-muted); font-weight: 500; }}
        .catalog-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 11px; }}
        .card {{
            border: 1px solid var(--border);
            border-radius: 12px;
            overflow: hidden;
            background: var(--bg-white);
            display: flex;
            flex-direction: column;
        }}
        .card-visual {{
            height: 108px;
            background: linear-gradient(135deg, var(--bg-dark) 0%, var(--bg-dark-2) 100%);
            border-bottom: 2.5px solid var(--accent);
            position: relative;
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 14px;
            overflow: hidden;
        }}
        .card-visual.has-photo {{ padding: 0; display: block; }}
        .card-visual.has-photo img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }}
        .card-visual.has-photo::after {{
            content: "";
            position: absolute;
            inset: 0;
            background: linear-gradient(180deg, rgba(15, 23, 42, 0.45) 0%, rgba(15, 23, 42, 0.05) 55%);
            pointer-events: none;
        }}
        .card-tag {{
            position: absolute;
            top: 9px;
            left: 10px;
            z-index: 2;
            font-size: 8.5px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #ffffff;
            background: rgba(15, 23, 42, 0.82);
            border: 1px solid rgba(249, 115, 22, 0.75);
            padding: 3px 8px;
            border-radius: 999px;
        }}
        .card-icon {{
            position: relative;
            z-index: 1;
            width: 44px;
            height: 44px;
            border-radius: 10px;
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.16);
            color: #fb923c;
            display: flex;
            align-items: center;
            justify-content: center;
            margin-left: auto;
        }}
        .card-body {{ padding: 10px 13px; }}
        .card-body h3 {{ font-size: 12.5px; font-weight: 700; color: var(--text-main); margin-bottom: 4px; }}
        .card-body p {{ font-size: 10.6px; line-height: 1.44; color: var(--text-body); }}
        .process-section {{ display: flex; flex-direction: column; gap: 7px; }}
        .process-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
        .step-card {{
            background: var(--bg-soft);
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 10px 11px;
        }}
        .step-head {{ display: flex; align-items: center; gap: 7px; margin-bottom: 4px; }}
        .step-num {{
            width: 21px;
            height: 21px;
            border-radius: 50%;
            background: var(--accent);
            color: #ffffff;
            font-size: 10.5px;
            font-weight: 800;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .step-card h3 {{ font-size: 11px; font-weight: 700; color: var(--text-main); line-height: 1.25; }}
        .step-card p {{ font-size: 10px; line-height: 1.42; color: var(--text-body); }}
        .footer-contact {{
            margin-top: auto;
            background: linear-gradient(145deg, var(--bg-dark), var(--bg-dark-2));
            color: #f8fafc;
            border-radius: 14px;
            border-top: 3.5px solid var(--accent);
            padding: 14px 16px;
            display: grid;
            grid-template-columns: 1fr auto;
            gap: 18px;
            align-items: center;
        }}
        .quote-note {{
            font-size: 10.5px;
            line-height: 1.48;
            color: #e2e8f0;
            margin-bottom: 9px;
            padding-bottom: 8px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.14);
        }}
        .quote-note strong {{ color: #fdba74; }}
        .contact-rows {{ display: flex; flex-direction: column; gap: 4px; }}
        .contact-row {{ display: flex; align-items: center; gap: 8px; font-size: 10.8px; color: #f8fafc; }}
        .contact-row strong {{ color: #fdba74; min-width: 116px; font-weight: 700; }}
        .qr-box {{
            background: #ffffff;
            border-radius: 12px;
            padding: 10px 12px;
            text-align: center;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 5px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
        }}
        .qr-frame {{
            background: #ffffff;
            padding: 6px;
            border-radius: 8px;
        }}
        .qr-box svg,
        .qr-box img {{ width: 92px; height: 92px; display: block; object-fit: contain; }}
        .qr-caption {{ font-size: 9px; font-weight: 800; color: var(--text-main); letter-spacing: 0.02em; line-height: 1.2; }}
        .qr-url {{ font-size: 7.8px; color: var(--accent-dark); font-weight: 700; }}
        @media print {{
            body {{ background: #ffffff; padding: 0; }}
            .print-toolbar {{ display: none !important; }}
            .a4-page {{
                margin: 0;
                box-shadow: none;
                page-break-after: avoid;
                page-break-inside: avoid;
            }}
        }}
    </style>
</head>
<body>
    <div class="print-toolbar">
        <span><strong>A4 Broşür Önizlemesi</strong> — Tek sayfa dikey PDF çıktısı için sağdaki butonu kullanın.</span>
        <button class="print-btn" onclick="window.print()">🖨️ Önizle ve PDF Olarak Yazdır / Kaydet</button>
    </div>

    <div class="a4-page">
        <header class="header">
            <div class="logo-wrap">{logo_html}</div>
            <div class="header-title">
                <span class="header-kicker">Dijital &amp; Baskı Kataloğu</span>
                <h1>AS 43 Lazer Merkezi</h1>
                <p>Lazer Kesim, Abkant Büküm ve Fason Üretim</p>
            </div>
        </header>

        <section class="about-box" aria-label="Hakkımızda">
            <div class="section-label">Hakkımızda</div>
            <p>
                Asansör üretimi ve sac işçiliğindeki köklü tecrübemizi, <strong>AS 43 Lazer Merkezi</strong> bünyesinde fason üretim gücüne dönüştürüyoruz. Lazer kesim, abkant büküm ve tamamlayıcı metal işlemlerle işletmelere hızlı, ölçülü ve güvenilir üretim desteği sunuyoruz.
            </p>
        </section>

        <section class="catalog-section" aria-label="Ürün ve İş Alanları">
            <div class="section-heading">
                <h2>Ürün ve Fason İş Alanlarımız</h2>
                <span>Çizime ve ihtiyaca uygun sac işleme çözümleri</span>
            </div>
            <div class="catalog-grid">
                <article class="card">
                    {v1}
                    <div class="card-body">
                        <h3>Asansör ve Endüstriyel Parçalar</h3>
                        <p>Asansör aksamları, bağlantı elemanları ve sanayi kullanımına yönelik sac parçalar. Çizimlerinize uygun, temiz ve düzenli üretim desteği sağlıyoruz.</p>
                    </div>
                </article>
                <article class="card">
                    {v2}
                    <div class="card-body">
                        <h3>Pano, Kabin ve Kasa Üretimleri</h3>
                        <p>Elektrik panoları, makine muhafazaları, kontrol kutuları ve özel sac kasalar. Montaja hazır, temiz bükümlü ve ölçülü gövde üretimleri gerçekleştiriyoruz.</p>
                    </div>
                </article>
                <article class="card">
                    {v3}
                    <div class="card-body">
                        <h3>Mimari, Dekoratif ve Özel Fason İşler</h3>
                        <p>Dekoratif seperatörler, cephe ve iç mekan metal detayları ile talebe özel fason projeler. Projeye özel tasarım kesimleri ve tamamlayıcı işlemleri uyguluyoruz.</p>
                    </div>
                </article>
                <article class="card">
                    {v4}
                    <div class="card-body">
                        <h3>Lazer Kesim ve Abkant Büküm İşleri</h3>
                        <p>İhtiyaca ve çizime göre sac kesim ile farklı form ve ölçülerde tekrarlanabilir büküm uygulamaları. Tekli parçalardan düzenli siparişlere kadar hizmet veriyoruz.</p>
                    </div>
                </article>
            </div>
        </section>

        <section class="process-section" aria-label="Çalışma İşleyişi">
            <div class="section-heading">
                <h2>Teklif ve Üretim Süreci</h2>
                <span>Hızlı ve planlı 3 adımlı iş akışı</span>
            </div>
            <div class="process-grid">
                <div class="step-card">
                    <div class="step-head">
                        <span class="step-num">1</span>
                        <h3>Çizim, Ölçü veya Numune Paylaşımı</h3>
                    </div>
                    <p>Üretilmesini istediğiniz parçaya ait çizim, ölçü veya örnek görseli bizimle paylaşırsınız.</p>
                </div>
                <div class="step-card">
                    <div class="step-head">
                        <span class="step-num">2</span>
                        <h3>Uygunluk ve Fiyat Netleşmesi</h3>
                    </div>
                    <p>Talebiniz üretim açısından incelenir; uygunluk, termin ve fiyat bilgisi kısa sürede netleştirilir.</p>
                </div>
                <div class="step-card">
                    <div class="step-head">
                        <span class="step-num">3</span>
                        <h3>Üretime Alınma ve Teslim</h3>
                    </div>
                    <p>Onayınızın ardından iş planına alınarak ölçülü işçilikle hazırlanır ve teslim edilir.</p>
                </div>
            </div>
        </section>

        <footer class="footer-contact">
            <div>
                <p class="quote-note">
                    Çizim, ölçü veya adet bilgilerinizi paylaşarak hızlı fiyat teklifi alabilir; dijital kataloğumuza <strong>https://tinyurl.com/as43-katalog</strong> bağlantısı veya QR kod üzerinden ulaşabilirsiniz.
                </p>
                <div class="contact-rows">
                    <div class="contact-row"><strong>Adres:</strong><span>Kütahya Ali Baba Sitesi No: 13</span></div>
                    <div class="contact-row"><strong>Telefon / WhatsApp:</strong><span>0555 555 55 55</span></div>
                    <div class="contact-row"><strong>E-posta:</strong><span>as43lazer@gmail.com</span></div>
                    <div class="contact-row"><strong>Dijital Katalog:</strong><span>https://tinyurl.com/as43-katalog</span></div>
                </div>
            </div>
            <div class="qr-box">
                <div class="qr-frame">{qr_svg}</div>
                <div class="qr-caption">Dijital Katalog İçin Okutun</div>
                <div class="qr-url">https://tinyurl.com/as43-katalog</div>
            </div>
        </footer>
    </div>
</body>
</html>"""

def render_lazer_katalog(fullscreen=False):
    import streamlit.components.v1 as components
    katalog_html = build_lazer_katalog_html()
    if fullscreen:
        st.markdown("""
            <style>
            header[data-testid="stHeader"], [data-testid="stSidebar"] { display: none !important; }
            .main .block-container { padding: 0 !important; max-width: 100% !important; }
            </style>
        """, unsafe_allow_html=True)
        components.html(katalog_html, height=1800, scrolling=True)
    else:
        components.html(katalog_html, height=1650, scrolling=True)

# --- 📖 MÜŞTERİ DİJİTAL KATALOG GÖRÜNÜMÜ (ŞİFRESİZ QR ERİŞİMİ) ---
if st.query_params.get("katalog") == "lazer":
    render_lazer_katalog(fullscreen=True)
    st.stop()

# --- 📱 MOBİL QR TARAMA SİMÜLATÖRÜ ---
if "id" in st.query_params:
    scan_id = st.query_params["id"]
    
    st.markdown("<div class='logo-container'>", unsafe_allow_html=True)
    logo_b64_scan = get_transparent_logo_base64()
    if logo_b64_scan:
        st.markdown(f"<img src='data:image/png;base64,{logo_b64_scan}' class='logo-img'>", unsafe_allow_html=True)
    else:
        st.markdown("<h2 style='color:#F59E0B;'>AS43 ASANSÖR</h2>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown(f"<div class='main-title'>📱 Mobil QR Tarama Servisi</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='main-subtitle'>{scan_id} Asansör Raporu</div>", unsafe_allow_html=True)
    
    col_id = "Asansör_ID"
    satir = df_asansor[df_asansor[col_id].astype(str) == str(scan_id)]
    if not satir.empty:
        d = satir.iloc[0]
        val_durum = str(d["Durum (Etiket)"]).strip()
        color = "#22c55e" if val_durum.lower() == "mavi" else "#ef4444"
        
        st.markdown(f"""
        <div style='background: #1e293b; border-left: 8px solid {color}; border-radius: 12px; padding: 1.5rem; box-shadow: 0 4px 15px rgba(0,0,0,0.3); color: #f8fafc;'>
            <h3 style='margin-top:0; color:#F59E0B;'>🛠️ Sistem Kaydı: {scan_id}</h3>
            <p style='margin: 8px 0;'><b>📍 Konum:</b> {d['Konum']}</p>
            <p style='margin: 8px 0;'><b>⚡ Mevcut Etiket Durumu:</b> <span style='background: {color}; color: white; padding: 3px 10px; border-radius: 6px; font-weight: bold;'>{val_durum} Etiket</span></p>
            <p style='margin: 8px 0;'><b>📝 Son Bakım Notu:</b> {d['Son_Bakım_Notları']}</p>
            <p style='margin: 8px 0;'><b>❌ Bekleyen Eksik:</b> {d['Bekleyen_Eksikler']}</p>
            <p style='margin: 8px 0;'><b>🏠 Bina Adresi:</b> {d['Adres']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.info("Bu ekran saha teknisyenlerinin anlık sorgulama yapması için açık durumdadır.")
    else:
        st.error("Kayıt bulunamadı.")
    st.stop()

# --- GÜVENLİ YETKİLENDİRME (AUTH) SİSTEMİ ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

USER_PASSWORDS = {
    "ahmet": "as43ahmet",
    "mehmet": "as43mehmet",
    "metin": "as43metin",
    "mesut": "as43mesut",
    "sena": "as43sena",
    "ünal": "as43unal",
    "unal": "as43unal",
    "ayça": "as43ayca",
    "ayca": "as43ayca",
    "onur": "as43onur",
    "admin": "as43admin"
}

USER_DB = {username: hash_password(password) for username, password in USER_PASSWORDS.items()}

# Eğer URL'de önceden kaydedilmiş aktif bir oturum parametresi varsa, session_state'e yükle (Yenileme koruması)
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if not st.session_state["authenticated"] and "user" in st.query_params:
    saved_user = st.query_params["user"].lower()
    if saved_user in USER_PASSWORDS:
        st.session_state["authenticated"] = True
        if saved_user in ["unal", "ünal"]:
            st.session_state["username"] = "Ünal"
        elif saved_user in ["ayca", "ayça"]:
            st.session_state["username"] = "Ayça"
        else:
            st.session_state["username"] = saved_user.capitalize()

if not st.session_state["authenticated"]:
    st.markdown("""
        <style>
        div[data-testid="stForm"] {
            background: #1e293b !important;
            border: 2px solid #F59E0B !important;
            border-radius: 16px !important;
            padding: 2.5rem !important;
            max-width: 480px !important;
            margin: 5% auto !important;
            box-shadow: 0 10px 25px rgba(0,0,0,0.5) !important;
            text-align: center;
        }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height: 40px;'></div>", unsafe_allow_html=True)
    
    col_l1, col_l2, col_l3 = st.columns([1, 2, 1])
    with col_l2:
        with st.form("login_form"):
            # GİRİŞ EKRANI LOGO
            logo_b64_login = get_transparent_logo_base64()
            if logo_b64_login:
                st.markdown(f"""
                    <div class="logo-container">
                        <img src="data:image/png;base64,{logo_b64_login}" class="logo-img" />
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("<h1 style='color: #F59E0B; font-weight:800; text-align:center;'>AS43 GRUP</h1>", unsafe_allow_html=True)
                
            st.markdown("<h3 style='margin-top: 5px; margin-bottom: 5px; color:#f8fafc; text-align:center;'>Yönetim Portalı Girişi</h3>", unsafe_allow_html=True)
            st.markdown("<p style='color: #94a3b8; font-size: 0.85rem; text-align:center;'>Güvenli ERP ve Teklif Yönetim Alanı</p>", unsafe_allow_html=True)
            
            username_input = st.text_input("👤 Kullanıcı Adı:", placeholder="Kullanıcı adınızı girin").lower().strip()
            password_input = st.text_input("🔑 Şifre:", type="password", placeholder="Şifrenizi girin").strip()
            submit_login = st.form_submit_button("Giriş Yap 🚀")
            
            if submit_login:
                is_valid = False
                if username_input in USER_DB:
                    correct_password = USER_PASSWORDS[username_input]
                    if password_input == correct_password or hash_password(password_input) == USER_DB[username_input]:
                        is_valid = True
                
                if is_valid:
                    st.session_state["authenticated"] = True
                    st.query_params["user"] = username_input
                    if username_input in ["unal", "ünal"]:
                        display_name = "Ünal"
                    elif username_input in ["ayca", "ayça"]:
                        display_name = "Ayça"
                    else:
                        display_name = username_input.capitalize()
                        
                    st.session_state["username"] = display_name
                    st.success("Giriş Başarılı! Konsol Yükleniyor...")
                    st.rerun()
                else:
                    st.error("Hatalı Kullanıcı Adı veya Şifre!")
        
        st.markdown("<p style='font-size:0.75rem; color:#64748b; margin-top:20px; text-align:center;'>Yetki veya şifre sıfırlama taleplerinizi sistem yöneticisine bildiriniz.</p>", unsafe_allow_html=True)
    st.stop()

# --- ANLIK EUR/TRY DÖVİZ ENTEGRASYONU ---
@st.cache_data(ttl=60)
def get_live_eur_rate():
    # 1. GenelPara API (Turkish free market)
    try:
        url = "https://api.genelpara.com/embed/para-birimleri.json"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req, timeout=4) as response:
            res_data = json.loads(response.read().decode())
            if "EUR" in res_data and "satis" in res_data["EUR"]:
                val = float(res_data["EUR"]["satis"].replace(",", "."))
                if val > 10:
                    return val
    except Exception:
        pass

    # 2. ExchangeRate-API V4 (real-time free API, frequently updated)
    try:
        url = "https://api.exchangerate-api.com/v4/latest/EUR"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req, timeout=4) as response:
            res_data = json.loads(response.read().decode())
            if "rates" in res_data and "TRY" in res_data["rates"]:
                val = float(res_data["rates"]["TRY"])
                if val > 10:
                    return val
    except Exception:
        pass

    # 3. TCMB (Central Bank of Turkey) Official XML
    try:
        import xml.etree.ElementTree as ET
        url = "https://www.tcmb.gov.tr/kurlar/today.xml"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req, timeout=4) as response:
            xml_data = response.read()
            root = ET.fromstring(xml_data)
            for currency in root.findall('Currency'):
                if currency.get('CurrencyCode') == 'EUR':
                    forex_selling = currency.find('ForexSelling').text
                    if forex_selling:
                        val = float(forex_selling)
                        if val > 10:
                            return val
    except Exception:
        pass

    # 4. Open ER-API (fallback)
    try:
        url = "https://open.er-api.com/v6/latest/EUR"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req, timeout=4) as response:
            res_data = json.loads(response.read().decode())
            if res_data.get("result") == "success":
                val = float(res_data["rates"]["TRY"])
                if val > 10:
                    return val
    except Exception:
        pass

    return 55.10

if "exchange_mode" not in st.session_state:
    st.session_state["exchange_mode"] = "Canlı"
if "live_rate" not in st.session_state:
    st.session_state["live_rate"] = get_live_eur_rate()
if "custom_rate" not in st.session_state:
    st.session_state["custom_rate"] = st.session_state["live_rate"]

active_rate = st.session_state["live_rate"] if st.session_state["exchange_mode"] == "Canlı" else st.session_state["custom_rate"]

# Initialize widget keys early at the script level to prevent KeyError in callbacks during reruns
if "lazer_eur_widget" not in st.session_state:
    st.session_state["lazer_eur_widget"] = 1.3300
if "lazer_try_widget" not in st.session_state:
    st.session_state["lazer_try_widget"] = 1.3300 * active_rate
    
if "bukum_eur_widget" not in st.session_state:
    st.session_state["bukum_eur_widget"] = 0.6600
if "bukum_try_widget" not in st.session_state:
    st.session_state["bukum_try_widget"] = 0.6600 * active_rate
    
if "iscilik_eur_widget" not in st.session_state:
    st.session_state["iscilik_eur_widget"] = 0.2500
if "iscilik_try_widget" not in st.session_state:
    st.session_state["iscilik_try_widget"] = 0.2500 * active_rate

# --- SOL MENÜ (SIDEBAR) BÖLÜMÜ ---
st.sidebar.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)

# SOL MENÜ ŞEFFAF LOGO
logo_b64_sb = get_transparent_logo_base64()
if logo_b64_sb:
    st.sidebar.markdown(f"""
        <div class="logo-container">
            <img src="data:image/png;base64,{logo_b64_sb}" class="logo-img" style="max-width:160px;" />
        </div>
    """, unsafe_allow_html=True)
else:
    st.sidebar.markdown("<h2 style='color:#F59E0B; margin:0;'>AS43 GRUP</h2>", unsafe_allow_html=True)

st.sidebar.markdown("</div>", unsafe_allow_html=True)

st.sidebar.markdown(f"<div style='text-align:center; color:#94a3b8; font-size:0.85rem; margin-top:5px;'>👤 Hoş Geldiniz, <b>{st.session_state['username']}</b></div>", unsafe_allow_html=True)
st.sidebar.markdown("---")

secilen_modul = st.sidebar.radio(
    "Görüntülenecek Modül:",
    [
        "✍️ Akıllı Teklif Sihirbazı",
        "💼 Asansör Satış & Revizyon",
        "🛗 Kabin Üretim İş Emri",
        "📖 Dijital Katalog (Lazer Merkezi)",
        "📄 Broşür & PDF Katalog",
        "📋 Geçmiş Teklifler & Takip",
        "⚙️ Sistem Ayarları & Sac Fiyatları",
        "📦 Stok Yönetimi",
        "📊 Finans & Muhasebe Raporu"
    ]
)

st.sidebar.markdown("---")

st.sidebar.markdown("#### 💶 EUR/TRY Döviz Kuru")
cur_mode = st.sidebar.selectbox("Kur Modu:", ["Canlı", "Manuel"], index=0 if st.session_state["exchange_mode"] == "Canlı" else 1)
st.session_state["exchange_mode"] = cur_mode

if cur_mode == "Manuel":
    manuel_kur = st.sidebar.number_input("Manuel Kur (TL):", min_value=1.0, value=float(st.session_state["custom_rate"]), step=0.1)
    st.session_state["custom_rate"] = manuel_kur
    active_rate = manuel_kur
else:
    active_rate = st.session_state["live_rate"]

st.sidebar.markdown(
    f"<div style='background: #ffffff; border: 1.5px solid #f97316; border-radius: 8px; padding: 12px; text-align: center; margin-bottom: 8px; box-shadow: 0 2px 4px rgba(249, 115, 22, 0.05);'>"
    f"<span style='font-size: 0.75rem; color:#64748b; font-weight:600; text-transform: uppercase; letter-spacing: 0.05em;'>AKTİF EUR/TRY KURU</span><br>"
    f"<span style='font-size: 1.6rem; font-weight: 850; color: #ea580c;'>{active_rate:.4f} TL</span><br>"
    f"<span style='font-size: 0.75rem; color:#94a3b8; font-weight:500;'>Mod: {cur_mode}</span>"
    f"</div>", 
    unsafe_allow_html=True
)

if cur_mode == "Canlı":
    if st.sidebar.button("🔄 Canlı Kuru Yenile", key="btn_refresh_rate"):
        st.cache_data.clear() # Clear Streamlit cache
        st.session_state["live_rate"] = get_live_eur_rate()
        st.toast("Döviz kuru piyasadan başarıyla güncellendi!", icon="✅")
        st.rerun()

st.sidebar.markdown("<br>", unsafe_allow_html=True)
if st.sidebar.button("🔓 Güvenli Çıkış Yap", key="btn_logout"):
    st.session_state["authenticated"] = False
    st.session_state["username"] = ""
    st.query_params.clear()
    st.rerun()

st.sidebar.markdown("<div style='text-align: center; color: #64748b; font-size: 0.75rem; margin-top:30px;'>AS43 Asansör & Metal ERP v2.0</div>", unsafe_allow_html=True)

# ========================================================
# 1. MODÜL: AKILLI TEKLİF SİHİRBAZI
# ========================================================
if secilen_modul == "✍️ Akıllı Teklif Sihirbazı":
    logo_b64 = get_transparent_logo_base64()
    if logo_b64:
        st.markdown(f"""
            <div style="display: flex; justify-content: center; margin-bottom: 8px;">
                <img src="data:image/png;base64,{logo_b64}" style="max-height: 80px;" />
            </div>
        """, unsafe_allow_html=True)
    st.markdown("<div class='main-title'>Akıllı Maliyet & Teklif Sihirbazı</div>", unsafe_allow_html=True)
    st.markdown("<div class='main-subtitle'>Sac Kesim, Büküm, İşçilik ve Operasyon Hesaplama Modülü</div>", unsafe_allow_html=True)
    
    col_w1, col_w2 = st.columns([1, 1.1])
    
    with col_w1:
        tab_calc, tab_tech = st.tabs(["💰 Maliyet & Fiyat Hesaplama", "📐 Teknik Detaylar & Görseller (Resimli Teklif Eki)"])
        
        with tab_calc:
            st.subheader("📋 Teklif Parametreleri")
            musteri_adi = st.text_input("Müşteri / Firma Adı:", value="Özsoy Asansör A.Ş.")
            
            sablon = st.selectbox(
                "Kabin / Karkas Şablonu Seçin:",
                [
                    "Standart Kabin (Paslanmaz)",
                    "Lüks Paslanmaz Kabin (Desenli/Aynalı)",
                    "Panoramik Kabin",
                    "Yük & Sedye Kabini",
                    "Ağırlık Karkası",
                    "Süspansiyon Karkası",
                    "Özel Tasarım Metal İmalat"
                ]
            )
            
            st.markdown("##### 🛠️ Hammadde Bilgileri")
            sac_tipleri = df_sac_fiyatlari["Malzeme_Tipi"].tolist()
            secilen_sac = st.selectbox("Sac Malzeme Tipi:", sac_tipleri)
            
            sac_fiyat_row = df_sac_fiyatlari[df_sac_fiyatlari["Malzeme_Tipi"] == secilen_sac]
            birim_fiyat_eur_kg = float(sac_fiyat_row["Birim_Fiyat_EUR_kg"].iloc[0])
            
            st.caption(f"ℹ️ Veritabanı Birim Fiyatı: **{birim_fiyat_eur_kg:.2f} EUR/kg**")
            
            col_inp1, col_inp2, col_inp3 = st.columns(3)
            with col_inp1:
                sac_kalinligi = st.selectbox("Sac Kalınlığı (mm):", [1.0, 1.2, 1.5, 2.0, 3.0, 4.0, 5.0], index=2)
            with col_inp2:
                net_agirlik = st.number_input("Net Ağırlık (kg):", min_value=0.1, value=120.0, step=1.0)
            with col_inp3:
                fire_orani = st.number_input("Fire Oranı (%):", min_value=0.0, max_value=100.0, value=15.0, step=1.0)
                
            st.markdown("##### ⚡ Operasyon Süreleri (Dakika)")
            col_time1, col_time2, col_time3 = st.columns(3)
            with col_time1:
                lazer_suresi = st.number_input("Lazer Kesim Süresi (dk):", min_value=0.0, value=45.0, step=5.0)
            with col_time2:
                bukum_suresi = st.number_input("Büküm Süresi (dk):", min_value=0.0, value=30.0, step=5.0)
            with col_time3:
                iscilik_suresi = st.number_input("Montaj/İşçilik Süresi (dk):", min_value=0.0, value=60.0, step=10.0)
                
            st.markdown("##### 💶 Birim Dakika Maliyetleri (Çift Para Birimli - EUR / TL)")
            
            # Handle exchange rate changes globally
            if "last_active_rate" not in st.session_state:
                st.session_state["last_active_rate"] = active_rate
                
            if st.session_state["last_active_rate"] != active_rate:
                if "lazer_eur_widget" in st.session_state:
                    st.session_state["lazer_try_widget"] = st.session_state["lazer_eur_widget"] * active_rate
                if "bukum_eur_widget" in st.session_state:
                    st.session_state["bukum_try_widget"] = st.session_state["bukum_eur_widget"] * active_rate
                if "iscilik_eur_widget" in st.session_state:
                    st.session_state["iscilik_try_widget"] = st.session_state["iscilik_eur_widget"] * active_rate
                st.session_state["last_active_rate"] = active_rate
                
            # Callback functions for bi-directional updates with safety checks
            def update_lazer_from_try():
                if "lazer_try_widget" in st.session_state:
                    st.session_state["lazer_eur_widget"] = st.session_state["lazer_try_widget"] / active_rate if active_rate > 0 else 0.0
            def update_lazer_from_eur():
                if "lazer_eur_widget" in st.session_state:
                    st.session_state["lazer_try_widget"] = st.session_state["lazer_eur_widget"] * active_rate

            def update_bukum_from_try():
                if "bukum_try_widget" in st.session_state:
                    st.session_state["bukum_eur_widget"] = st.session_state["bukum_try_widget"] / active_rate if active_rate > 0 else 0.0
            def update_bukum_from_eur():
                if "bukum_eur_widget" in st.session_state:
                    st.session_state["bukum_try_widget"] = st.session_state["bukum_eur_widget"] * active_rate

            def update_iscilik_from_try():
                if "iscilik_try_widget" in st.session_state:
                    st.session_state["iscilik_eur_widget"] = st.session_state["iscilik_try_widget"] / active_rate if active_rate > 0 else 0.0
            def update_iscilik_from_eur():
                if "iscilik_eur_widget" in st.session_state:
                    st.session_state["iscilik_try_widget"] = st.session_state["iscilik_eur_widget"] * active_rate

            col_cost1, col_cost2, col_cost3 = st.columns(3)
            
            with col_cost1:
                st.markdown("**Lazer Kesim**")
                lazer_dakika_maliyet = st.number_input("EUR / Dakika:", min_value=0.00, format="%.4f", step=0.05, key="lazer_eur_widget", on_change=update_lazer_from_eur)
                lazer_try_val = st.number_input("TL / Dakika:", min_value=0.00, format="%.2f", step=1.0, key="lazer_try_widget", on_change=update_lazer_from_try)

            with col_cost2:
                st.markdown("**Büküm**")
                bukum_dakika_maliyet = st.number_input("EUR / Dakika:", min_value=0.00, format="%.4f", step=0.05, key="bukum_eur_widget", on_change=update_bukum_from_eur)
                bukum_try_val = st.number_input("TL / Dakika:", min_value=0.00, format="%.2f", step=1.0, key="bukum_try_widget", on_change=update_bukum_from_try)

            with col_cost3:
                st.markdown("**İşçilik & Montaj**")
                iscilik_dakika_maliyet = st.number_input("EUR / Dakika:", min_value=0.00, format="%.4f", step=0.05, key="iscilik_eur_widget", on_change=update_iscilik_from_eur)
                iscilik_try_val = st.number_input("TL / Dakika:", min_value=0.00, format="%.2f", step=1.0, key="iscilik_try_widget", on_change=update_iscilik_from_try)
                
            st.markdown("##### 📈 Kar, İskonto & KDV")
            col_m1, col_m2, col_m3 = st.columns(3)
            with col_m1:
                sabit_gider_payi = st.number_input("Sabit Gider Payı (%):", min_value=0, max_value=100, value=15, step=1)
            with col_m2:
                kar_marji = st.number_input("Hedef Kar Marjı (%):", min_value=0, max_value=1000, value=25, step=1)
            with col_m3:
                iskonto_orani = st.number_input("İskonto Oranı (%):", min_value=0, max_value=100, value=10, step=1)
                
            kdv_orani = st.selectbox("KDV Oranı (%):", [0, 10, 20], index=2)

        with tab_tech:
            st.subheader("📐 Teknik Görsel ve Detay Eki (İsteğe Bağlı)")
            st.info("Bu alanları doldurursanız teklif PDF'inize otomatik olarak resimli ve ölçülü 2. sayfa eklenecektir.")
            
            t_kapasite = st.text_input("Kapasite (kg):", value="450", key="t_kapasite")
            t_hiz = st.text_input("Hız (m/s):", value="YOK", key="t_hiz")
            t_durak = st.text_input("Durak Adedi:", value="0", key="t_durak")
            t_giris = st.text_input("Giriş Sayısı:", value="TEK GİRİŞ", key="t_giris")
            t_aski = st.text_input("Askı Tipi:", value="1/2", key="t_aski")
            t_kuyu = st.text_input("Kuyu Tipi:", value="BETON", key="t_kuyu")
            t_ray = st.text_input("Ana Ray Ölçüsü:", value="YOK", key="t_ray")
            t_ray_arasi = st.text_input("Ana Ray Arası Mesafesi:", value="HİDROLİK L KARKAS ARKADA", key="t_ray_arasi")
            
            st.markdown("---")
            t_model = st.text_input("Kabin Modeli:", value="ONY 2232", key="t_model")
            t_kaplama = st.text_input("Kabin Kaplaması:", value="304 SATİNE PASL", key="t_kaplama")
            t_doseme = st.text_input("Döşeme Tipi:", value="DİKEY", key="t_doseme")
            t_aksesuar = st.text_input("Aksesuar Kaplaması:", value="304 SATİNE PASL", key="t_aksesuar")
            t_kapi_giris = st.text_input("Kapı Giriş Kaplaması:", value="304 SATİNE PASL", key="t_kapi_giris")
            t_tavan = st.text_input("Tavan Modeli:", value="T-189", key="t_tavan")
            t_taban = st.text_input("Taban Modeli:", value="ANTİBAKTERİYEL+SUNTA", key="t_taban")
            t_ayna = st.text_input("Ayna Yeri ve Ölçüsü:", value="YERDEN 30 CM SÜPER AYNA PASL (DAR OLSUN)", key="t_ayna")
            
            st.markdown("---")
            st.subheader("🖼️ Görsel Yüklemeleri & Alt Ölçüler")
            t_file_taban = st.file_uploader("Taban Resmi:", type=["png", "jpg", "jpeg"], key="t_up_taban")
            t_dim_taban = st.text_input("Taban Ölçü Bilgisi:", value="Antibakteriyel Sunta", key="t_in_dim_taban")
            
            t_file_kabin = st.file_uploader("Kabin Resmi:", type=["png", "jpg", "jpeg"], key="t_up_kabin")
            t_dim_kabin = st.text_input("Kabin Ölçü Bilgisi (Genişlik x Derinlik):", value="150 X 85 cm", key="t_in_dim_kabin")
            
            t_file_tavan = st.file_uploader("Tavan Resmi:", type=["png", "jpg", "jpeg"], key="t_up_tavan")
            t_dim_tavan = st.text_input("Tavan Ölçü Bilgisi:", value="T-189 Model", key="t_in_dim_tavan")
            
            t_file_kuyu = st.file_uploader("Kuyu/Özel Çizim Resmi:", type=["png", "jpg", "jpeg"], key="t_up_kuyu")
            t_dim_kuyu = st.text_input("Kuyu Ölçü Bilgisi (Kuyu Genişlik x Derinlik):", value="170 X 124 cm", key="t_in_dim_kuyu")
            
            t_not = st.text_area("Özel Açıklama / Notlar:", value="HİDROLİK ASANSÖR SADECE KABİN KOVASI YAPILACAKTIR. 150 CM GENİŞLİK 85 CM DERİNLİK OLACAKTIR.", key="t_not")

    with col_w2:
        st.subheader("📊 Maliyet ve Teklif Analizi")
        
        brut_agirlik = net_agirlik * (1 + (fire_orani / 100))
        hammadde_maliyeti_eur = brut_agirlik * birim_fiyat_eur_kg
        
        lazer_maliyeti_eur = lazer_suresi * lazer_dakika_maliyet
        bukum_maliyeti_eur = bukum_suresi * bukum_dakika_maliyet
        iscilik_maliyeti_eur = iscilik_suresi * iscilik_dakika_maliyet
        
        uretim_ara_toplam_eur = hammadde_maliyeti_eur + lazer_maliyeti_eur + bukum_maliyeti_eur + iscilik_maliyeti_eur
        sabit_gider_maliyeti_eur = uretim_ara_toplam_eur * (sabit_gider_payi / 100)
        
        toplam_maliyet_eur = uretim_ara_toplam_eur + sabit_gider_maliyeti_eur
        
        liste_fiyati_eur = toplam_maliyet_eur * (1 + (kar_marji / 100))
        
        iskonto_tutari_eur = liste_fiyati_eur * (iskonto_orani / 100)
        iskontolu_fiyat_eur = liste_fiyati_eur - iskonto_tutari_eur
        
        kdv_tutari_eur = iskontolu_fiyat_eur * (kdv_orani / 100)
        genel_toplam_eur = iskontolu_fiyat_eur + kdv_tutari_eur
        
        genel_toplam_try = genel_toplam_eur * active_rate
        
        st.markdown(f"""
        <div class='quote-result-card'>
            <h3 style='margin-top:0; color:#F59E0B;'>💰 Fiyatlandırma Özeti</h3>
            <hr style='border-color: #334155;'>
            <p><b>Hammadde Maliyeti:</b> {hammadde_maliyeti_eur:.2f} EUR ({brut_agirlik:.1f} kg)</p>
            <p><b>Operasyonlar (Lazer+Büküm+İşçilik):</b> {(lazer_maliyeti_eur + bukum_maliyeti_eur + iscilik_maliyeti_eur):.2f} EUR</p>
            <p><b>Toplam Net Maliyet:</b> {toplam_maliyet_eur:.2f} EUR</p>
            <p><b>Liste Satış Fiyatı (Kâr Dahil):</b> {liste_fiyati_eur:.2f} EUR</p>
            <p><b>İskonto Tutarı (%{iskonto_orani}):</b> -{iskonto_tutari_eur:.2f} EUR</p>
            <h2 style='color:#22c55e; margin-bottom:5px;'>GENEL TOPLAM: {genel_toplam_eur:.2f} EUR</h2>
            <p style='color:#94a3b8; font-size:0.9rem;'>TL Karşılığı (Kur: {active_rate:.2f}): <b>{genel_toplam_try:,.2f} TL</b></p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # NameError Hatasını Düzeltmek İçin Kayıt ve PDF Oluşturma İşlemleri Düzgünce Kapsüllendi
        if st.button("💾 Teklifi Kaydet ve PDF Oluştur"):
            teklif_no = f"AS43-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"
            yeni_teklif = {
                "Teklif_ID": teklif_no,
                "Tarih": datetime.date.today().strftime('%Y-%m-%d'),
                "Musteri": musteri_adi,
                "Sablon": sablon,
                "Malzeme_Tipi": secilen_sac,
                "Kalinlik_mm": sac_kalinligi,
                "Net_Agirlik_kg": net_agirlik,
                "Fire_Orani": fire_orani,
                "Tutar_EUR": round(genel_toplam_eur, 2),
                "Tutar_TRY": round(genel_toplam_try, 2),
                "Durum": "Bekliyor",
                "Hazirlayan": st.session_state.get("username", "Bilinmiyor"),
                "Iletim_Durumu": "Gönderilmedi",
                "Odeme_Durumu": "Ödeme Bekleniyor"
            }
            
            df_yeni = pd.DataFrame([yeni_teklif])
            df_teklifler_updated = pd.concat([df_teklifler, df_yeni], ignore_index=True)
            df_teklifler_updated.to_csv(FILE_TEKLIFLER, index=False, encoding='utf-8-sig')
            
            # Görsel ve Detayları Geçici Olarak Kaydetme
            images_paths_tech = {}
            for k, f in [("taban", t_file_taban), ("kabin", t_file_kabin), ("tavan", t_file_tavan), ("kuyu", t_file_kuyu)]:
                if f:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                        tmp.write(f.getvalue())
                        images_paths_tech[k] = tmp.name
                else:
                    images_paths_tech[k] = None
                    
            pdf_data_tech = {
                "kapasite": t_kapasite,
                "hiz": t_hiz,
                "durak": t_durak,
                "giris_sayisi": t_giris,
                "aski_tipi": t_aski,
                "kuyu_tipi": t_kuyu,
                "ana_ray": t_ray,
                "ana_ray_arasi": t_ray_arasi,
                "kabin_modeli": t_model,
                "kabin_kaplama": t_kaplama,
                "doseme_tipi": t_doseme,
                "aksesuar_kaplama": t_aksesuar,
                "kapi_giris_kaplama": t_kapi_giris,
                "tavan_modeli": t_tavan,
                "taban_modeli": t_taban,
                "ayna_detay": t_ayna,
                "dim_kabin": t_dim_kabin,
                "dim_kuyu": t_dim_kuyu,
                "not": t_not
            }
            
            pdf_bytes = generate_pdf(
                teklif_no, st.session_state["username"], musteri_adi, sablon, secilen_sac, sac_kalinligi,
                net_agirlik, fire_orani, hammadde_maliyeti_eur, lazer_suresi, lazer_maliyeti_eur,
                bukum_suresi, bukum_maliyeti_eur, iscilik_suresi, iscilik_maliyeti_eur, sabit_gider_payi,
                sabit_gider_maliyeti_eur, toplam_maliyet_eur, liste_fiyati_eur, (liste_fiyati_eur * active_rate),
                active_rate, iskonto_orani, iskonto_tutari_eur, kdv_orani, kdv_tutari_eur, genel_toplam_eur,
                detay_data=pdf_data_tech, images_paths=images_paths_tech
            )
            
            st.success(f"Teklif başarıyla kaydedildi! Teklif No: {teklif_no}")
            
            def clean_name(t):
                if not t: return ""
                t = str(t)
                replacements = {'ı': 'i', 'İ': 'I', 'ş': 's', 'Ş': 'S', 'ğ': 'g', 'Ğ': 'G', 'ü': 'u', 'Ü': 'U', 'ö': 'o', 'Ö': 'O', 'ç': 'c', 'Ç': 'C'}
                for k, v in replacements.items(): t = t.replace(k, v)
                return t

            st.download_button(
                label="📥 Resmi PDF Teklif Belgesini İndir",
                data=pdf_bytes,
                file_name=f"{teklif_no}_{clean_name(musteri_adi)}.pdf",
                mime="application/pdf",
                key=f"download_pdf_{teklif_no}"
            )

# ========================================================
# 1A. MODÜL: ASANSÖR SATIŞ & REVİZYON TEKLİFİ
# ========================================================
elif secilen_modul == "💼 Asansör Satış & Revizyon":
    st.markdown("<div class='main-title'>Asansör Satış & Revizyon Teklifi</div>", unsafe_allow_html=True)
    st.markdown("<div class='main-subtitle'>Asansör Paket Satış ve Revizyon/Modernizasyon Teklifi Hazırlama Modülü</div>", unsafe_allow_html=True)
    
    # Selection of sub-type
    sub_teklif_tipi = st.selectbox(
        "Teklif Türü Seçiniz:",
        ["🔧 Revizyon / Modernizasyon Teklifi", "📦 Komple Asansör Satış Teklifi"],
        index=0
    )
    
    if sub_teklif_tipi == "🔧 Revizyon / Modernizasyon Teklifi":
        st.subheader("📋 Revizyon Teklif Bilgileri")
        
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            bina_adi = st.text_input("Bina Adı / Adresi:", value="NEZİH APT BALIKLI MAH. SIR SOK. NO:13 KÜTAHYA/MERKEZ")
            bina_sorumlusu = st.text_input("Bina Sorumlusu / Telefon Numarası:", value="REFİK YÜCESOY")
            
            current_year_short = str(datetime.datetime.now().year)[2:]
            default_rev_no = f"AS43.26.{len(df_revizyon_teklifler)+1:02d}"
            teklif_no = st.text_input("Teklif Numarası:", value=default_rev_no)
            
            teklif_tarihi = st.text_input("Teklif Tarihi:", value=datetime.date.today().strftime('%d.%m.%Y'))
        
        with col_r2:
            rapor_no = st.text_input("Kontrol Rapor Numarası:", value="")
            rapor_tarihi = st.text_input("Kontrol Rapor Tarihi:", value="")
            seri_no = st.text_input("Asansör Seri Numarası:", value="")
            hazirlayan = st.text_input("Teklifi Hazırlayan:", value=st.session_state.get("username", "ÜNAL ULUCA").upper())
            
        st.markdown("---")
        st.subheader("🔧 Teklif Kalemleri (Dinamik Tablo)")
        st.info("💡 Tablonun en altındaki boş satıra çift tıklayarak yeni satır ekleyip yapılacak işlemleri yazabilirsiniz.")
        
        col_c1, col_c2 = st.columns([1, 2])
        with col_c1:
            base_currency = st.selectbox("Giriş Para Birimi:", ["EUR", "TL"], index=1)
        with col_c2:
            st.write(f"Aktif Euro Kuru: **{active_rate:.2f} TRY**")
            
        if "revizyon_rows" not in st.session_state:
            st.session_state["revizyon_rows"] = pd.DataFrame([
                {"Yapılacak İşlem / Açıklama": "HALAT İŞARETLEMELERİ VE EKSİKLERİ", "Kontrol Raporu Madde No": "", "Birim": "AD", "Miktar": 1.0, "Birim Fiyat": 1500.0},
                {"Yapılacak İşlem / Açıklama": "SINIR KESİCİ BAYRAK VE SWİCH GRUBU", "Kontrol Raporu Madde No": "", "Birim": "AD", "Miktar": 2.0, "Birim Fiyat": 600.0},
            ])
            
        edited_df = st.data_editor(
            st.session_state["revizyon_rows"],
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "Yapılacak İşlem / Açıklama": st.column_config.TextColumn("Yapılacak İşlem / Açıklama", width="large", required=True),
                "Kontrol Raporu Madde No": st.column_config.TextColumn("Rapor Madde No", width="medium"),
                "Birim": st.column_config.SelectboxColumn("Birim", options=["AD", "METRE", "TAKIM", "SET", "KG"], default="AD"),
                "Miktar": st.column_config.NumberColumn("Miktar", min_value=1.0, default=1.0, step=1.0),
                "Birim Fiyat": st.column_config.NumberColumn(f"Birim Fiyat ({base_currency})", min_value=0.0, default=0.0, step=10.0),
            }
        )
        
        st.session_state["revizyon_rows"] = edited_df
        
        rows_list = []
        total_tl = 0.0
        total_eur = 0.0
        
        for idx, r in edited_df.iterrows():
            desc = r.get("Yapılacak İşlem / Açıklama", "")
            if not desc or pd.isna(desc): continue
            
            qty = float(r.get("Miktar", 1.0)) if not pd.isna(r.get("Miktar")) else 1.0
            b_fiyat = float(r.get("Birim Fiyat", 0.0)) if not pd.isna(r.get("Birim Fiyat")) else 0.0
            
            if base_currency == "TL":
                line_tl = qty * b_fiyat
                line_eur = line_tl / active_rate
            else:
                line_eur = qty * b_fiyat
                line_tl = line_eur * active_rate
                
            total_tl += line_tl
            total_eur += line_eur
            
            rows_list.append({
                "Yapılacak İşlem / Açıklama": desc,
                "Kontrol Raporu Madde No": r.get("Kontrol Raporu Madde No", "") if not pd.isna(r.get("Kontrol Raporu Madde No")) else "",
                "Birim": r.get("Birim", "AD") if not pd.isna(r.get("Birim")) else "AD",
                "Miktar": qty,
                "Birim Fiyat (TL)": b_fiyat if base_currency == "TL" else b_fiyat * active_rate,
                "Toplam Fiyat (TL)": line_tl,
                "Toplam Fiyat (EUR)": line_eur
            })
            
        kdv_orani = st.number_input("KDV Oranı (%):", min_value=0, max_value=100, value=20)
        kdv_tl = total_tl * (kdv_orani / 100.0)
        grand_total_tl = total_tl + kdv_tl
        
        kdv_eur = total_eur * (kdv_orani / 100.0)
        grand_total_eur = total_eur + kdv_eur
        
        col_sub1, col_sub2 = st.columns(2)
        with col_sub1:
            odeme_sekli = st.text_input("Ödeme Şekli:", value="PEŞİN")
        with col_sub2:
            not_alani = st.text_input("Teklif Notu:", value="MAVİ ETİKET ALINACAK ŞEKİLDE FİYATLANDIRMA YAPILMIŞTIR.")
            
        st.markdown(f"""
        <div style='background: #1e293b; border-left: 8px solid #F59E0B; border-radius: 12px; padding: 1.5rem; color: #f8fafc; margin: 15px 0;'>
            <h3 style='margin-top:0; color:#F59E0B;'>📊 Hesaplanan Genel Toplamlar</h3>
            <table style='width: 100%; border-collapse: collapse;'>
                <tr style='border-bottom: 1px solid #334155;'>
                    <td style='padding: 8px 0;'><b>Toplam (KDV Hariç):</b></td>
                    <td style='text-align: right;'><b>{total_tl:,.2f} TL</b></td>
                    <td style='text-align: right; color: #94a3b8;'><i>({total_eur:,.2f} EUR)</i></td>
                </tr>
                <tr style='border-bottom: 1px solid #334155;'>
                    <td style='padding: 8px 0;'><b>KDV (%{kdv_orani}):</b></td>
                    <td style='text-align: right;'>{kdv_tl:,.2f} TL</td>
                    <td style='text-align: right; color: #94a3b8;'><i>({kdv_eur:,.2f} EUR)</i></td>
                </tr>
                <tr style='background: #334155; font-size: 1.1rem;'>
                    <td style='padding: 10px; border-radius: 6px 0 0 6px;'><b>GENEL TOPLAM:</b></td>
                    <td style='text-align: right; padding: 10px;'><b>{grand_total_tl:,.2f} TL</b></td>
                    <td style='text-align: right; padding: 10px; color: #F59E0B; border-radius: 0 6px 6px 0;'><b>{grand_total_eur:,.2f} EUR</b></td>
                </tr>
            </table>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("💾 Revizyon Teklifini Kaydet & PDF Oluştur", use_container_width=True):
            if not rows_list:
                st.error("Lütfen teklif tablosuna en az bir satır ekleyin!")
            else:
                pdf_data = {
                    "bina_adi_adresi": bina_adi,
                    "bina_sorumlusu_tel": bina_sorumlusu,
                    "teklif_no": teklif_no,
                    "teklif_tarihi": teklif_tarihi,
                    "rapor_no": rapor_no,
                    "rapor_tarihi": rapor_tarihi,
                    "seri_no": seri_no,
                    "hazirlayan": hazirlayan,
                    "odeme_sekli": odeme_sekli,
                    "not": not_alani,
                    "kdv_orani": kdv_orani,
                    "kur": active_rate
                }
                
                try:
                    pdf_bytes_rev = generate_revizyon_pdf(pdf_data, rows_list)
                    
                    import json
                    satirlar_json = json.dumps(rows_list, ensure_ascii=False)
                    
                    if df_revizyon_teklifler.empty or teklif_no not in df_revizyon_teklifler["Teklif_ID"].astype(str).values:
                        yeni_rev = {
                            "Teklif_ID": teklif_no,
                            "Tarih": datetime.date.today().strftime('%Y-%m-%d'),
                            "Musteri": bina_adi.split(" ")[0] if bina_adi else "Bilinmeyen",
                            "Bina_Adi": bina_adi,
                            "Bina_Sorumlusu": bina_sorumlusu,
                            "Bina_Telefon": "",
                            "Rapor_No": rapor_no,
                            "Rapor_Tarihi": rapor_tarihi,
                            "Seri_No": seri_no,
                            "Hazirlayan": hazirlayan,
                            "Satirlar_JSON": satirlar_json,
                            "Toplam_TL": total_tl,
                            "Toplam_EUR": total_eur,
                            "KDV_TL": kdv_tl,
                            "KDV_EUR": kdv_eur,
                            "Genel_Toplam_TL": grand_total_tl,
                            "Genel_Toplam_EUR": grand_total_eur,
                            "Odeme_Sekli": odeme_sekli,
                            "Not": not_alani,
                            "KDV_Orani": kdv_orani
                        }
                        df_rev_yeni = pd.DataFrame([yeni_rev])
                        df_rev_updated = pd.concat([df_revizyon_teklifler, df_rev_yeni], ignore_index=True)
                        df_rev_updated.to_csv(FILE_REVIZYON_TEKLIFLER, index=False, encoding='utf-8-sig')
                        
                    st.success("Revizyon teklifi başarıyla kaydedildi!")
                    
                    def clean_name_sb(t):
                        if not t: return ""
                        t = str(t)
                        replacements = {'ı': 'i', 'İ': 'I', 'ş': 's', 'Ş': 'S', 'ğ': 'g', 'Ğ': 'G', 'ü': 'u', 'Ü': 'U', 'ö': 'o', 'Ö': 'O', 'ç': 'c', 'Ç': 'C'}
                        for k, v in replacements.items(): t = t.replace(k, v)
                        return t
                        
                    st.download_button(
                        label="📥 Revizyon Teklif PDF Dosyasını İndir",
                        data=pdf_bytes_rev,
                        file_name=f"Revizyon_Teklif_{teklif_no}_{clean_name_sb(bina_adi)[:20]}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                except Exception as pdf_err:
                    st.error(f"PDF dosyası oluşturulurken bir hata oluştu: {pdf_err}")
                    
    elif sub_teklif_tipi == "📦 Komple Asansör Satış Teklifi":
        st.subheader("📋 Komple Asansör Satış Sözleşmesi & Teklif Formu")
        st.info("Bu kısım asansör komple paket satış sözleşmesi metni, teknik şartlar ve taahhütlerden oluşur.")
        
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            firma_sat = st.text_input("Firma / Müşteri Adı:", value="AS 43 ASANSÖR", key="firma_sat")
            bina_adresi_sat = st.text_input("Bina Adresi:", value="AFYON/MERKEZ", key="bina_adresi_sat")
            
            current_year_short = str(datetime.datetime.now().year)[2:]
            default_proj_no = f"AS43.26.{len(df_teklifler)+1:02d}"
            teklif_no_sat = st.text_input("Teklif / Proje No:", value=default_proj_no, key="teklif_no_sat")
            
            teklif_tarihi_sat = st.text_input("Teklif Tarihi:", value=datetime.date.today().strftime('%d.%m.%Y'), key="tarih_sat")
            asansör_tipi = st.selectbox("Asansör Tipi:", ["Makine Dairesiz (MRL) Komple Paket Asansör", "Hidrolik Komple Paket Asansör", "Elektrikli Dişlili Komple Paket Asansör"], index=0)
            
        with col_s2:
            hazirlayan_sat = st.text_input("Hazırlayan Yetkili:", value=st.session_state.get("username", "Ünal Uluca").upper(), key="haz_sat")
            kapasite_sat = st.text_input("Kapasite (kg / Kişi):", value="800 KG / 10 KİŞİ", key="kapasite_sat")
            hiz_sat = st.text_input("Hız (m/s):", value="1", key="hiz_sat")
            durak_sat = st.text_input("Durak Adedi:", value="2", key="durak_sat")
            adet_sat = st.number_input("Asansör Adedi:", min_value=1, value=2, step=1)
            
        st.markdown("---")
        st.subheader("⚙️ Fiyatlandırma, Teknik Detay & Sözleşme Şartları")
        
        col_s3, col_s4 = st.columns(2)
        with col_s3:
            col_c1_sat, col_c2_sat = st.columns([1, 2])
            with col_c1_sat:
                base_currency_sat = st.selectbox("Giriş Para Birimi:", ["EUR", "TL"], index=1, key="base_cur_sat")
            with col_c2_sat:
                st.write(f"Aktif Euro Kuru: **{active_rate:.2f} TRY**")
                
            birim_fiyat_input = st.number_input(f"Birim Satış Fiyatı ({base_currency_sat} - KDV Hariç):", min_value=0.0, value=725000.0, step=5000.0)
            
            if base_currency_sat == "TL":
                birim_fiyat_tl = birim_fiyat_input
                birim_fiyat_eur = birim_fiyat_tl / active_rate
            else:
                birim_fiyat_eur = birim_fiyat_input
                birim_fiyat_tl = birim_fiyat_eur * active_rate
                
            toplam_fiyat_tl = birim_fiyat_tl * adet_sat
            toplam_fiyat_eur = birim_fiyat_eur * adet_sat
            
            kdv_orani_sat = st.number_input("KDV Oranı (%):", min_value=0, max_value=100, value=20, key="kdv_sat")
            kdv_tutar_tl = toplam_fiyat_tl * (kdv_orani_sat / 100.0)
            kdv_tutar_eur = toplam_fiyat_eur * (kdv_orani_sat / 100.0)
            
            genel_toplam_tl = toplam_fiyat_tl + kdv_tutar_tl
            genel_toplam_eur = toplam_fiyat_eur + kdv_tutar_eur
            
            odeme_sekli_sat = st.text_input("Ödeme Koşulları / Şekli:", value="1.740.000 BANKA TEMİNAT MEKTUBU İLE BİRLİKTE SÖZLEŞMEDE PEŞİN ÖDEME", key="od_sat")
            teslim_suresi_sat = st.text_input("Teslim ve Montaj Süresi:", value="Siparişin verilmesini müteakip 2 aydır.", key="teslim_sat")
            opsiyon_sat = st.text_input("Teklif Opsiyonu:", value="10 (on) gün geçerlidir.", key="op_sat")
            
        with col_s4:
            kabin_modeli_sat = st.text_input("Durak Sayısı & Kabin Modeli:", value="2 DURAK PASLANMAZ KABİN", key="cab_sat")
            raylar_sat = st.text_input("Ray Özellikleri:", value="90X75X16FREZE EDİLMİŞ (B) 70X65X9 (B) ÇELİKRAY", key="ray_sat")
            aciklama_detay = st.text_area("Teklif Satır Açıklaması:", value=f"{adet_sat} ADET MRL (DİŞLİSİZ) KOMPLE PAKET ASANSÖR. 100X100X5 KUTU PROFİL VE SAC İLE KUYU BÖLÜNMESİ, KUYU DİBİ MERDİVENİ, KAPI ALT VE ÜSTÜ 40X60X3 PROFİL İLE SAĞLAMLAŞTIRMA, AVAN PROJE ÇİZİMİ KOMPLE ASANSÖR FİYATINA DAHİLDİR.", key="acik_sat")
            
        # Display sales total breakdown
        st.markdown(f"""
        <div style='background: #1e293b; border-left: 8px solid #22c55e; border-radius: 12px; padding: 1.5rem; color: #f8fafc; margin: 15px 0;'>
            <h3 style='margin-top:0; color:#22c55e;'>💰 Paket Satış Toplamları</h3>
            <table style='width: 100%; border-collapse: collapse;'>
                <tr style='border-bottom: 1px solid #334155;'>
                    <td style='padding: 8px 0;'><b>Birim Satış Fiyatı (KDV Hariç):</b></td>
                    <td style='text-align: right;'><b>{birim_fiyat_tl:,.2f} TL</b></td>
                    <td style='text-align: right; color: #94a3b8;'><i>({birim_fiyat_eur:,.2f} EUR)</i></td>
                </tr>
                <tr style='border-bottom: 1px solid #334155;'>
                    <td style='padding: 8px 0;'><b>Toplam Satış Fiyatı (KDV Hariç):</b></td>
                    <td style='text-align: right;'><b>{toplam_fiyat_tl:,.2f} TL</b></td>
                    <td style='text-align: right; color: #94a3b8;'><i>({toplam_fiyat_eur:,.2f} EUR)</i></td>
                </tr>
                <tr style='border-bottom: 1px solid #334155;'>
                    <td style='padding: 8px 0;'><b>KDV (%{kdv_orani_sat}):</b></td>
                    <td style='text-align: right;'>{kdv_tutar_tl:,.2f} TL</td>
                    <td style='text-align: right; color: #94a3b8;'><i>({kdv_tutar_eur:,.2f} EUR)</i></td>
                </tr>
                <tr style='background: #334155; font-size: 1.1rem;'>
                    <td style='padding: 10px; border-radius: 6px 0 0 6px;'><b>GENEL TOPLAM:</b></td>
                    <td style='text-align: right; padding: 10px;'><b>{genel_total_tl:=genel_toplam_tl:,.2f} TL</b></td>
                    <td style='text-align: right; padding: 10px; color: #22c55e; border-radius: 0 6px 6px 0;'><b>{genel_total_eur:=genel_toplam_eur:,.2f} EUR</b></td>
                </tr>
            </table>
            <div style='margin-top: 10px; padding: 10px; background: #0f172a; border-radius: 6px;'>
                <b>Tutar Yazıyla (BÜYÜK HARFLE):</b><br>
                <span style='color: #F59E0B; font-weight: bold;'>{num_to_words_tr(toplam_fiyat_tl).upper()} KDV HARİÇ.</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("💾 Komple Satış Teklifi (PDF) Oluştur", use_container_width=True):
            pdf_data_sat = {
                "bina_adresi": bina_adresi_sat,
                "teklif_no": teklif_no_sat,
                "teklif_tarihi": teklif_tarihi_sat,
                "hazirlayan": hazirlayan_sat,
                "kapasite": kapasite_sat,
                "hiz": hiz_sat,
                "durak": durak_sat,
                "odeme_sekli": odeme_sekli_sat,
                "teslim_suresi": teslim_suresi_sat,
                "opsiyon": opsiyon_sat,
                "kabin_modeli": kabin_modeli_sat,
                "raylar": raylar_sat,
                "firma": firma_sat,
                "durak_sayisi": kabin_modeli_sat
            }
            
            rows_list_sat = [{
                "Aciklama": aciklama_detay,
                "Adet": adet_sat,
                "Birim_Fiyat": birim_fiyat_tl
            }]
            
            try:
                pdf_bytes_sat = generate_komple_satis_pdf(pdf_data_sat, rows_list_sat)
                
                # Save to teklifler.csv (package sales database)
                if df_teklifler.empty or teklif_no_sat not in df_teklifler["Teklif_ID"].astype(str).values:
                    yeni_teklif = {
                        "Teklif_ID": teklif_no_sat,
                        "Tarih": datetime.date.today().strftime('%Y-%m-%d'),
                        "Musteri": firma_sat,
                        "Sablon": asansör_tipi,
                        "Malzeme_Tipi": "Komple Paket",
                        "Kalinlik_mm": 0.0,
                        "Net_Agirlik_kg": 0.0,
                        "Fire_Orani": 0.0,
                        "Tutar_EUR": toplam_fiyat_eur,
                        "Tutar_TRY": toplam_fiyat_tl,
                        "Durum": "Bekliyor",
                        "Hazirlayan": hazirlayan_sat,
                        "Iletim_Durumu": "Gönderilmedi",
                        "Odeme_Durumu": "Ödeme Bekleniyor"
                    }
                    df_tek_yeni = pd.DataFrame([yeni_teklif])
                    df_tek_updated = pd.concat([df_teklifler, df_tek_yeni], ignore_index=True)
                    df_tek_updated.to_csv(FILE_TEKLIFLER, index=False, encoding='utf-8-sig')
                
                st.success("Komple Paket Asansör Satış Teklifi başarıyla oluşturuldu ve kaydedildi!")
                
                st.download_button(
                    label="📥 Komple Paket Satış Teklif PDF Dosyasını İndir",
                    data=pdf_bytes_sat,
                    file_name=f"Komple_Teklif_{teklif_no_sat}_{firma_sat}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"Sözleşme PDF'i oluşturulurken bir hata oluştu: {e}")

# ========================================================
# 1B. MODÜL: ASANSÖR İMALAT TEKLİF FORMU
# ========================================================
elif secilen_modul == "🛗 Kabin Üretim İş Emri":
    st.markdown("<div class='main-title'>Kabin Üretim İş Emri Formu</div>", unsafe_allow_html=True)
    st.markdown("<div class='main-subtitle'>Üretim Detayları, Ölçüler ve Kabin İş Emri Hazırlama Modülü</div>", unsafe_allow_html=True)
    
    col_e1, col_e2 = st.columns(2)
    
    with col_e1:
        st.subheader("📋 Genel ve Kabin Özellikleri")
        firma = st.text_input("Firma / Müşteri Adı:", value="AS 43 ASANSÖR")
        default_siparis_no = get_next_siparis_no(df_is_emirleri)
        siparis_no = st.text_input("Sipariş No:", value=default_siparis_no)
        teklif_no_form = st.text_input("Teklif / Form Referans No:", value="2025/42")
        
        st.markdown("---")
        kapasite = st.text_input("Kapasite (kg):", value="450")
        hiz = st.text_input("Hız (m/s):", value="YOK")
        durak = st.text_input("Durak Adedi:", value="0")
        giris_sayisi = st.text_input("Giriş Sayısı (örn: TEK GİRİŞ):", value="TEK GİRİŞ")
        kabin_modeli = st.text_input("Kabin Modeli:", value="ONY 2232")
        kabin_kaplama = st.text_input("Kabin Kaplaması:", value="304 SATİNE PASL")
        doseme_tipi = st.text_input("Döşeme Tipi:", value="DİKEY")
        aksesuar_kaplama = st.text_input("Aksesuar Kaplaması:", value="304 SATİNE PASL")
        kapi_giris_kaplama = st.text_input("Kapı Giriş Kaplaması:", value="304 SATİNE PASL")
        tavan_modeli = st.text_input("Tavan Modeli:", value="T-189")
        taban_modeli = st.text_input("Taban Modeli:", value="ANTİBAKTERİYEL+SUNTA")
        aski_tipi = st.text_input("Askı Tipi:", value="1/2")
        kuyu_tipi = st.text_input("Kuyu Tipi:", value="BETON")
        ayna_detay = st.text_input("Ayna Yeri ve Ölçüsü:", value="YERDEN 30 CM SÜPER AYNA PASL (DAR OLSUN)")
        sabitleme_kit = st.text_input("Kabin Sabitleme Kiti:", value="YOK")
        asiri_yuk = st.text_input("Aşırı Yük Sistemi:", value="YOK")
        ana_ray = st.text_input("Ana Ray Ölçüsü:", value="YOK")
        ana_ray_arasi = st.text_input("Ana Ray Arası Mesafesi:", value="HİDROLİK L KARKAS ARKADA")
        
        st.markdown("---")
        st.subheader("⚙️ Ağırlık Şasesi ve Motor")
        agirlik_sasesi = st.text_input("Ağırlık Şasesi:", value="YOK")
        agirlik_ray_arasi = st.text_input("Ağırlık Ray Arası (cm):", value="YOK")
        agirlik_adet = st.text_input("Ağırlık Adet:", value="YOK")
        agirlik_ray_olcu = st.text_input("Ağırlık Ray Ölçüsü:", value="YOK")
        makine_sasesi = st.text_input("Makine Şasesi:", value="YOK")
        motor_marka = st.text_input("Motor Marka:", value="YOK")
        kasnak_olculeri = st.text_input("Kasnak Ölçüleri:", value="YOK")
        seperator = st.text_input("Seperatör (K. Ağırlık):", value="YOK")
        
    with col_e2:
        st.subheader("🚪 Kapı, Kumanda ve Diğer Bilgiler")
        kapi_gen_yuk = st.text_input("Kapı Genişlik x Yükseklik:", value="150 X 210")
        kabin_kapi_adedi = st.text_input("Kabin Kapı Adedi (örn: TEK GİRİŞ):", value="TEK GİRİŞ")
        kapi_model = st.text_input("Kapı Modeli (Kabin):", value="ÇARPMA")
        kat_kapi_adedi = st.text_input("Kat Kapı Adedi:", value="YOK")
        kapi_yon = st.text_input("Kapı Yönü:", value="ÇARPMA")
        kapi_kaplama = st.text_input("Kapı Kaplama:", value="YOK")
        kasa_kaplama = st.text_input("Kasa Kaplama:", value="YOK")
        panel_kaplama = st.text_input("Panel Kaplama:", value="YOK")
        kapi_not = st.text_input("Kapı Notu:", value="YOK")
        
        st.markdown("---")
        pano_adet = st.text_input("Pano Adet:", value="1")
        pano_guc = st.text_input("Pano Güç:", value="Standart")
        pano_kart = st.text_input("Kumanda Kartı:", value="YOK")
        pano_salt = st.text_input("Şalt Malzeme:", value="YOK")
        pano_konum = st.text_input("Konum Yeri:", value="YOK")
        pano_not = st.text_input("Pano Notu:", value="YOK")
        
        st.markdown("---")
        st.subheader("📝 İmzalar")
        musteri_temsilcisi = st.text_input("Müşteri Temsilcisi Adı Soyadı:", value=st.session_state.get("username", "Ahmet Bey"))
        imalat_muduru = st.text_input("İmalat Müdürü Adı Soyadı:", value="Mehmet Usta")
        
        genel_not = st.text_area("Özel Form Notu (Ortada Görünen):", value="HİDROLİK ASANSÖR SADECE KABİN KOVASI YAPILACAKTIR. 150 CM GENİŞLİK 85 CM DERİNLİK OLACAKTIR.")

    st.markdown("---")
    st.subheader("🖼️ Görsel Girişleri ve Alt Ölçü Bilgileri")
    
    col_img1, col_img2, col_img3, col_img4 = st.columns(4)
    with col_img1:
        st.markdown("**1. TABAN MODELİ**")
        file_taban = st.file_uploader("Taban Görseli:", type=["png", "jpg", "jpeg"], key="up_taban")
        dim_taban = st.text_input("Taban Ölçü Bilgisi:", value="Antibakteriyel Sunta", key="in_dim_taban")
    with col_img2:
        st.markdown("**2. KABİN MODELİ**")
        file_kabin = st.file_uploader("Kabin Görseli:", type=["png", "jpg", "jpeg"], key="up_kabin")
        dim_kabin = st.text_input("Kabin Ölçü Bilgisi (Genişlik x Derinlik):", value="150 X 85 cm", key="in_dim_kabin")
    with col_img3:
        st.markdown("**3. TAVAN MODELİ**")
        file_tavan = st.file_uploader("Tavan Görseli:", type=["png", "jpg", "jpeg"], key="up_tavan")
        dim_tavan = st.text_input("Tavan Ölçü Bilgisi:", value="T-189 Model", key="in_dim_tavan")
    with col_img4:
        st.markdown("**4. KUYU KESİTİ / ÖZEL ÇİZİM**")
        file_kuyu = st.file_uploader("Kuyu/Özel Görseli:", type=["png", "jpg", "jpeg"], key="up_kuyu")
        dim_kuyu = st.text_input("Kuyu Ölçü Bilgisi (Kuyu Genişlik x Derinlik):", value="170 X 124 cm", key="in_dim_kuyu")

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("💾 Kabin İş Emri (PDF) Oluştur", use_container_width=True):
        images_paths = {}
        for k, f in [("taban", file_taban), ("kabin", file_kabin), ("tavan", file_tavan), ("kuyu", file_kuyu)]:
            if f:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                    tmp.write(f.getvalue())
                    images_paths[k] = tmp.name
            else:
                images_paths[k] = None
                
        # Parse Genişlik x Derinlik or details
        kabin_gen_der = f"{dim_kabin}"
        
        pdf_data = {
            "firma": firma,
            "referans": "",
            "siparis_no": siparis_no,
            "teklif_no": teklif_no_form,
            "kapasite": kapasite,
            "hiz": hiz,
            "kabin_gen_der": kabin_gen_der,
            "seyir_detay": "0 / 0 / 0 mm",
            "durak": durak,
            "giris_sayisi": giris_sayisi,
            "aski_tipi": aski_tipi,
            "kuyu_tipi": kuyu_tipi,
            "ana_ray": ana_ray,
            "ana_ray_arasi": ana_ray_arasi,
            "kabin_modeli": kabin_modeli,
            "kabin_kaplama": kabin_kaplama,
            "doseme_tipi": doseme_tipi,
            "aksesuar_kaplama": aksesuar_kaplama,
            "kapi_giris_kaplama": kapi_giris_kaplama,
            "tavan_modeli": tavan_modeli,
            "taban_modeli": taban_modeli,
            "ayna_detay": ayna_detay,
            "sabitleme_kit": sabitleme_kit,
            "asiri_yuk": asiri_yuk,
            "not": genel_not,
            "dim_kabin": dim_kabin,
            "dim_kuyu": dim_kuyu,
            "agirlik_sasesi": agirlik_sasesi,
            "agirlik_ray_arasi": agirlik_ray_arasi,
            "agirlik_adet": agirlik_adet,
            "agirlik_ray_olcu": agirlik_ray_olcu,
            "makine_sasesi": makine_sasesi,
            "motor_marka": motor_marka,
            "kasnak_olculeri": kasnak_olculeri,
            "seperator": seperator,
            "kapi_gen_yuk": kapi_gen_yuk,
            "kabin_kapi_adedi": kabin_kapi_adedi,
            "kapi_model": kapi_model,
            "kat_kapi_adedi": kat_kapi_adedi,
            "kat_kapi_model": "",
            "kapi_yon": kapi_yon,
            "kapi_kaplama": kapi_kaplama,
            "kasa_kaplama": kasa_kaplama,
            "panel_kaplama": panel_kaplama,
            "kapi_not": kapi_not,
            "pano_adet": pano_adet,
            "pano_guc": pano_guc,
            "pano_tipi": "",
            "pano_surucu": "",
            "pano_kart": pano_kart,
            "pano_salt": pano_salt,
            "pano_konum": pano_konum,
            "pano_not": pano_not,
            "musteri_temsilcisi": musteri_temsilcisi,
            "imalat_muduru": imalat_muduru,
            "tarih_kabin": "",
            "tarih_sase": "",
            "tarih_kapilar": "",
            "tarih_pano": "",
            "desc_kabin": "",
            "desc_sase": "",
            "desc_kapilar": "",
            "desc_pano": ""
        }
        
        try:
            pdf_bytes_imalat = generate_asansor_imalat_pdf(pdf_data, images_paths)
            
            # Save to is_emirleri.csv
            try:
                # Check if this Siparis_No already exists to prevent duplicate entries on double clicks
                if df_is_emirleri.empty or siparis_no not in df_is_emirleri["Siparis_No"].astype(str).values:
                    yeni_is_emri = {
                        "Siparis_No": siparis_no,
                        "Tarih": datetime.date.today().strftime('%Y-%m-%d'),
                        "Musteri": firma,
                        "Form_Ref_No": teklif_no_form,
                        "Hazirlayan": st.session_state.get("username", "Bilinmiyor")
                    }
                    df_is_yeni = pd.DataFrame([yeni_is_emri])
                    df_is_emirleri_updated = pd.concat([df_is_emirleri, df_is_yeni], ignore_index=True)
                    df_is_emirleri_updated.to_csv(FILE_IS_EMIRLERI, index=False, encoding='utf-8-sig')
            except Exception as db_err:
                st.warning(f"İş emri veritabanına kaydedilirken bir hata oluştu: {db_err}")
                
            st.success("Kabin İş Emri başarıyla hazırlandı ve kaydedildi!")
            
            def clean_name_sb(t):
                if not t: return ""
                t = str(t)
                replacements = {'ı': 'i', 'İ': 'I', 'ş': 's', 'Ş': 'S', 'ğ': 'g', 'Ğ': 'G', 'ü': 'u', 'Ü': 'U', 'ö': 'o', 'Ö': 'O', 'ç': 'c', 'Ç': 'C'}
                for k, v in replacements.items(): t = t.replace(k, v)
                return t
                
            st.download_button(
                label="📥 Kabin İş Emri PDF Dosyasını İndir",
                data=pdf_bytes_imalat,
                file_name=f"Is_Emri_{siparis_no}_{clean_name_sb(firma)}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"PDF oluşturulurken bir hata oluştu: {e}")

# ========================================================
# 2. MODÜL: GEÇMİŞ TEKLİFLER & TAKİP
# ========================================================
elif secilen_modul == "📋 Geçmiş Teklifler & Takip":
    st.markdown("<div class='main-title'>Geçmiş Teklifler ve Durum Takibi</div>", unsafe_allow_html=True)
    st.markdown("<div class='main-subtitle'>Oluşturulan Tekliflerin Yönetimi, İletimi ve Onay Süreçleri</div>", unsafe_allow_html=True)
    
    tab_p1, tab_p2 = st.tabs(["💼 Standart ve Komple Paket Teklifleri", "🔧 Revizyon / Modernizasyon Teklifleri"])
    
    with tab_p1:
        if df_teklifler.empty:
            st.info("Henüz kaydedilmiş bir standart teklif bulunmuyor.")
        else:
            st.dataframe(df_teklifler, use_container_width=True)
            
            st.markdown("#### ⚙️ Teklif İşlemleri & Güncelleme")
            teklif_ids = df_teklifler["Teklif_ID"].astype(str).tolist()
            secilen_teklif_id = st.selectbox("İşlem Yapılacak Teklif No:", teklif_ids, key="sel_std_tek")
            
            row_sel = df_teklifler[df_teklifler["Teklif_ID"].astype(str) == str(secilen_teklif_id)].iloc[0]
            
            col_op1, col_op2, col_op3 = st.columns(3)
            with col_op1:
                yeni_durum = st.selectbox("Onay Durumu:", ["Bekliyor", "Onaylandı", "Reddedildi"], index=["Bekliyor", "Onaylandı", "Reddedildi"].index(row_sel["Durum"]) if row_sel["Durum"] in ["Bekliyor", "Onaylandı", "Reddedildi"] else 0, key="std_dur")
            with col_op2:
                yeni_iletim = st.selectbox("İletim Durumu:", ["Gönderilmedi", "E-posta ile Gönderildi", "WhatsApp ile Gönderildi"], index=0 if row_sel["Iletim_Durumu"] not in ["Gönderilmedi", "E-posta ile Gönderildi", "WhatsApp ile Gönderildi"] else ["Gönderilmedi", "E-posta ile Gönderildi", "WhatsApp ile Gönderildi"].index(row_sel["Iletim_Durumu"]), key="std_ilet")
            with col_op3:
                yeni_odeme = st.selectbox("Ödeme Durumu:", ["Ödeme Bekleniyor", "Ödeme Alındı", "Ödeme Gecikti"], index=0 if row_sel["Odeme_Durumu"] not in ["Ödeme Bekleniyor", "Ödeme Alındı", "Ödeme Gecikti"] else ["Ödeme Bekleniyor", "Ödeme Alındı", "Ödeme Gecikti"].index(row_sel["Odeme_Durumu"]), key="std_odem")
                
            col_btn1, col_btn2 = st.columns([1, 1])
            with col_btn1:
                if st.button("Durumu Güncelle", use_container_width=True, key="std_up_btn"):
                    df_teklifler.loc[df_teklifler["Teklif_ID"].astype(str) == str(secilen_teklif_id), "Durum"] = yeni_durum
                    df_teklifler.loc[df_teklifler["Teklif_ID"].astype(str) == str(secilen_teklif_id), "Iletim_Durumu"] = yeni_iletim
                    df_teklifler.loc[df_teklifler["Teklif_ID"].astype(str) == str(secilen_teklif_id), "Odeme_Durumu"] = yeni_odeme
                    df_teklifler.to_csv(FILE_TEKLIFLER, index=False, encoding='utf-8-sig')
                    st.success("Teklif durumu güncellendi!")
                    st.rerun()
            
            with col_btn2:
                st.markdown("<p style='color:#ef4444; font-weight:bold; margin-bottom: 2px; margin-top: -10px;'>⚠️ Tehlikeli Alan</p>", unsafe_allow_html=True)
                confirm_sil = st.checkbox("Seçili teklifi silmeyi onaylıyorum.", key="confirm_delete_check")
                if st.button("🗑️ Teklifi Kalıcı Olarak Sil", disabled=not confirm_sil, use_container_width=True, key="std_del_btn"):
                    df_teklifler = df_teklifler[df_teklifler["Teklif_ID"].astype(str) != str(secilen_teklif_id)]
                    df_teklifler.to_csv(FILE_TEKLIFLER, index=False, encoding='utf-8-sig')
                    st.success("Teklif başarıyla silindi!")
                    st.rerun()
                    
    with tab_p2:
        if df_revizyon_teklifler.empty:
            st.info("Henüz kaydedilmiş bir revizyon teklifi bulunmuyor.")
        else:
            st.dataframe(df_revizyon_teklifler.drop(columns=["Satirlar_JSON"], errors="ignore"), use_container_width=True)
            
            st.markdown("#### ⚙️ Revizyon Teklifi İşlemleri")
            rev_ids = df_revizyon_teklifler["Teklif_ID"].astype(str).tolist()
            secilen_rev_id = st.selectbox("İşlem Yapılacak Revizyon Teklif No:", rev_ids, key="sel_rev_tek")
            
            row_sel_rev = df_revizyon_teklifler[df_revizyon_teklifler["Teklif_ID"].astype(str) == str(secilen_rev_id)].iloc[0]
            
            col_rev_btn1, col_rev_btn2 = st.columns(2)
            with col_rev_btn1:
                try:
                    import json
                    parsed_rows = json.loads(row_sel_rev["Satirlar_JSON"])
                    
                    pdf_data_rev = {
                        "bina_adi_adresi": row_sel_rev.get("Bina_Adi", ""),
                        "bina_sorumlusu_tel": row_sel_rev.get("Bina_Sorumlusu", ""),
                        "teklif_no": row_sel_rev.get("Teklif_ID", ""),
                        "teklif_tarihi": row_sel_rev.get("Tarih", ""),
                        "rapor_no": row_sel_rev.get("Rapor_No", ""),
                        "rapor_tarihi": row_sel_rev.get("Rapor_Tarihi", ""),
                        "seri_no": row_sel_rev.get("Seri_No", ""),
                        "hazirlayan": row_sel_rev.get("Hazirlayan", ""),
                        "odeme_sekli": row_sel_rev.get("Odeme_Sekli", ""),
                        "not": row_sel_rev.get("Not", ""),
                        "kdv_orani": row_sel_rev.get("KDV_Orani", 20),
                        "kur": row_sel_rev.get("kur", active_rate)
                    }
                    
                    pdf_bytes_rev_hist = generate_revizyon_pdf(pdf_data_rev, parsed_rows)
                    
                    def clean_name_sb2(t):
                        if not t: return ""
                        t = str(t)
                        replacements = {'ı': 'i', 'İ': 'I', 'ş': 's', 'Ş': 'S', 'ğ': 'g', 'Ğ': 'G', 'ü': 'u', 'Ü': 'U', 'ö': 'o', 'Ö': 'O', 'ç': 'c', 'Ç': 'C'}
                        for k, v in replacements.items(): t = t.replace(k, v)
                        return t
                        
                    st.download_button(
                        label="📥 Seçili Revizyon PDF Belgesini İndir",
                        data=pdf_bytes_rev_hist,
                        file_name=f"Revizyon_Teklif_{secilen_rev_id}_{clean_name_sb2(row_sel_rev.get('Bina_Adi',''))[:20]}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                        key="btn_download_rev_hist"
                    )
                except Exception as json_err:
                    st.error(f"Teklif detayları yüklenirken hata oluştu: {json_err}")
            
            with col_rev_btn2:
                confirm_sil_rev = st.checkbox("Seçili revizyon teklifini silmeyi onaylıyorum.", key="confirm_delete_rev_check")
                if st.button("🗑️ Revizyon Teklifini Sil", disabled=not confirm_sil_rev, use_container_width=True, key="rev_del_btn"):
                    df_revizyon_teklifler = df_revizyon_teklifler[df_revizyon_teklifler["Teklif_ID"].astype(str) != str(secilen_rev_id)]
                    df_revizyon_teklifler.to_csv(FILE_REVIZYON_TEKLIFLER, index=False, encoding='utf-8-sig')
                    st.success("Revizyon teklifi başarıyla silindi!")
                    st.rerun()

# ========================================================
# 3. MODÜL: SİSTEM AYARLARI & SAC FİYATLARI
# ========================================================
elif secilen_modul == "⚙️ Sistem Ayarları & Sac Fiyatları":
    st.markdown("<div class='main-title'>Sistem Ayarları ve Sac Birim Fiyatları</div>", unsafe_allow_html=True)
    st.markdown("<div class='main-subtitle'>Hammadde Birim Maliyetleri ve Kur Yönetimi</div>", unsafe_allow_html=True)
    
    st.subheader("💶 Döviz Kuru Ayarları")
    st.info("Döviz kuru ve kur modu (Canlı/Manuel) ayarlarını sol menüdeki (Sidebar) küresel panel üzerinden istediğiniz an değiştirebilirsiniz.")
            
    st.markdown("---")
    st.subheader("🛠️ Sac Malzeme Birim Fiyatları (Çift Para Birimli - EUR / TL)")
    
    # Load original prices and compute TRY columns
    df_sac_temp = df_sac_fiyatlari.copy()
    df_sac_temp["Birim_Fiyat_TRY_kg"] = df_sac_temp["Birim_Fiyat_EUR_kg"] * active_rate
    
    # Intercept data editor changes in session state before rendering to synchronize EUR <-> TL in real-time
    if "sac_editor" in st.session_state:
        editor_state = st.session_state["sac_editor"]
        edited_rows = editor_state.get("edited_rows", {})
        for row_str_idx, changes in list(edited_rows.items()):
            row_idx = int(row_str_idx)
            if row_idx in df_sac_temp.index:
                if "Birim_Fiyat_EUR_kg" in changes and changes["Birim_Fiyat_EUR_kg"] is not None:
                    new_eur = float(changes["Birim_Fiyat_EUR_kg"])
                    new_try = new_eur * active_rate
                    st.session_state["sac_editor"]["edited_rows"][row_str_idx]["Birim_Fiyat_TRY_kg"] = new_try
                    df_sac_temp.loc[row_idx, "Birim_Fiyat_EUR_kg"] = new_eur
                    df_sac_temp.loc[row_idx, "Birim_Fiyat_TRY_kg"] = new_try
                elif "Birim_Fiyat_TRY_kg" in changes and changes["Birim_Fiyat_TRY_kg"] is not None:
                    new_try = float(changes["Birim_Fiyat_TRY_kg"])
                    new_eur = new_try / active_rate if active_rate > 0 else 0.0
                    st.session_state["sac_editor"]["edited_rows"][row_str_idx]["Birim_Fiyat_EUR_kg"] = new_eur
                    df_sac_temp.loc[row_idx, "Birim_Fiyat_EUR_kg"] = new_eur
                    df_sac_temp.loc[row_idx, "Birim_Fiyat_TRY_kg"] = new_try
                    
        added_rows = editor_state.get("added_rows", [])
        for i, row_data in enumerate(added_rows):
            if "Birim_Fiyat_EUR_kg" in row_data and ("Birim_Fiyat_TRY_kg" not in row_data or row_data["Birim_Fiyat_TRY_kg"] == 0.0):
                eur_val = float(row_data["Birim_Fiyat_EUR_kg"])
                st.session_state["sac_editor"]["added_rows"][i]["Birim_Fiyat_TRY_kg"] = eur_val * active_rate
            elif "Birim_Fiyat_TRY_kg" in row_data and ("Birim_Fiyat_EUR_kg" not in row_data or row_data["Birim_Fiyat_EUR_kg"] == 0.0):
                try_val = float(row_data["Birim_Fiyat_TRY_kg"])
                st.session_state["sac_editor"]["added_rows"][i]["Birim_Fiyat_EUR_kg"] = try_val / active_rate if active_rate > 0 else 0.0

    # Let user edit the temporary synchronized dataframe
    edited_sac_df = st.data_editor(
        df_sac_temp,
        column_config={
            "Malzeme_Tipi": st.column_config.TextColumn("Malzeme Tipi", width="medium"),
            "Birim_Fiyat_EUR_kg": st.column_config.NumberColumn("Birim Fiyat (EUR / kg)", format="%.4f EUR", min_value=0.0, step=0.01),
            "Birim_Fiyat_TRY_kg": st.column_config.NumberColumn("Birim Fiyat (TL / kg)", format="%.2f TL", min_value=0.0, step=0.1),
        },
        use_container_width=True,
        num_rows="dynamic",
        key="sac_editor"
    )

    if st.button("Sac Fiyatlarını Kaydet"):
        # Save only the original required columns to CSV
        final_df = edited_sac_df[["Malzeme_Tipi", "Birim_Fiyat_EUR_kg"]].copy()
        final_df.to_csv(FILE_SAC_FIYATLARI, index=False, encoding='utf-8-sig')
        st.success("Sac birim fiyatları başarıyla güncellendi!")
        st.rerun()

# ========================================================
# 4. MODÜL: STOK YÖNETİMİ
# ========================================================
elif secilen_modul == "📦 Stok Yönetimi":
    st.markdown("<div class='main-title'>Depo Envanteri ve Malzeme Takip Konsolu</div>", unsafe_allow_html=True)
    st.markdown("<div class='main-subtitle'>Depo Envanteri ve Malzeme Takip Konsolu</div>", unsafe_allow_html=True)
    
    edited_stok_df = st.data_editor(df_stok, use_container_width=True, num_rows="dynamic")
    if st.button("Stok Envanterini Güncelle"):
        edited_stok_df.to_csv(FILE_STOK, index=False, encoding='utf-8-sig')
        st.success("Stok verileri başarıyla kaydedildi!")
        st.rerun()

# ========================================================
# 5. MODÜL: FİNANS & MUHASEBE RAPORU
# ========================================================
elif secilen_modul == "📊 Finans & Muhasebe Raporu":
    st.markdown("<div class='main-title'>Finans ve Muhasebe Raporlama Konsolu</div>", unsafe_allow_html=True)
    st.markdown("<div class='main-subtitle'>Gelir, Gider, Kasa ve Nakit Akışı Yönetimi</div>", unsafe_allow_html=True)
    
    tab_fin1, tab_fin2 = st.tabs(["💸 Gider Yönetimi", "💰 Gelir Yönetimi"])
    
    with tab_fin1:
        st.subheader("Gider Ekle")
        with st.form("gider_form"):
            g_tarih = st.date_input("Gider Tarihi", datetime.date.today())
            g_kat = st.selectbox("Kategori", ["Hammadde", "Enerji", "Maaşlar", "Kira", "Bakım-Onarım", "Diğer"])
            g_tutar = st.number_input("Tutar (TL)", min_value=0.0, value=1000.0)
            g_aciklama = st.text_input("Açıklama")
            g_submit = st.form_submit_button("Gideri Kaydet")
            
            if g_submit:
                yeni_gider = pd.DataFrame([[g_tarih, g_kat, "Genel", g_tutar, g_aciklama]], columns=["Tarih", "Kategori", "Alt_Kategori", "Tutar_TL", "Açıklama"])
                df_gider_updated = pd.concat([df_gider, yeni_gider], ignore_index=True)
                df_gider_updated.to_csv(FILE_GIDERLER, index=False, encoding='utf-8-sig')
                st.success("Gider eklendi!")
                st.rerun()
                
        st.subheader("Mevcut Giderler")
        if not df_gider.empty:
            st.dataframe(df_gider, use_container_width=True)
            st.metric("Toplam Gider", f"{df_gider['Tutar_TL'].sum():,.2f} TL")
            
    with tab_fin2:
        st.subheader("Gelir Ekle")
        with st.form("gelir_form"):
            gel_tarih = st.date_input("Gelir Tarihi", datetime.date.today())
            gel_musteri = st.text_input("Müşteri")
            gel_yontem = st.selectbox("Ödeme Yöntemi", ["Nakit", "Banka Havalesi", "Çek", "Kredi Kartı"])
            gel_tutar = st.number_input("Tutar (TL)", min_value=0.0, value=5000.0)
            gel_aciklama = st.text_input("Gelir Açıklaması")
            gel_submit = st.form_submit_button("Geliri Kaydet")
            
            if gel_submit:
                yeni_gelir = pd.DataFrame([[gel_tarih, gel_musteri, gel_yontem, gel_tutar, "", gel_aciklama]], columns=["Tarih", "Müşteri", "Ödeme_Yöntemi", "Tutar_TL", "Çek_Vadesi", "Açıklama"])
                df_gelir_updated = pd.concat([df_gelir, yeni_gelir], ignore_index=True)
                df_gelir_updated.to_csv(FILE_GELIRLER, index=False, encoding='utf-8-sig')
                st.success("Gelir eklendi!")
                st.rerun()
                
        st.subheader("Mevcut Gelirler")
        if not df_gelir.empty:
            st.dataframe(df_gelir, use_container_width=True)
            st.metric("Toplam Gelir", f"{df_gelir['Tutar_TL'].sum():,.2f} TL")

# ========================================================
# 6. MODÜL: DİJİTAL KATALOG (AS 43 LAZER MERKEZİ)
# ========================================================
elif secilen_modul == "📖 Dijital Katalog (Lazer Merkezi)":
    st.markdown("<div class='main-title'>AS 43 Lazer Merkezi — Dijital Katalog</div>", unsafe_allow_html=True)
    st.markdown("<div class='main-subtitle'>Müşteri Tanıtım ve QR Katalog Önizleme Ekranı</div>", unsafe_allow_html=True)
    st.info("Müşterilerinizin giriş şifresi olmadan doğrudan açabileceği bağlantı sonuna `?katalog=lazer` ekleyerek paylaşabilirsiniz (örneğin yerel test için: `http://localhost:8501/?katalog=lazer`).")
    st.download_button(
        label="📥 Tek Dosya HTML Katalog İndir (index.html - 7/24 Yayın İçin)",
        data=build_lazer_katalog_html().encode("utf-8"),
        file_name="index.html",
        mime="text/html",
        use_container_width=True
    )
    render_lazer_katalog(fullscreen=False)

# ========================================================
# 7. MODÜL: A4 BROŞÜR & PDF KATALOG OLUŞTURUCU
# ========================================================
elif secilen_modul == "📄 Broşür & PDF Katalog":
    import streamlit.components.v1 as components
    st.markdown("<div class='main-title'>AS 43 Lazer Merkezi — A4 Broşür & PDF Katalog</div>", unsafe_allow_html=True)
    st.markdown("<div class='main-subtitle'>Tek Sayfa Dikey A4 Baskı ve WhatsApp PDF Paylaşım Ekranı</div>", unsafe_allow_html=True)

    brosur_html = build_brosur_a4_html()

    col_br1, col_br2 = st.columns([2, 1])
    with col_br1:
        st.info("Aşağıdaki önizlemenin üstündeki **'🖨️ Önizle ve PDF Olarak Yazdır / Kaydet'** butonuna tıklayın. Açılan pencerede **Hedef: PDF olarak kaydet**, **Kağıt: A4**, **Kenar Boşlukları: Yok** ve **Arka plan grafikleri: Açık** seçerek tek sayfa PDF alabilirsiniz.")
    with col_br2:
        st.download_button(
            label="📥 Tek Dosya HTML İndir (brosur.html)",
            data=brosur_html.encode("utf-8"),
            file_name="AS43_Lazer_Merkezi_A4_Brosur.html",
            mime="text/html",
            use_container_width=True
        )

    components.html(brosur_html, height=1240, scrolling=True)
