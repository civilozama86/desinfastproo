import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
from fpdf import FPDF
import hashlib
import urllib.parse

# --- CONFIGURAÇÕES DE SEGURANÇA ---
def gerar_hash(senha):
    return hashlib.sha256(str.encode(senha)).hexdigest()

# --- BANCO DE DADOS ---
def configurar_banco():
    with sqlite3.connect('desinfast.db') as conn:
        c = conn.cursor()
        c.execute('CREATE TABLE IF NOT EXISTS usuarios (username TEXT PRIMARY KEY, password TEXT)')
        c.execute('''CREATE TABLE IF NOT EXISTS visitas 
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, cliente TEXT, praga TEXT, 
                      servico TEXT, data TEXT, notas TEXT, tecnico TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS rotas 
                     (id INTEGER PRIMARY KEY AUTOINCREMENT, tecnico TEXT, cliente TEXT, endereco TEXT, status TEXT)''')
        
        c.execute('SELECT * FROM usuarios WHERE username = "admin"')
        if not c.fetchone():
            c.execute('INSERT INTO usuarios (username, password) VALUES (?, ?)', ("admin", gerar_hash("admin123")))
        conn.commit()

# --- FUNÇÕES DE APOIO ---
def gerar_pdf(dados):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(190, 10, "DESINFAST - CERTIFICADO DE DESINSETIZACAO", ln=True, align='C')
    pdf.ln(10)
    pdf.set_font("Arial", size=12)
    pdf.cell(190, 10, f"Cliente: {dados['cliente']}", ln=True)
    pdf.cell(190, 10, f"Data: {dados['data']}", ln=True)
    pdf.cell(190, 10, f"Tecnico Responsavel: {dados['tecnico']}", ln=True)
    pdf.ln(5)
    pdf.multi_cell(0, 10, f"Servico: {dados['servico']}\nPragas: {dados['praga']}\nNotas: {dados['notas']}")
    return pdf.output(dest='S') # Removido o encode para fpdf2

# --- INTERFACE ---
st.set_page_config(page_title="Desinfast Pro", page_icon="🛡️")
configurar_banco()

if 'logado' not in st.session_state:
    st.session_state.logado = False
