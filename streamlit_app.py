import streamlit as strlt
import sqlite3
import urllib.parse
import pandas as pd
from datetime import datetime

# --- CONFIGURATION & DESIGN ---
strlt.set_page_config(page_title="YUUSUF SHOP - PRO", page_icon="🛍️", layout="wide")

# Qurxinta CSS Casriga ah (Midabada iyo Qaabka)
strlt.markdown("""
    <style>
    .stApp { background-color: #f4f6f9; }
    .main-title { color: #1e3a8a; font-size: 32px; font-weight: bold; text-align: center; margin-bottom: 20px; }
    .card { background-color: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); margin-bottom: 15px; }
    div.stButton > button { background-color: #1e3a8a; color: white; border-radius: 8px; font-weight: bold; }
    div.stButton > button:hover { background-color: #1d4ed8; color: white; }
    </style>
""", unsafe_allow_html=True)

# --- DATABASE SETUP ---
def dhiso_database():
    conn = sqlite3.connect('yuusuf_shop_v4.db', check_same_thread=False)
    cursor = conn.cursor()
    
    # 1. Miiska Macaamiisha
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS macaamiisha (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            magaca TEXT NOT NULL,
            taleefanka TEXT NOT NULL,
            degmada TEXT,
            xaafada TEXT,
            sawirka BLOB
        )
    ''')
    # 2. Miiska Deymaha (Transactions)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS deymaha (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            macmiil_id INTEGER,
            lacagta REAL,
            sharaxaad TEXT,
            taariikhda TEXT,
            FOREIGN KEY(macmiil_id) REFERENCES macaamiisha(id)
        )
    ''')
    # 3. Miiska Lacag Bixinta (Payments)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bixinta (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            macmiil_id INTEGER,
            lacagta_bixiyey REAL,
            taariikhda TEXT,
            FOREIGN KEY(macmiil_id) REFERENCES macaamiisha(id)
        )
    ''')
    conn.commit()
    return conn

conn = dhiso_database()
cursor = conn.cursor()

# --- INITIALIZE SESSION STATES ---
if 'logged_in' not in strlt.session_state: strlt.session_state['logged_in'] = False
if 'owner_name' not in strlt.session_state: strlt.session_state['owner_name'] = "Yusuf Mohamed"
if 'owner_img' not in strlt.session_state: strlt.session_state['owner_img'] = None
if 'admin_email' not in strlt.session_state: strlt.session_state['admin_email'] = "yuusuf@shop.com"
if 'admin_password' not in strlt.session_state: strlt.session_state['admin_password'] = "12345"

# --- LOGIN & FORGET PASSWORD ---
if not strlt.session_state['logged_in']:
    strlt.markdown("<div class='main-title'>🛍️ YUUSUF SHOP - SYSTEM LOGIN</div>", unsafe_allow_html=True)
    t1, t2 = strlt.tabs(["Gasho App-ka", "🔑 Beddel Password / Forget"])
    with t1:
        email = strlt.text_input("Email", value=strlt.session_state['admin_email'])
        pas = strlt.text_input("Password", type="password")
        if strlt.button("LOGIN"):
            if email == strlt.session_state['admin_email'] and pas == strlt.session_state['admin_password']:
                strlt.session_state['logged_in'] = True
                strlt.rerun()
            else: strlt.error("🚫 Email ama Password khaldan!")
    with t2:
        conf_email = strlt.text_input("Giri email-ka hadda jira")
        if conf_email == strlt.session_state['admin_email']:
            n_email = strlt.text_input("Email Cusub")
            n_pass = strlt.text_input("Password Cusub", type="password")
            if strlt.button("Cusbooneysii Profile"):
                strlt.session_state['admin_email'] = n_email
                strlt.session_state['admin_password'] = n_pass
                strlt.success("✅ Password-ka iyo Email-ka waa la beddelay!")
    strlt.stop()

# --- SIDEBAR: PROFILE-KA MILKIILAHA ---
strlt.sidebar.markdown("<h2 style='text-align: center; color: #1e3a8a;'>🛍️ YUUSUF SHOP</h2>", unsafe_allow_html=True)
strlt.sidebar.markdown("---")
strlt.sidebar.subheader("👤 Profile-ka Milkiilaha")

owner_pic = strlt.sidebar.file_uploader("Soo geli Sawirkaaga", type=["jpg", "png", "jpeg"])
if owner_pic:
    strlt.session_state['owner_img'] = owner_pic.read()

if strlt.session_state['owner_img']:
    strlt.sidebar.image(strlt.session_state['owner_img'], caption=strlt.session_state['owner_name'], use_container_width=True)
else:
    strlt.sidebar.info("📷 Fadlan soo geli sawirkaaga halkan.")

strlt.session_state['owner_name'] = strlt.sidebar.text_input("Magaca Milkiilaha", value=strlt.session_state['owner_name'])

if strlt.sidebar.button("Logout (Ka Bax App-ka)"):
    strlt.session_state['logged_in'] = False
    strlt.rerun()

# --- DATA COMPUTATION ---
cursor.execute("SELECT COUNT(*) FROM macaamiisha")
total_macaamiil = cursor.fetchone()[0]

cursor.execute("SELECT SUM(lacagta) FROM deymaha")
total_deyn_qaadasho = cursor.fetchone()[0] or 0.0

cursor.execute("SELECT SUM(lacagta_bixiyey) FROM bixinta")
total_bixiyey = cursor.fetchone()[0] or 0.0

total_haraaga = total_deyn_qaadasho - total_bixiyey

# --- DASHBOARD MUUQAAL ---
strlt.markdown("<div class='main-title'>📊 Dashboard-ka Guud ee YUUSUF SHOP</div>", unsafe_allow_html=True)

c1, c2, c3, c4 = strlt.columns(4)
with c1:
    strlt.markdown(f"<div class='card'><h3 style='color: #1e3a8a; margin:0;'>👥 Macaamiisha</h3><h2>{total_macaamiil} Qof</h2></div>", unsafe_allow_html=True)
with c2:
    strlt.markdown(f"<div class='card'><h3 style='color: #dc2626; margin:0;'>🔴 Deyn Maqan (Haraa)</h3><h2>${total_haraaga:.2f}</h2></div>", unsafe_allow_html=True)
with c3:
    strlt.markdown(f"<div class='card'><h3 style='color: #16a34a; margin:0;'>🟢 Lacag la Bixiyey</h3><h2>${total_bixiyey:.2f}</h2></div>", unsafe_allow_html=True)
with c4:
    strlt.markdown(f"<div class='card'><h3 style='color: #4b5563; margin:0;'>💰 Ganacsiga Guud</h3><h2>${total_deyn_qaadasho:.2f}</h2></div>", unsafe_allow_html=True)

# Shaxda Horumarka (Visual Progress Bar)
if total_deyn_qaadasho > 0:
    boqolkiiba_bixiyey = (total_bixiyey / total_deyn_qaadasho)
    strlt.write("📈 **Boqolleyda Lacagta Soo Xarootay marka loo eego Deynta Guud:**")
    strlt.progress(boqolkiiba_bixiyey)

strlt.markdown("---")

# --- NAVIGATION TABS ---
tab_list, tab_add, tab_report = strlt.tabs(["🔍 Macaamiisha & Maareynta", "➕ Diiwaangeli Macmiil Cusub", "📋 Warbixino Excel"])

# --- TAB 1: SEARCH & TRANSACTIONS ---
with tab_list:
    strlt.subheader("🔎 Raadi Macmiilka dukaanka")
    search_query = strlt.text_input("Ku qor Magaca ama Taleefanka si aad u baarto...")
    
    if search_query:
        cursor.execute("SELECT * FROM macaamiisha WHERE magaca LIKE ? OR taleefanka LIKE ?", (f'%{search_query}%', f'%{search_query}%'))
    else:
        cursor.execute("SELECT * FROM macaamiisha")
        
    macaamiil_list = cursor.fetchall()
    
    for macmiil in macaamiil_list:
        m_id, m_name, m_tel, m_degmo, m_xaafad, m_pic = macmiil
        
        # Xisaabi xogta macmiilkan gaarka u ah
        cursor.execute("SELECT SUM(lacagta) FROM deymaha WHERE macmiil_id=?", (m_id,))
        m_deyn_guud = cursor.fetchone()[0] or 0.0
        
        cursor.execute("SELECT SUM(lacagta_bixiyey) FROM bixinta WHERE macmiil_id=?", (m_id,))
        m_bixiyey = cursor.fetchone()[0] or 0.0
        
        m_haraa = m_deyn_guud - m_bixiyey
        
        with strlt.expander(f"👤 {m_name} — (Haraaga: ${m_haraa:.2f})"):
            col_p, col_d = strlt.columns([1, 2])
            with col_p:
                if m_pic: 
                    strlt.image(m_pic, width=150)
                else: 
                    strlt.warning("📷 Sawir ma leh")
                strlt.write(f"📞 **Taleefon:** {m_tel}")
                strlt.write(f"📍 **Goobta:** {m_degmo}, {m_xaafad}")
            
            with col_d:
                strlt.write("📜 **Taariikhda Qaadashada Deymaha:**")
                cursor.execute("SELECT lacagta, sharaxaad, taariikhda FROM deymaha WHERE macmiil_id=?", (m_id,))
                deymaha_rows = cursor.fetchall()
                if deymaha_rows:
                    for d in deymaha_rows:
                        strlt.info(f"💰 ${d[0]} | {d[1]} | 🗓️ {d[2]}")
                else:
                    strlt.caption("Deyn lama qorin weel.")
                    
                strlt.write("📉 **Taariikhda Lacag Bixinta (Qaybaha uu bixiyey):**")
                cursor.execute("SELECT lacagta_bixiyey, taariikhda FROM bixinta WHERE macmiil_id=?", (m_id,))
                bixinta_rows = cursor.fetchall()
                if bixinta_rows:
                    for b in bixinta_rows:
                        strlt.success(f"💵 Bixiyey: ${b[0]} | 🗓️ {b[1]}")
                else:
                    strlt.caption("Weli wax lacag ah ma bixin.")
            
            strlt.write("---")
            # --- ACTIONS: BIXIN IYU KU DARID DEYN ---
            act1, act2 = strlt.columns(2)
            with act1:
                strlt.markdown("#### 💵 Guddoon Lacag (Deyn Bixin)")
                bixi_cadad = strlt.number_input(f"Intee bixiyey?", min_value=0.0, max_value=float(m_haraa), key=f"p_{m_id}")
                if strlt.button("Xaqiiji Lacagta", key=f"btn_p_{m_id}"):
                    if bixi_cadad > 0:
                        cursor.execute("INSERT INTO bixinta (macmiil_id, lacagta_bixiyey, taariikhda) VALUES (?, ?, ?)", 
                                       (m_id, bixi_cadad, datetime.now().strftime("%Y-%m-%d %H:%M")))
                        conn.commit()
                        strlt.success(f"✅ Waxaa la guddoomay ${bixi_cadad}!")
                        strlt.rerun()
            with act2:
                strlt.markdown("#### ➕ Ku dar Deyn Cusub")
                deyn_cusub_cadad = strlt.number_input(f"Cadadka Deynta ($)", min_value=0.0, key=f"d_{m_id}")
                deyn_desc = strlt.text_input("Alaabta/Sharaxaad", key=f"desc_{m_id}")
                if strlt.button("Kaydi Deynta", key=f"btn_d_{m_id}"):
                    if deyn_cusub_cadad > 0:
                        cursor.execute("INSERT INTO deymaha (macmiil_id, lacagta, sharaxaad, taariikhda) VALUES (?, ?, ?, ?)", 
                                       (m_id, deyn_cusub_cadad, deyn_desc, datetime.now().strftime("%Y-%m-%d %H:%M")))
                        conn.commit()
                        strlt.success("✅ Deynta cusub waa la diiwangeliyey!")
                        strlt.rerun()

# --- TAB 2: REGISTER NEW CUSTOMER ---
with tab_add:
    strlt.subheader("👤 Diiwaangeli Macmiil Cusub")
    with strlt.form("macmiil_form", clear_on_submit=True):
        f_name = strlt.text_input("Magaca oo Buuxa (Full Name)")
        f_tel = strlt.text_input("Mobile Number")
        f_degmo = strlt.text_input("Degmada")
        f_xaafad = strlt.text_input("Xaafadda")
        f_pic = strlt.file_uploader("📷 Soo geli Sawirka Macmiilka", type=["jpg", "png", "jpeg"])
        
        submit_m = strlt.form_submit_button("Diiwaangeli")
        if submit_m and f_name and f_tel:
            img_bytes = f_pic.read() if f_pic else None
            cursor.execute("INSERT INTO macaamiisha (magaca, taleefanka, degmada, xaafada, sawirka) VALUES (?, ?, ?, ?, ?)",
                           (f_name, f_tel, f_degmo, f_xaafad, img_bytes))
            conn.commit()
            strlt.success(f"🎉 Macmiilka {f_name} waa la diiwaangeliyey! Hadda waad u qori kartaa deyn.")
            strlt.rerun()

# --- TAB 3: REPORTS EXCEL ---
with tab_report:
    strlt.subheader("📥 Soo Degso Warbixinta Excel (Google Drive)")
    cursor.execute("""
        SELECT m.id, m.magaca, m.taleefanka, m.degmada, m.xaafada FROM macaamiisha m
    """)
    rep_data = cursor.fetchall()
    
    if rep_data:
        cleaned_data = []
        for r in rep_data:
            m_id_val = r[0]
            cursor.execute("SELECT SUM(lacagta) FROM deymaha WHERE macmiil_id=?", (m_id_val,))
            dg = cursor.fetchone()[0] or 0.0
            cursor.execute("SELECT SUM(lacagta_bixiyey) FROM bixinta WHERE macmiil_id=?", (m_id_val,))
            lb = cursor.fetchone()[0] or 0.0
            cleaned_data.append([r[1], r[2], f"{r[3]}, {r[4]}", dg, lb, (dg - lb)])
            
        df_rep = pd.DataFrame(cleaned_data, columns=["Magaca Macmiilka", "Taleefanka", "Goobta/Cinwaanka", "Deynta Guud ($)", "La Bixiyey ($)", "Haraaga lagu leeyahay ($)"])
        
        strlt.dataframe(df_rep, use_container_width=True)
        
        csv = df_rep.to_csv(index=False).encode('utf-8')
        strlt.download_button(
            label="📥 Download Excel/CSV Report",
            data=csv,
            file_name=f"Yuusuf_Shop_Deymaha_{datetime.now().strftime('%Y-%m-%d')}.csv",
            mime="text/csv"
        )
        strlt.caption("Fariin: Faylkan marka uu kuu soo dego waxaad si toos ah u dhigi kartaa Google Drive-kaaga.")