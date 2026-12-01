import streamlit as st
from streamlit_gsheets import GSheetsConnection
from streamlit_option_menu import option_menu
import pandas as pd
import calendar
import os
import html
import hashlib
from datetime import datetime, timedelta, timezone

# Configuração inicial
st.set_page_config(page_title="Controle Financeiro", layout="wide", page_icon="💰")

# --- CUSTOMIZAÇÃO DE CSS AVANÇADA (ESTILO FINTECH + RESPONSIVIDADE) ---
st.markdown("""
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0, user-scalable=yes">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&family=Inter:wght@400;500&display=swap');

        /* --- 1. REGRAS DE RESPONSIVIDADE E ZOOM MOBILE --- */
        html, body {
            max-width: 100%;
            overflow-x: hidden;
            touch-action: manipulation;
        }

        /* --- 2. Reset de Fundo, Margens e Fontes Globais --- */
        .stApp {
            background-color: #f8fafc !important; 
            font-family: 'Inter', sans-serif !important;
        }
        
        .block-container {
            padding-top: 2.2rem !important;
            padding-bottom: 2rem !important;
        }
        header[data-testid="stHeader"] { background-color: transparent !important; }

        @media (max-width: 768px) {
            html, body, [class*="st-"] { font-size: 14px !important; }
            .block-container {
                padding-top: 1.1rem !important;
                padding-bottom: 1.2rem !important;
            }
            h1 { font-size: 1.5rem !important; }
            h2 { font-size: 1.25rem !important; }
            h3 { font-size: 1.05rem !important; }
            
            .stDataFrame, div[data-testid="stDataFrameResizable"] {
                width: 100% !important;
                overflow-x: auto !important;
                -webkit-overflow-scrolling: touch;
            }
            
            [data-testid="stForm"] { padding: 15px !important; }
        }

        /* --- 3. Hierarquia Tipográfica --- */
        h1, h2, h3 {
            font-family: 'Poppins', sans-serif !important;
            font-weight: 600 !important;
        }
        h1 {
            text-align: center !important;
            color: #0f766e !important;
        }
        h2, h3 {
            color: #334155 !important;
        }
        
        /* --- 4. Barra Lateral (Sidebar) --- */
        [data-testid="stSidebar"] {
            display: none !important;
        }
        [data-testid="stSidebarCollapsedControl"] {
            display: none !important;
        }
        section[data-testid="stMain"] > div.block-container,
        .main .block-container {
            margin-left: auto !important;
            margin-right: auto !important;
        }
        
        /* --- 5. Estilização dos Formulários (Efeito Cartão) --- */
        [data-testid="stForm"] {
            background-color: #ffffff !important;
            border-radius: 16px !important;
            border: 1px solid #f1f5f9 !important;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05), 0 8px 10px -6px rgba(0, 0, 0, 0.01) !important;
            padding: 30px !important;
        }

        .cartao-preform-card {
            background-color: #ffffff;
            border-radius: 14px;
            border: 1px solid #e2e8f0;
            padding: 14px 18px;
            margin-bottom: 12px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.03);
        }
        .cartao-info-hint {
            font-size: 12px;
            color: #475569;
            background-color: #f0fdfa;
            border: 1px solid #ccfbf1;
            border-radius: 8px;
            padding: 8px 12px;
            margin-top: 6px;
            margin-bottom: 12px;
            text-align: center;
        }

        /* --- 6. Ajuste das caixas seletoras e Inputs --- */
        div[data-baseweb="select"] > div, 
        div[data-testid="stNumberInput"] input, 
        div[data-testid="stTextInput"] input {
            background-color: #f1f5f9 !important;
            border-radius: 8px !important;
            border: 1px solid #e2e8f0 !important;
            color: #334155 !important;
        }
        
        div[data-testid="stNumberInput"] button {
            background-color: #f1f5f9 !important;
            border: none !important;
        }

        /* --- 7. Estilização de Botões --- */
        .stButton button[kind="primary"] {
            background-color: #0f766e !important;
            color: white !important;
            border-radius: 8px !important;
            font-family: 'Poppins', sans-serif !important;
            font-weight: 500 !important;
            border: none !important;
            transition: all 0.3s ease;
        }
        .stButton button[kind="primary"]:hover {
            background-color: #115e59 !important;
            box-shadow: 0 4px 6px -1px rgba(15, 118, 110, 0.4) !important;
        }

        /* --- 7.1 Barra de Sessão / Utilitários --- */
        .session-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 999px;
            padding: 5px 12px;
            font-size: 12px;
            color: #475569;
            font-family: 'Poppins', sans-serif;
            font-weight: 500;
            box-shadow: 0 1px 2px rgba(0,0,0,0.03);
        }
        .session-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: #0f766e;
            display: inline-block;
        }

        /* --- 8. CALENDÁRIO RESPONSIVO COM ROLAGEM HORIZONTAL --- */
        .calendar-scroll-wrapper {
            width: 100%;
            overflow-x: auto;
            -webkit-overflow-scrolling: touch;
            padding-bottom: 12px;
            scrollbar-width: thin;
            scrollbar-color: #cbd5e1 #f1f5f9;
        }
        .calendar-scroll-wrapper::-webkit-scrollbar {
            height: 8px;
        }
        .calendar-scroll-wrapper::-webkit-scrollbar-track {
            background: #f1f5f9;
            border-radius: 4px;
        }
        .calendar-scroll-wrapper::-webkit-scrollbar-thumb {
            background: #cbd5e1;
            border-radius: 4px;
        }
        
        .calendar-grid {
            display: grid;
            grid-template-columns: repeat(7, minmax(135px, 1fr));
            gap: 10px;
            min-width: 945px;
        }
        
        .calendar-header {
            text-align: center;
            font-weight: 600;
            font-family: 'Poppins', sans-serif;
            color: #64748b;
            padding-bottom: 8px;
            font-size: 13px;
        }
        
        .calendar-cell {
            padding: 10px;
            border-radius: 12px;
            height: 110px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.02);
            box-sizing: border-box;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        .calendar-cell-has-mov {
            cursor: help;
        }
        .calendar-cell-has-mov:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 12px -2px rgba(15, 23, 42, 0.08);
        }
        .calendar-cell-today {
            box-shadow: 0 0 0 2px #0f766e, 0 6px 12px -2px rgba(15, 118, 110, 0.18) !important;
        }
        .calendar-cell-today-neg {
            box-shadow: 0 0 0 2px #9f1239, 0 6px 12px -2px rgba(159, 18, 57, 0.18) !important;
        }
        .calendar-today-badge {
            display: inline-block;
            background-color: #0f766e;
            color: #ffffff;
            font-size: 9px;
            font-weight: 700;
            font-family: 'Poppins', sans-serif;
            padding: 1px 5px;
            border-radius: 4px;
            margin-left: 4px;
            vertical-align: middle;
            letter-spacing: 0.4px;
        }
        .calendar-today-badge-neg {
            background-color: #9f1239;
        }
        
        .calendar-cell-empty {
            background-color: transparent;
            border: 1px dashed #cbd5e1;
        }
        
        .calendar-cell-top {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 4px;
        }
        
        .calendar-day-number {
            font-size: 14px;
            color: #475569;
            font-weight: 700;
            white-space: nowrap;
        }
        
        .calendar-movement {
            font-size: 11px;
            font-weight: 600;
            text-align: right;
        }
        
        .calendar-cell-bottom {
            text-align: right;
        }
        
        .calendar-saldo-label {
            font-size: 10px;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .calendar-saldo-valor {
            font-weight: 700;
            font-size: 13px;
            font-family: 'Inter', sans-serif;
        }

        @media (max-width: 768px) {
            .calendar-grid {
                grid-template-columns: repeat(7, 120px);
                min-width: 870px;
                gap: 8px;
            }
            .calendar-cell {
                height: 100px;
                padding: 8px;
            }
            .calendar-day-number { font-size: 13px; }
            .calendar-movement { font-size: 10px; }
            .calendar-saldo-valor { font-size: 12px; }
            .calendar-saldo-label { font-size: 9px; }
        }

        /* --- 9. Estilo para a tabela de faturas agrupadas --- */
        .fatura-card {
            background-color: #ffffff;
            border-radius: 12px;
            border: 1px solid #e2e8f0;
            padding: 16px 20px;
            margin-bottom: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.04);
        }
        .fatura-card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 6px;
            gap: 8px;
            flex-wrap: wrap;
        }
        .fatura-cartao-nome {
            font-family: 'Poppins', sans-serif;
            font-weight: 600;
            font-size: 14px;
            color: #334155;
        }
        .fatura-valor {
            font-family: 'Poppins', sans-serif;
            font-weight: 700;
            font-size: 16px;
            color: #9f1239;
        }
        .fatura-meta {
            font-size: 12px;
            color: #64748b;
        }
        .fatura-badge {
            display: inline-block;
            background-color: #fef3c7;
            color: #92400e;
            border-radius: 6px;
            padding: 2px 8px;
            font-size: 11px;
            font-weight: 600;
            margin-left: 6px;
        }

        /* --- 10. Totalizador do Relatório e Calendário --- */
        .totais-bar {
            background-color: #ffffff;
            border-radius: 12px;
            border: 1px solid #e2e8f0;
            padding: 14px 20px;
            margin-top: 8px;
            margin-bottom: 18px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.04);
            display: flex;
            gap: 0;
            flex-wrap: wrap;
        }
        .totais-item {
            flex: 1 1 130px;
            text-align: center;
            padding: 6px 12px;
            border-right: 1px solid #f1f5f9;
        }
        .totais-item:last-child {
            border-right: none;
        }
        .totais-label {
            font-size: 11px;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            font-family: 'Poppins', sans-serif;
            font-weight: 500;
            display: block;
            margin-bottom: 4px;
        }
        .totais-valor {
            font-size: 16px;
            font-weight: 700;
            font-family: 'Poppins', sans-serif;
        }
        .totais-sub {
            display: block;
            font-size: 11px;
            color: #64748b;
            margin-top: 2px;
            font-family: 'Inter', sans-serif;
            font-weight: 500;
        }
        .totais-entradas  { color: #2563eb; }
        .totais-saidas    { color: #e11d48; }
        .totais-faturas   { color: #b45309; }
        .totais-saldo-pos { color: #0f766e; }
        .totais-saldo-neg { color: #9f1239; }

        @media (max-width: 768px) {
            .totais-bar { padding: 10px 12px; gap: 0; }
            .totais-item { padding: 4px 8px; flex: 1 1 45%; }
            .totais-valor { font-size: 14px; }
            .totais-label { font-size: 10px; }
        }
    </style>
""", unsafe_allow_html=True)


# --- FUNÇÕES DE DATA/HORA (FUSO DE BRASÍLIA) ---
def agora_brasilia():
    return datetime.now(timezone(timedelta(hours=-3))).replace(tzinfo=None)


# --- TELA DE LOGIN / BLOQUEIO DE ACESSO ---
def get_last_update_info():
    try:
        mtime = os.path.getmtime(__file__)
        dt_brasilia = datetime.fromtimestamp(mtime, tz=timezone.utc).astimezone(timezone(timedelta(hours=-3)))
        return dt_brasilia.strftime("%d/%m/%Y às %H:%M")
    except Exception:
        return "indisponível"

def get_auth_token(senha):
    return hashlib.sha256(f"{senha}|fluxo_caixa_v1".encode()).hexdigest()[:32]

def password_entered():
    senha_digitada = st.session_state.get("password", "")
    
    if senha_digitada == st.secrets["senhas"]["senha_pessoal"]:
        st.session_state["password_correct"] = True
        st.session_state["url_planilha"] = st.secrets["planilhas"]["url_pessoal"]
        st.session_state["perfil_usuario"] = "Pessoal"
        st.query_params["auth"] = get_auth_token(senha_digitada)
    elif senha_digitada == st.secrets["senhas"]["senha_maqueli"]:
        st.session_state["password_correct"] = True
        st.session_state["url_planilha"] = st.secrets["planilhas"]["url_maqueli"]
        st.session_state["perfil_usuario"] = "Maqueli"
        st.query_params["auth"] = get_auth_token(senha_digitada)
    else:
        st.session_state["password_correct"] = False
        
    if "password" in st.session_state:
        del st.session_state["password"]

def logout():
    for chave in ["password_correct", "url_planilha", "perfil_usuario", "cal_periodo"]:
        if chave in st.session_state:
            del st.session_state[chave]
    st.query_params.clear()
    st.cache_data.clear()

def render_login_screen(error_message=None):
    st.markdown("<h2 style='text-align: center; color: #0f766e;'>🔒 Acesso Restrito</h2>", unsafe_allow_html=True)
    _, col_center, _ = st.columns([4, 3, 4])
    with col_center:
        st.markdown("""
            <style>
                div[data-testid="stTextInput"] {
                    max-width: 320px;
                    margin: 0 auto;
                }
            </style>
        """, unsafe_allow_html=True)
        st.text_input(
            "Digite sua senha para acessar o Fluxo de Caixa:",
            type="password",
            on_change=password_entered,
            key="password"
        )
        if error_message:
            st.error(error_message)
    
    ultima_atualizacao = get_last_update_info()
    st.markdown(
        f"""
        <div style='text-align: center; margin-top: 40px; padding: 12px;
                    font-size: 12px; color: #94a3b8; font-family: Inter, sans-serif;'>
            <span style='opacity: 0.7;'>🔄 Última atualização do código:</span><br>
            <span style='font-weight: 600; color: #64748b;'>{ultima_atualizacao}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

def check_password():
    if st.session_state.get("password_correct") is True:
        return True
    
    token_url = st.query_params.get("auth", "")
    if token_url:
        if token_url == get_auth_token(st.secrets["senhas"]["senha_pessoal"]):
            st.session_state["password_correct"] = True
            st.session_state["url_planilha"] = st.secrets["planilhas"]["url_pessoal"]
            st.session_state["perfil_usuario"] = "Pessoal"
            return True
        elif token_url == get_auth_token(st.secrets["senhas"]["senha_maqueli"]):
            st.session_state["password_correct"] = True
            st.session_state["url_planilha"] = st.secrets["planilhas"]["url_maqueli"]
            st.session_state["perfil_usuario"] = "Maqueli"
            return True

    st.markdown("<br><br><br>", unsafe_allow_html=True)
    if st.session_state.get("password_correct") is False:
        render_login_screen(error_message="😕 Senha incorreta. Tente novamente.")
    else:
        render_login_screen()
    return False

if not check_password():
    st.stop()

conn = st.connection("gsheets", type=GSheetsConnection)

# --- FUNÇÕES AUXILIARES ---
def get_data(sheet_name):
    return conn.read(spreadsheet=st.session_state["url_planilha"], worksheet=sheet_name, ttl=600)

def save_data(sheet_name, df):
    df_safe = df.copy()
    df_safe = df_safe.fillna("")
    conn.update(spreadsheet=st.session_state["url_planilha"], worksheet=sheet_name, data=df_safe)
    st.cache_data.clear()

def formatar_br(valor):
    try:
        if pd.isna(valor) or valor == "": return "0,00"
        return f"{float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return "0,00"

def parse_br_to_float(v):
    if pd.isna(v) or v == "": return 0.0
    if isinstance(v, (int, float)): return float(v)
    v = str(v).strip()
    if not v: return 0.0
    v = v.replace('.', '').replace(',', '.')
    try:
        return float(v)
    except Exception:
        return 0.0

def is_ativo(status_val):
    """Retorna True se o registro está ativo (Status == 'A')."""
    return str(status_val).strip().upper() == "A"

# --- BARRA SUPERIOR DE SESSÃO E CACHE ---
perfil_ativo = st.session_state.get("perfil_usuario", "Usuário")
col_perfil, col_spacer, col_refresh, col_logout = st.columns([3, 5, 1.3, 1])
with col_perfil:
    st.markdown(
        f'<div class="session-pill"><span class="session-dot"></span>Perfil: <strong>{html.escape(perfil_ativo)}</strong></div>',
        unsafe_allow_html=True
    )
with col_refresh:
    if st.button("🔄 Atualizar", use_container_width=True, help="Recarrega os dados diretamente da planilha"):
        st.cache_data.clear()
        st.toast("Dados atualizados da planilha!", icon="🔄")
        st.rerun()
with col_logout:
    if st.button("🚪 Sair", use_container_width=True, help="Encerra a sessão atual"):
        logout()
        st.rerun()

# --- MENU DE NAVEGAÇÃO HORIZONTAL ---
menu = option_menu(
    menu_title=None,
    options=["Calendário", "Lançamentos", "Relatório", "Cartões", "Recorrentes", "Cadastros"],
    icons=["calendar3", "bank", "file-earmark-text", "credit-card", "arrow-repeat", "gear"],
    orientation="horizontal",
    default_index=0,
    styles={
        "container": {
            "padding": "6px 4px",
            "background-color": "#ffffff",
            "border-radius": "12px",
            "border": "1px solid #f1f5f9",
            "box-shadow": "0 4px 6px -1px rgba(0, 0, 0, 0.04)",
            "margin-bottom": "16px",
            "max-width": "100%",
        },
        "nav": {
            "flex-wrap": "nowrap",
            "overflow-x": "auto",
            "overflow-y": "hidden",
            "scrollbar-width": "none",
            "-ms-overflow-style": "none",
            "padding-bottom": "0",
        },
        "nav-item": {
            "flex": "0 0 auto",
        },
        "icon": {
            "font-size": "16px",
        },
        "nav-link": {
            "font-size": "13px",
            "font-family": "Poppins, sans-serif",
            "font-weight": "500",
            "color": "#475569",
            "text-align": "center",
            "margin": "0 2px",
            "padding": "8px 14px",
            "border-radius": "8px",
            "white-space": "nowrap",
            "--hover-color": "#f1f5f9",
        },
        "nav-link-selected": {
            "background-color": "#0f766e",
            "color": "#ffffff",
            "font-weight": "500",
        },
    },
)

NOMES_MESES_PT = [
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
]

# --- TELA 1: CALENDÁRIO ---
# O calendário considera SOMENTE registros com Status == "A" para o saldo acumulado
if menu == "Calendário":
    st.title("💸 Fluxo de Caixa")
    
    hoje_dt = agora_brasilia()
    hoje_date = hoje_dt.date()
    mes_atual = hoje_dt.month
    ano_atual = hoje_dt.year
    
    periodos = []
    for offset in range(-12, 25):  
        m = mes_atual + offset
        a = ano_atual + (m - 1) // 12
        m = ((m - 1) % 12) + 1
        if 2020 <= a <= 2030:
            periodos.append((m, a))
    
    periodos = list(dict.fromkeys(periodos))
    
    if "cal_periodo" not in st.session_state or st.session_state["cal_periodo"] not in periodos:
        st.session_state["cal_periodo"] = (mes_atual, ano_atual) if (mes_atual, ano_atual) in periodos else periodos[0]
    
    idx_atual = periodos.index(st.session_state["cal_periodo"])

    def _ir_mes_anterior():
        idx = periodos.index(st.session_state["cal_periodo"])
        if idx > 0:
            st.session_state["cal_periodo"] = periodos[idx - 1]

    def _ir_proximo_mes():
        idx = periodos.index(st.session_state["cal_periodo"])
        if idx < len(periodos) - 1:
            st.session_state["cal_periodo"] = periodos[idx + 1]

    _, col_prev, col_periodo, col_next, _ = st.columns([2.6, 0.7, 2.4, 0.7, 2.6])
    with col_prev:
        st.button("◀", key="cal_btn_prev", on_click=_ir_mes_anterior, disabled=(idx_atual <= 0), use_container_width=True, help="Mês anterior")
    with col_periodo:
        periodo_sel = st.selectbox(
            "Período",
            options=periodos,
            key="cal_periodo",
            format_func=lambda p: f"{NOMES_MESES_PT[p[0]-1]}/{p[1]}",
            label_visibility="collapsed"
        )
    with col_next:
        st.button("▶", key="cal_btn_next", on_click=_ir_proximo_mes, disabled=(idx_atual >= len(periodos) - 1), use_container_width=True, help="Próximo mês")
    
    mes_sel, ano_sel = periodo_sel

    df_fluxo = get_data("Fluxo_Caixa")
    df_config = get_data("Cadastros")
    
    saldo_inicial = 0.0
    if not df_config.empty and "Saldo_Inicial" in df_config.columns:
        if pd.notna(df_config["Saldo_Inicial"].iloc[0]) and str(df_config["Saldo_Inicial"].iloc[0]).strip() != "":
            saldo_inicial = float(df_config["Saldo_Inicial"].iloc[0])
    
    if not df_fluxo.empty and "Data_Efetivacao" in df_fluxo.columns:
        df_fluxo['Data_Efetivacao'] = pd.to_datetime(df_fluxo['Data_Efetivacao'])
        df_fluxo = df_fluxo.sort_values('Data_Efetivacao')

        if "Status" not in df_fluxo.columns:
            df_fluxo["Status"] = "A"
        df_fluxo["Status"] = df_fluxo["Status"].fillna("A").replace("", "A")

        # Saldo acumulado considera somente registros ativos
        df_fluxo_ativo = df_fluxo[df_fluxo["Status"].str.strip().str.upper() == "A"].copy()
        df_fluxo_ativo['Valor_Num'] = pd.to_numeric(df_fluxo_ativo['Valor'], errors='coerce').fillna(0.0)
        df_fluxo_ativo['Saldo_Acumulado'] = saldo_inicial + df_fluxo_ativo['Valor_Num'].cumsum()

        # --- RESUMO MENSAL ACIMA DO CALENDÁRIO ---
        ultimo_dia_mes = calendar.monthrange(ano_sel, mes_sel)[1]
        inicio_mes = datetime(ano_sel, mes_sel, 1)
        fim_mes = datetime(ano_sel, mes_sel, ultimo_dia_mes)

        df_mes_ativo = df_fluxo_ativo[
            (df_fluxo_ativo['Data_Efetivacao'] >= inicio_mes) &
            (df_fluxo_ativo['Data_Efetivacao'] <= fim_mes)
        ]
        entradas_mes = df_mes_ativo.loc[df_mes_ativo['Valor_Num'] > 0, 'Valor_Num'].sum()
        saidas_mes = df_mes_ativo.loc[df_mes_ativo['Valor_Num'] < 0, 'Valor_Num'].sum()

        saldos_diarios = []
        for dia_num in range(1, ultimo_dia_mes + 1):
            d_ref = datetime(ano_sel, mes_sel, dia_num)
            idx_s = df_fluxo_ativo[df_fluxo_ativo['Data_Efetivacao'] <= d_ref]['Saldo_Acumulado'].last_valid_index()
            v_s = float(df_fluxo_ativo.loc[idx_s, 'Saldo_Acumulado']) if idx_s is not None else saldo_inicial
            saldos_diarios.append((dia_num, v_s))

        saldo_final_mes = saldos_diarios[-1][1] if saldos_diarios else saldo_inicial
        dia_menor_saldo, menor_saldo_mes = min(saldos_diarios, key=lambda x: x[1]) if saldos_diarios else (1, saldo_inicial)

        cls_saldo_fim = "totais-saldo-pos" if saldo_final_mes >= 0 else "totais-saldo-neg"
        cls_menor_saldo = "totais-saldo-pos" if menor_saldo_mes >= 0 else "totais-saldo-neg"

        resumo_mes_html = f"""
        <div class="totais-bar">
            <div class="totais-item">
                <span class="totais-label">⬆️ Entradas ({NOMES_MESES_PT[mes_sel-1][:3]}/{ano_sel})</span>
                <span class="totais-valor totais-entradas">R$ {formatar_br(entradas_mes)}</span>
            </div>
            <div class="totais-item">
                <span class="totais-label">⬇️ Saídas ({NOMES_MESES_PT[mes_sel-1][:3]}/{ano_sel})</span>
                <span class="totais-valor totais-saidas">R$ {formatar_br(abs(saidas_mes))}</span>
            </div>
            <div class="totais-item">
                <span class="totais-label">💰 Saldo Final do Mês</span>
                <span class="totais-valor {cls_saldo_fim}">R$ {formatar_br(saldo_final_mes)}</span>
            </div>
            <div class="totais-item">
                <span class="totais-label">📉 Menor Saldo do Mês</span>
                <span class="totais-valor {cls_menor_saldo}">R$ {formatar_br(menor_saldo_mes)}</span>
                <span class="totais-sub">no dia {dia_menor_saldo:02d}/{mes_sel:02d}</span>
            </div>
        </div>
        """
        st.markdown(resumo_mes_html, unsafe_allow_html=True)

        # --- GRADE DO CALENDÁRIO ---
        calendar.setfirstweekday(calendar.SUNDAY)
        cal = calendar.monthcalendar(ano_sel, mes_sel)
        dias_semana = ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"]
        
        html_parts = ['<div class="calendar-scroll-wrapper"><div class="calendar-grid">']
        
        for dia_nome in dias_semana:
            html_parts.append(f'<div class="calendar-header">{dia_nome}</div>')
        
        for semana in cal:
            for dia in semana:
                if dia == 0:
                    html_parts.append('<div class="calendar-cell calendar-cell-empty"></div>')
                else:
                    data_dia = datetime(ano_sel, mes_sel, dia)
                    eh_hoje = (data_dia.date() == hoje_date)
                    
                    saldo_dia_idx = df_fluxo_ativo[df_fluxo_ativo['Data_Efetivacao'] <= data_dia]['Saldo_Acumulado'].last_valid_index()
                    valor_saldo = float(df_fluxo_ativo.loc[saldo_dia_idx, 'Saldo_Acumulado']) if saldo_dia_idx is not None else saldo_inicial
                    
                    df_mov_dia = df_fluxo_ativo[df_fluxo_ativo['Data_Efetivacao'] == data_dia]
                    movimento_dia = float(df_mov_dia['Valor_Num'].sum()) if not df_mov_dia.empty else 0.0
                    
                    cor_texto = "#9f1239" if valor_saldo < 0 else "#0f766e"
                    bg_cor = "#fff1f2" if valor_saldo < 0 else "#f0fdfa"
                    borda = "#fecdd3" if valor_saldo < 0 else "#ccfbf1"
                    
                    if movimento_dia > 0:
                        cor_mov = "#2563eb"
                        sinal_mov = "+"
                    elif movimento_dia < 0:
                        cor_mov = "#e11d48"
                        sinal_mov = ""
                    else:
                        cor_mov = "#94a3b8"
                        sinal_mov = ""
                        
                    texto_movimento = f"{sinal_mov}R$ {formatar_br(movimento_dia)}" if movimento_dia != 0 else "-"

                    # Tooltip com detalhamento dos lançamentos do dia
                    tooltip_attr = ""
                    extra_classes = []
                    if not df_mov_dia.empty:
                        extra_classes.append("calendar-cell-has-mov")
                        linhas_tip = [f"Lançamentos em {dia:02d}/{mes_sel:02d}/{ano_sel}:"]
                        for _, mov in df_mov_dia.iterrows():
                            desc_m = str(mov.get("Descricao", "")).strip() or "Sem descrição"
                            cat_m = str(mov.get("Categoria", "")).strip()
                            val_m = float(mov["Valor_Num"])
                            sinal_m = "+" if val_m > 0 else ""
                            cat_str = f" [{cat_m}]" if cat_m else ""
                            linhas_tip.append(f"• {desc_m}{cat_str}: {sinal_m}R$ {formatar_br(val_m)}")
                        tooltip_escaped = "&#10;".join(html.escape(l, quote=True) for l in linhas_tip)
                        tooltip_attr = f' title="{tooltip_escaped}"'

                    badge_hoje_html = ""
                    if eh_hoje:
                        extra_classes.append("calendar-cell-today-neg" if valor_saldo < 0 else "calendar-cell-today")
                        cls_badge = "calendar-today-badge calendar-today-badge-neg" if valor_saldo < 0 else "calendar-today-badge"
                        badge_hoje_html = f'<span class="{cls_badge}">HOJE</span>'

                    cell_class_str = " ".join(["calendar-cell"] + extra_classes)
                    
                    html_parts.append(
                        f'<div class="{cell_class_str}"{tooltip_attr} style="background-color:{bg_cor}; border:1px solid {borda};">'
                            f'<div class="calendar-cell-top">'
                                f'<span class="calendar-day-number">{dia}{badge_hoje_html}</span>'
                                f'<span class="calendar-movement" style="color:{cor_mov};">{texto_movimento}</span>'
                            f'</div>'
                            f'<div class="calendar-cell-bottom">'
                                f'<span class="calendar-saldo-label">Saldo</span><br>'
                                f'<span class="calendar-saldo-valor" style="color:{cor_texto};">R$ {formatar_br(valor_saldo)}</span>'
                            f'</div>'
                        f'</div>'
                    )
        
        html_parts.append('</div></div>')
        st.markdown("".join(html_parts), unsafe_allow_html=True)
        
        st.markdown(
            "<p style='text-align:center; font-size:11px; color:#94a3b8; margin-top:8px;'>"
            "💡 Passe o mouse sobre dias com movimento para ver os detalhes • No celular, deslize horizontalmente para ver a semana completa"
            "</p>",
            unsafe_allow_html=True
        )
    else:
        st.info("Nenhum lançamento encontrado para calcular o fluxo de caixa.")

# --- TELA 2: LANÇAMENTOS ---
elif menu == "Lançamentos":
    st.title("🏦 Movimento Bancário")
    
    df_cadastros = get_data("Cadastros")
    colunas_reais = {c.lower(): c for c in df_cadastros.columns}
    
    if "categoria" in colunas_reais:
        nome_coluna_correto = colunas_reais["categoria"]
        categorias = df_cadastros[nome_coluna_correto].dropna().unique().tolist()
        categorias = [c for c in categorias if str(c).strip() != ""]
    else:
        categorias = []

    if not categorias:
        st.warning("⚠️ Nenhuma categoria encontrada na planilha.")
    else:
        _, col_form, _ = st.columns([2, 6, 2])
        
        with col_form:
            with st.form("novo_lancamento", clear_on_submit=True):
                st.markdown("<h3 style='text-align:center; color:#334155; font-family:Poppins; margin-bottom:20px; font-size:20px;'>Novo Registro</h3>", unsafe_allow_html=True)
                
                c1, c2 = st.columns(2)
                data = c1.date_input("Data", agora_brasilia().date(), format="DD/MM/YYYY")
                tipo = c1.selectbox("Tipo", ["Saída", "Entrada"])
                
                valor = c2.number_input("Valor (R$)", min_value=0.01, step=10.0, value=None, format="%.2f")
                
                cat = c2.selectbox("Categoria", categorias, index=None, placeholder="🔍 Digite para buscar...")
                
                desc = st.text_input("Descrição")
                
                st.markdown("<br>", unsafe_allow_html=True)
                if st.form_submit_button("Salvar Registro", type="primary", use_container_width=True):
                    if valor is None or cat is None:
                        st.error("Por favor, preencha o Valor e a Categoria.")
                    else:
                        valor_final = -valor if tipo == "Saída" else valor
                        novo = pd.DataFrame([{
                            "ID": agora_brasilia().strftime("%Y%m%d%H%M%S"),
                            "Data_Ocorrencia": data.strftime("%Y-%m-%d"),
                            "Data_Efetivacao": data.strftime("%Y-%m-%d"),
                            "Tipo": tipo,
                            "Categoria": cat,
                            "Descricao": desc,
                            "Valor": valor_final,
                            "Status": "A",
                            "Origem": "Movimento Banco",
                            "Cartao": ""                
                        }])
                        df_atual = get_data("Fluxo_Caixa")
                        if df_atual.empty or len(df_atual.columns) == 0:
                            df_atualizado = novo
                        else:
                            df_atualizado = pd.concat([df_atual, novo], ignore_index=True)
                        save_data("Fluxo_Caixa", df_atualizado)
                        st.toast("✅ Lançamento registrado com sucesso!", icon="💸")
                        st.success("Lançado com sucesso!")

# --- TELA 3: RELATÓRIO (EXTRATO / EDIÇÃO) ---
elif menu == "Relatório":
    st.title("📝 Relatório e Edição")
    st.write("Filtre as informações, visualize os totais, analise por categoria e edite ou exclua lançamentos.")

    df_fluxo = get_data("Fluxo_Caixa")
    df_cadastros_rel = get_data("Cadastros")
    colunas_cad_rel = {c.lower(): c for c in df_cadastros_rel.columns}
    categorias_cadastro = []
    if "categoria" in colunas_cad_rel:
        categorias_cadastro = [
            str(c).strip() for c in df_cadastros_rel[colunas_cad_rel["categoria"]].dropna().unique().tolist()
            if str(c).strip() != ""
        ]

    if df_fluxo.empty or len(df_fluxo.columns) == 0:
        st.info("Nenhum lançamento encontrado no fluxo de caixa.")
    else:
        if "Status" not in df_fluxo.columns:
            df_fluxo["Status"] = "A"
        df_fluxo["Status"] = df_fluxo["Status"].fillna("A").replace("", "A")

        df_fluxo["Excluir"] = False

        if "Data_Efetivacao" in df_fluxo.columns:
            df_fluxo["Data_Efetivacao"] = pd.to_datetime(df_fluxo["Data_Efetivacao"]).dt.date
        if "Data_Ocorrencia" in df_fluxo.columns:
            df_fluxo["Data_Ocorrencia"] = pd.to_datetime(df_fluxo["Data_Ocorrencia"]).dt.date

        df_fluxo["Competencia"] = pd.to_datetime(df_fluxo["Data_Efetivacao"]).dt.strftime('%m/%Y')

        hoje_br = agora_brasilia()
        hoje_date = hoje_br.date()
        competencia_atual = hoje_br.strftime('%m/%Y')

        opcoes_comp = df_fluxo["Competencia"].dropna().unique().tolist()
        opcoes_comp = [c for c in opcoes_comp if str(c).strip() != ""]

        _hoje_dt = datetime.strptime(competencia_atual, '%m/%Y')
        _futuros = sorted(
            [c for c in opcoes_comp if datetime.strptime(c, '%m/%Y') >= _hoje_dt],
            key=lambda x: datetime.strptime(x, '%m/%Y')
        )
        _passados = sorted(
            [c for c in opcoes_comp if datetime.strptime(c, '%m/%Y') < _hoje_dt],
            key=lambda x: datetime.strptime(x, '%m/%Y'),
            reverse=True
        )
        opcoes_comp = _futuros + _passados

        default_comp = [competencia_atual] if competencia_atual in opcoes_comp else []

        opcoes_cat = df_fluxo["Categoria"].dropna().unique().tolist() if "Categoria" in df_fluxo.columns else []
        opcoes_cat = [c for c in opcoes_cat if str(c).strip() != ""]
        opcoes_cat_editor = sorted(list(dict.fromkeys(categorias_cadastro + [str(c).strip() for c in opcoes_cat])))

        opcoes_origem = df_fluxo["Origem"].dropna().unique().tolist() if "Origem" in df_fluxo.columns else []
        opcoes_origem = [c for c in opcoes_origem if str(c).strip() != ""]

        opcoes_cartao = df_fluxo["Cartao"].dropna().unique().tolist() if "Cartao" in df_fluxo.columns else []
        opcoes_cartao = [c for c in opcoes_cartao if str(c).strip() != ""]

        # Montar rótulo dinâmico do expander baseado no estado atual dos filtros
        resumo_tags = []
        _st_comp = st.session_state.get("rel_filtro_comp", default_comp)
        if _st_comp:
            resumo_tags.append(", ".join(_st_comp[:2]) + (f" (+{len(_st_comp)-2})" if len(_st_comp) > 2 else ""))
        _st_cat = st.session_state.get("rel_filtro_cat", [])
        if _st_cat:
            resumo_tags.append(f"{len(_st_cat)} cat.")
        _st_origem = st.session_state.get("rel_filtro_origem", [])
        if _st_origem:
            resumo_tags.append(", ".join(_st_origem[:2]))
        _st_cartao = st.session_state.get("rel_filtro_cartao", [])
        if _st_cartao:
            resumo_tags.append(", ".join(_st_cartao[:2]))
        _st_ativo = st.session_state.get("rel_filtro_ativo", [])
        if len(_st_ativo) == 1:
            resumo_tags.append(_st_ativo[0])
        _st_busca = st.session_state.get("rel_filtro_busca", "").strip()
        if _st_busca:
            resumo_tags.append(f'"{_st_busca}"')
        if st.session_state.get("rel_agrupar_faturas", False):
            resumo_tags.append("Faturas agrupadas")

        label_expander = "🔍 Filtros" + (f" • {' · '.join(resumo_tags)}" if resumo_tags else "")

        with st.expander(label_expander, expanded=False):
            f_col1, f_col2 = st.columns(2)
            filtro_comp = f_col1.multiselect(
                "Competência",
                opcoes_comp,
                default=default_comp,
                placeholder="Selecione...",
                key="rel_filtro_comp"
            )
            filtro_cat = f_col2.multiselect(
                "Categoria",
                opcoes_cat,
                placeholder="Selecione...",
                key="rel_filtro_cat"
            )
            f_col3, f_col4 = st.columns(2)
            filtro_origem = f_col3.multiselect(
                "Origem",
                opcoes_origem,
                placeholder="Selecione...",
                key="rel_filtro_origem"
            )
            filtro_cartao = f_col4.multiselect(
                "Cartão",
                opcoes_cartao,
                placeholder="Selecione...",
                key="rel_filtro_cartao"
            )
            f_col5, f_col6 = st.columns(2)
            filtro_ativo = f_col5.multiselect(
                "Status Ativo",
                options=["✅ Ativo", "⛔ Inativo"],
                default=[],
                placeholder="Todos (ativos e inativos)...",
                key="rel_filtro_ativo"
            )
            filtro_busca = f_col6.text_input(
                "Buscar na descrição",
                placeholder="Ex: aluguel, mercado, uber...",
                key="rel_filtro_busca"
            )

            st.markdown("<hr style='margin: 12px 0; border-color: #f1f5f9;'>", unsafe_allow_html=True)
            agrupar_faturas = st.checkbox(
                "💳 Agrupar faturas de cartão por vencimento",
                value=False,
                key="rel_agrupar_faturas",
                help=(
                    "Quando marcado, os lançamentos de Cartão de Crédito são removidos da tabela principal "
                    "e exibidos em uma tabela separada abaixo, agrupados por cartão e data de vencimento "
                    "(uma linha por fatura, somente leitura)."
                )
            )

        df_filtrado = df_fluxo.copy()
        
        if filtro_comp:
            df_filtrado = df_filtrado[df_filtrado["Competencia"].isin(filtro_comp)]
        if filtro_cat:
            df_filtrado = df_filtrado[df_filtrado["Categoria"].isin(filtro_cat)]
        if filtro_origem:
            df_filtrado = df_filtrado[df_filtrado["Origem"].isin(filtro_origem)]
        if filtro_cartao:
            df_filtrado = df_filtrado[df_filtrado["Cartao"].isin(filtro_cartao)]
        if filtro_busca and filtro_busca.strip():
            termo = filtro_busca.strip()
            df_filtrado = df_filtrado[
                df_filtrado["Descricao"].fillna("").astype(str).str.contains(termo, case=False, regex=False)
            ]

        if filtro_ativo:
            mostrar_ativos   = "✅ Ativo"   in filtro_ativo
            mostrar_inativos = "⛔ Inativo" in filtro_ativo
            mask_ativo   = df_filtrado["Status"].str.strip().str.upper() == "A"
            mask_inativo = df_filtrado["Status"].str.strip().str.upper() != "A"
            if mostrar_ativos and not mostrar_inativos:
                df_filtrado = df_filtrado[mask_ativo]
            elif mostrar_inativos and not mostrar_ativos:
                df_filtrado = df_filtrado[mask_inativo]

        # Cópia completa filtrada (antes da separação de cartões) para resumo por categoria e exportação
        df_filtrado_completo = df_filtrado.copy()

        # Separar linhas de cartão se a flag estiver ativa
        if agrupar_faturas and "Origem" in df_filtrado.columns:
            mask_cartao = df_filtrado["Origem"] == "Cartão de Crédito"
            df_cartao_linhas = df_filtrado[mask_cartao].copy()
            df_filtrado = df_filtrado[~mask_cartao].copy()
        else:
            df_cartao_linhas = pd.DataFrame()

        df_filtrado = df_filtrado.drop(columns=["Competencia"], errors="ignore")
        if not df_filtrado.empty:
            df_filtrado = df_filtrado.sort_values(by="Data_Efetivacao", ascending=True).reset_index(drop=True)
            df_filtrado.index = range(1, len(df_filtrado) + 1)

        # --- TOTALIZADOR NO TOPO (consistente com faturas agrupadas + contagem transparente de inativos) ---
        if not df_filtrado.empty and "Valor" in df_filtrado.columns:
            mask_ativos_tab = df_filtrado["Status"].str.strip().str.upper() == "A"
            valores_num_tab = pd.to_numeric(df_filtrado.loc[mask_ativos_tab, "Valor"], errors="coerce").fillna(0.0)
            total_entradas = float(valores_num_tab[valores_num_tab > 0].sum())
            total_saidas   = float(valores_num_tab[valores_num_tab < 0].sum())
            qtd_ativos_tab = int(mask_ativos_tab.sum())
            qtd_inativos_tab = int((~mask_ativos_tab).sum())
        else:
            total_entradas = 0.0
            total_saidas   = 0.0
            qtd_ativos_tab = 0
            qtd_inativos_tab = 0

        if agrupar_faturas and not df_cartao_linhas.empty and "Valor" in df_cartao_linhas.columns:
            mask_ativos_card = df_cartao_linhas["Status"].str.strip().str.upper() == "A"
            valores_num_card = pd.to_numeric(df_cartao_linhas.loc[mask_ativos_card, "Valor"], errors="coerce").fillna(0.0)
            total_faturas_ativas = float(valores_num_card.sum())
            qtd_ativos_card = int(mask_ativos_card.sum())
            qtd_inativos_card = int((~mask_ativos_card).sum())
        else:
            total_faturas_ativas = 0.0
            qtd_ativos_card = 0
            qtd_inativos_card = 0

        saldo_periodo = total_entradas + total_saidas + (total_faturas_ativas if agrupar_faturas else 0.0)
        cor_saldo_class = "totais-saldo-pos" if saldo_periodo >= 0 else "totais-saldo-neg"
        sinal_saldo = "+" if saldo_periodo > 0 else ""

        total_ativos_geral = qtd_ativos_tab + qtd_ativos_card
        total_inativos_geral = qtd_inativos_tab + qtd_inativos_card
        sub_inativos_html = (
            f'<span class="totais-sub">({total_inativos_geral} inativo{"s" if total_inativos_geral != 1 else ""})</span>'
            if total_inativos_geral > 0 else ""
        )

        label_saidas = "⬇️ Saídas (sem cartão)" if agrupar_faturas else "⬇️ Saídas"
        bloco_faturas_html = ""
        if agrupar_faturas:
            sinal_fat = "+" if total_faturas_ativas > 0 else ""
            bloco_faturas_html = f"""
            <div class="totais-item">
                <span class="totais-label">💳 Faturas Cartão</span>
                <span class="totais-valor totais-faturas">{sinal_fat}R$ {formatar_br(abs(total_faturas_ativas))}</span>
                <span class="totais-sub">{qtd_ativos_card} item{"s" if qtd_ativos_card != 1 else ""} ativo{"s" if qtd_ativos_card != 1 else ""}</span>
            </div>
            """

        totais_html = f"""
        <div class="totais-bar">
            <div class="totais-item">
                <span class="totais-label">⬆️ Entradas</span>
                <span class="totais-valor totais-entradas">R$ {formatar_br(total_entradas)}</span>
            </div>
            <div class="totais-item">
                <span class="totais-label">{label_saidas}</span>
                <span class="totais-valor totais-saidas">R$ {formatar_br(abs(total_saidas))}</span>
            </div>
            {bloco_faturas_html}
            <div class="totais-item">
                <span class="totais-label">💰 Saldo do Período</span>
                <span class="totais-valor {cor_saldo_class}">{sinal_saldo}R$ {formatar_br(saldo_periodo)}</span>
            </div>
            <div class="totais-item">
                <span class="totais-label">📄 Registros</span>
                <span class="totais-valor" style="color:#475569;">{total_ativos_geral} ativo{"s" if total_ativos_geral != 1 else ""}</span>
                {sub_inativos_html}
            </div>
        </div>
        """
        st.markdown(totais_html, unsafe_allow_html=True)

        # --- RESUMO POR CATEGORIA E GRÁFICO ---
        if not df_filtrado_completo.empty and "Categoria" in df_filtrado_completo.columns:
            df_cat_base = df_filtrado_completo[
                df_filtrado_completo["Status"].str.strip().str.upper() == "A"
            ].copy()
            df_cat_base["Valor_Num"] = pd.to_numeric(df_cat_base["Valor"], errors="coerce").fillna(0.0)

            with st.expander("📊 Resumo por Categoria (registros ativos)", expanded=False):
                if df_cat_base.empty:
                    st.info("Não há registros ativos nos filtros aplicados para agrupar por categoria.")
                else:
                    tipo_analise = st.radio(
                        "Tipo de movimento",
                        options=["Saídas", "Entradas"],
                        horizontal=True,
                        label_visibility="collapsed",
                        key="rel_tipo_analise_cat"
                    )
                    if tipo_analise == "Saídas":
                        df_cat_sel = df_cat_base[df_cat_base["Valor_Num"] < 0].copy()
                        df_cat_sel["Valor_Abs"] = df_cat_sel["Valor_Num"].abs()
                    else:
                        df_cat_sel = df_cat_base[df_cat_base["Valor_Num"] > 0].copy()
                        df_cat_sel["Valor_Abs"] = df_cat_sel["Valor_Num"]

                    if df_cat_sel.empty:
                        st.info(f"Nenhum registro ativo de {tipo_analise.lower()} encontrado neste filtro.")
                    else:
                        df_cat_sel["Categoria"] = df_cat_sel["Categoria"].fillna("Sem Categoria").replace("", "Sem Categoria")
                        df_resumo_cat = (
                            df_cat_sel.groupby("Categoria", as_index=False)
                            .agg(Qtd=("Valor_Abs", "size"), Total=("Valor_Abs", "sum"))
                            .sort_values("Total", ascending=False)
                            .reset_index(drop=True)
                        )
                        soma_total_cat = df_resumo_cat["Total"].sum()
                        df_resumo_cat["% do Total"] = (df_resumo_cat["Total"] / soma_total_cat * 100).round(1) if soma_total_cat > 0 else 0.0

                        c_tab_cat, c_graf_cat = st.columns([5, 5])
                        with c_tab_cat:
                            df_resumo_exib = df_resumo_cat.copy()
                            df_resumo_exib["Total (R$)"] = df_resumo_exib["Total"].apply(formatar_br)
                            df_resumo_exib["% do Total"] = df_resumo_exib["% do Total"].apply(lambda x: f"{x:.1f}%".replace(".", ","))
                            st.dataframe(
                                df_resumo_exib[["Categoria", "Qtd", "Total (R$)", "% do Total"]],
                                use_container_width=True,
                                hide_index=True
                            )
                        with c_graf_cat:
                            chart_data = df_resumo_cat.set_index("Categoria")[["Total"]]
                            try:
                                st.bar_chart(chart_data, horizontal=True, color="#0f766e" if tipo_analise == "Entradas" else "#e11d48")
                            except TypeError:
                                st.bar_chart(chart_data)

        # --- CABEÇALHO RESULTADOS + EXPORTAÇÃO CSV ---
        col_res_titulo, col_res_export = st.columns([7, 2.5])
        with col_res_titulo:
            st.subheader("📋 Resultados")
        with col_res_export:
            if not df_filtrado_completo.empty:
                df_export = df_filtrado_completo.drop(columns=["Excluir", "Competencia"], errors="ignore").copy()
                df_export = df_export.sort_values(by="Data_Efetivacao", ascending=True)
                csv_bytes = df_export.to_csv(index=False, sep=";").encode("utf-8-sig")
                st.download_button(
                    label="⬇️ Exportar CSV",
                    data=csv_bytes,
                    file_name=f"extrato_financeiro_{hoje_br.strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )

        if df_filtrado.empty:
            st.info("Nenhum lançamento encontrado para os filtros aplicados.")
        else:
            df_filtrado["Ativo"] = df_filtrado["Status"].str.strip().str.upper() == "A"
            df_filtrado["Valor"] = df_filtrado["Valor"].apply(formatar_br)

            colunas_ocultas = ["ID", "Status"]
            colunas_acao = ["Ativo", "Excluir"]
            colunas_base = [
                c for c in df_filtrado.columns.tolist()
                if c not in colunas_acao and c not in colunas_ocultas
            ]
            if "Valor" in colunas_base:
                idx_valor = colunas_base.index("Valor")
                colunas_ordenadas = (
                    colunas_base[:idx_valor + 1]
                    + ["Ativo", "Excluir"]
                    + colunas_base[idx_valor + 1:]
                    + colunas_ocultas
                )
            else:
                colunas_ordenadas = colunas_base + ["Ativo", "Excluir"] + colunas_ocultas

            df_filtrado = df_filtrado[colunas_ordenadas]

            col_config = {
                "ID": None,
                "Status": None,
                "Ativo": st.column_config.CheckboxColumn(
                    "Ativo",
                    help="Desmarque para inativar o registro (ele não entrará nos totais nem no saldo).",
                    default=True,
                    width="small"
                ),
                "Excluir": st.column_config.CheckboxColumn("Excluir", default=False, width="small"),
                "Data_Ocorrencia": st.column_config.DateColumn("Data Ocorrência", format="DD/MM/YYYY"),
                "Data_Efetivacao": st.column_config.DateColumn("Data Efetivação", format="DD/MM/YYYY"),
                "Tipo": st.column_config.SelectboxColumn("Tipo", options=["Saída", "Entrada"], required=True),
                "Categoria": st.column_config.SelectboxColumn("Categoria", options=opcoes_cat_editor, required=True),
                "Valor": st.column_config.TextColumn("Valor (R$)")
            }

            _filtro_key = hashlib.md5(
                f"{filtro_comp}|{filtro_cat}|{filtro_origem}|{filtro_cartao}|{filtro_ativo}|{filtro_busca}|{agrupar_faturas}".encode()
            ).hexdigest()[:12]

            df_editado = st.data_editor(
                df_filtrado,
                column_config=col_config,
                use_container_width=True,
                num_rows="fixed",
                key=f"editor_fluxo_{_filtro_key}"
            )

            if st.button("Salvar Alterações", type="primary"):
                df_editado["Status"] = df_editado["Ativo"].apply(lambda v: "A" if v else "I")
                df_editado = df_editado.drop(columns=["Ativo"])

                df_editado["Valor"] = df_editado["Valor"].apply(parse_br_to_float)
                df_editado["Excluir"] = df_editado["Excluir"].fillna(False)

                ids_excluir = df_editado[df_editado["Excluir"] == True]["ID"].tolist()
                df_atualizar = df_editado[df_editado["Excluir"] == False].drop(columns=["Excluir"])

                df_atualizar["Data_Ocorrencia"] = pd.to_datetime(df_atualizar["Data_Ocorrencia"]).dt.strftime('%Y-%m-%d')
                df_atualizar["Data_Efetivacao"] = pd.to_datetime(df_atualizar["Data_Efetivacao"]).dt.strftime('%Y-%m-%d')

                df_fluxo_final = df_fluxo.copy().drop(columns=["Excluir", "Competencia"], errors='ignore')
                df_fluxo_final["Data_Ocorrencia"] = pd.to_datetime(df_fluxo_final["Data_Ocorrencia"]).dt.strftime('%Y-%m-%d')
                df_fluxo_final["Data_Efetivacao"] = pd.to_datetime(df_fluxo_final["Data_Efetivacao"]).dt.strftime('%Y-%m-%d')

                df_fluxo_final = df_fluxo_final[~df_fluxo_final["ID"].isin(ids_excluir)]

                df_fluxo_final = df_fluxo_final.set_index("ID")
                df_atualizar = df_atualizar.set_index("ID")
                df_fluxo_final.update(df_atualizar)

                df_fluxo_final = df_fluxo_final.reset_index()
                save_data("Fluxo_Caixa", df_fluxo_final)

                st.success("Extrato atualizado com sucesso!")
                st.rerun()

        # --- TABELA DE FATURAS AGRUPADAS ---
        if agrupar_faturas and not df_cartao_linhas.empty:
            st.markdown("<br>", unsafe_allow_html=True)
            st.subheader("💳 Faturas de Cartão (Agrupadas)")
            st.caption("Lançamentos de cartão de crédito agrupados por cartão e vencimento. Somente leitura — para editar, desmarque a opção de agrupamento.")

            df_cartao_linhas["Valor_Num"] = pd.to_numeric(df_cartao_linhas["Valor"], errors="coerce").fillna(0.0)
            df_cartao_linhas["Competencia_Fatura"] = pd.to_datetime(df_cartao_linhas["Data_Efetivacao"]).dt.strftime('%m/%Y')
            df_cartao_linhas["_is_ativo"] = df_cartao_linhas["Status"].str.strip().str.upper() == "A"
            df_cartao_linhas["_valor_ativo"] = df_cartao_linhas["Valor_Num"].where(df_cartao_linhas["_is_ativo"], 0.0)
            df_cartao_linhas["_is_inativo"] = (~df_cartao_linhas["_is_ativo"]).astype(int)

            df_faturas = (
                df_cartao_linhas
                .groupby(["Cartao", "Data_Efetivacao", "Competencia_Fatura"], as_index=False)
                .agg(
                    Qtd_Parcelas=("Valor_Num", "size"),
                    Total_Fatura=("_valor_ativo", "sum"),
                    Qtd_Inativos=("_is_inativo", "sum"),
                )
                .sort_values(["Cartao", "Data_Efetivacao"])
                .reset_index(drop=True)
            )

            html_faturas = []
            for _, row in df_faturas.iterrows():
                cartao_nome = html.escape(str(row["Cartao"])) if pd.notna(row["Cartao"]) else "—"
                data_venc = pd.to_datetime(row["Data_Efetivacao"])
                data_venc_date = data_venc.date()
                data_venc_str = data_venc.strftime("%d/%m/%Y")
                competencia = str(row["Competencia_Fatura"])
                qtd = int(row["Qtd_Parcelas"])
                qtd_inativos = int(row["Qtd_Inativos"])
                total = float(row["Total_Fatura"])
                total_str = f"R$ {formatar_br(abs(total))}"
                cor_total = "#9f1239" if total < 0 else "#0f766e"

                # Badge fiel à data de vencimento
                if data_venc_date > hoje_date:
                    badge_html = '<span class="fatura-badge" style="background-color:#fef3c7;color:#92400e;">A vencer</span>'
                elif data_venc_date == hoje_date:
                    badge_html = '<span class="fatura-badge" style="background-color:#dbeafe;color:#1d4ed8;">Vence hoje</span>'
                else:
                    badge_html = '<span class="fatura-badge" style="background-color:#dcfce7;color:#166534;">Efetivada</span>'

                badge_inativo = (
                    f'<span class="fatura-badge" style="background-color:#fee2e2;color:#991b1b;">⛔ {qtd_inativos} inativo{"s" if qtd_inativos != 1 else ""}</span>'
                    if qtd_inativos > 0 else ''
                )

                html_faturas.append(f"""
                <div class="fatura-card">
                    <div class="fatura-card-header">
                        <span class="fatura-cartao-nome">💳 {cartao_nome} {badge_html}{badge_inativo}</span>
                        <span class="fatura-valor" style="color:{cor_total};">{total_str}</span>
                    </div>
                    <div class="fatura-meta">
                        📅 Vencimento: <strong>{data_venc_str}</strong>
                        &nbsp;&nbsp;|&nbsp;&nbsp;
                        🗓️ Competência: <strong>{competencia}</strong>
                        &nbsp;&nbsp;|&nbsp;&nbsp;
                        📦 {qtd} lançamento{"s" if qtd != 1 else ""}
                    </div>
                </div>
                """)

            st.markdown("".join(html_faturas), unsafe_allow_html=True)

            with st.expander("🧾 Ver detalhamento dos lançamentos", expanded=False):
                df_cartao_detalhe = df_cartao_linhas.copy()
                df_cartao_detalhe = df_cartao_detalhe.sort_values(
                    ["Cartao", "Data_Efetivacao", "Data_Ocorrencia"]
                ).reset_index(drop=True)
                df_cartao_detalhe.index = range(1, len(df_cartao_detalhe) + 1)

                df_cartao_detalhe["Valor_Num"] = df_cartao_detalhe["Valor_Num"].apply(
                    lambda v: formatar_br(abs(v))
                )
                df_cartao_detalhe["Ativo"] = df_cartao_detalhe["Status"].str.strip().str.upper() == "A"

                colunas_detalhe = []
                renomear = {}
                for col, nome in [
                    ("Data_Ocorrencia", "Data Compra"),
                    ("Data_Efetivacao", "Vencimento"),
                    ("Cartao", "Cartão"),
                    ("Categoria", "Categoria"),
                    ("Descricao", "Descrição"),
                    ("Valor_Num", "Valor (R$)"),
                    ("Ativo", "Ativo"),
                ]:
                    if col in df_cartao_detalhe.columns:
                        colunas_detalhe.append(col)
                        renomear[col] = nome

                df_cartao_exib = df_cartao_detalhe[colunas_detalhe].rename(columns=renomear)

                col_config_det = {}
                if "Data Compra" in df_cartao_exib.columns:
                    col_config_det["Data Compra"] = st.column_config.DateColumn("Data Compra", format="DD/MM/YYYY")
                if "Vencimento" in df_cartao_exib.columns:
                    col_config_det["Vencimento"] = st.column_config.DateColumn("Vencimento", format="DD/MM/YYYY")
                if "Ativo" in df_cartao_exib.columns:
                    col_config_det["Ativo"] = st.column_config.CheckboxColumn("Ativo", width="small")

                st.dataframe(
                    df_cartao_exib,
                    use_container_width=True,
                    column_config=col_config_det,
                )

        elif agrupar_faturas and df_cartao_linhas.empty:
            st.markdown("<br>", unsafe_allow_html=True)
            st.info("💳 Nenhum lançamento de Cartão de Crédito encontrado nos filtros aplicados.")

# --- TELA 4: CARTÕES DE CRÉDITO ---
elif menu == "Cartões":
    st.title("💳 Faturas de Cartão")
    
    df_cadastros = get_data("Cadastros")
    colunas_reais = {c.lower(): c for c in df_cadastros.columns}
    
    if "cartao" in colunas_reais and "categoria" in colunas_reais:
        cartoes = df_cadastros[colunas_reais["cartao"]].dropna().unique().tolist()
        cartoes = [c for c in cartoes if str(c).strip() != ""]
        categorias = df_cadastros[colunas_reais["categoria"]].dropna().unique().tolist()
        categorias = [c for c in categorias if str(c).strip() != ""]
    else:
        cartoes = []
        categorias = []

    if not cartoes or not categorias:
        st.warning("⚠️ Cadastre pelo menos um Cartão e uma Categoria na aba 'Cadastros' antes de lançar compras.")
    else:
        _, col_form, _ = st.columns([2, 6, 2])
        
        with col_form:
            # Campos reativos fora do st.form para recalcular 1ª parcela em tempo real
            colA, colB = st.columns(2)
            data_compra = colA.date_input("Data da Compra", agora_brasilia().date(), format="DD/MM/YYYY", key="cartao_data_compra")
            cartao_sel = colB.selectbox("Cartão", cartoes, key="cartao_selecionado")

            cartao_info = df_cadastros[df_cadastros[colunas_reais["cartao"]] == cartao_sel]
            col_melhor_dia = colunas_reais.get("melhor_dia_compra", "melhor_dia_compra")
            col_vencimento = colunas_reais.get("vencimento_cartao", "vencimento_cartao")
            
            try:
                melhor_dia = int(float(cartao_info[col_melhor_dia].iloc[0]))
            except Exception:
                melhor_dia = 15 
            try:
                dia_vencimento_sug = int(float(cartao_info[col_vencimento].iloc[0]))
            except Exception:
                dia_vencimento_sug = 10 
            
            d = data_compra.day
            m = data_compra.month
            y = data_compra.year
            
            offset = 1 if (melhor_dia < dia_vencimento_sug and d >= melhor_dia) else (2 if d >= melhor_dia else 1)
            sug_m, sug_y = m + offset, y
            while sug_m > 12:
                sug_m -= 12
                sug_y += 1

            st.markdown(
                f"""
                <div class="cartao-info-hint">
                    📅 Melhor dia: <strong>dia {melhor_dia}</strong> &nbsp;•&nbsp;
                    Vencimento: <strong>dia {dia_vencimento_sug}</strong> &nbsp;•&nbsp;
                    1ª parcela sugerida: <strong>{NOMES_MESES_PT[sug_m-1]}/{sug_y}</strong>
                </div>
                """,
                unsafe_allow_html=True
            )

            with st.form("form_cartao", clear_on_submit=True):
                st.markdown("<h3 style='text-align:center; color:#334155; font-family:Poppins; margin-bottom:20px; font-size:20px;'>Nova Compra no Crédito</h3>", unsafe_allow_html=True)
                
                c1, c2 = st.columns(2)
                cat_sel = c1.selectbox("Categoria", categorias, index=None, placeholder="🔍 Digite para buscar...")
                desc = c2.text_input("Descrição da Compra (Opcional)")
                
                c3, c4 = st.columns(2)
                valor_total = c3.number_input("Valor Total (R$)", min_value=0.01, step=50.0, value=None, format="%.2f")
                parcelas = c4.number_input("Qtd. Parcelas", min_value=1, max_value=72, value=1, step=1)
                
                sug_key = f"{cartao_sel}_{data_compra.isoformat()}"
                c5, c6 = st.columns(2)
                mes_comp = c5.selectbox("Mês da 1ª Parcela", list(range(1, 13)), index=sug_m-1, key=f"cartao_mes_{sug_key}")
                ano_comp = c6.number_input("Ano da 1ª Parcela", min_value=2020, max_value=2030, value=sug_y, key=f"cartao_ano_{sug_key}")
                
                st.markdown("<br>", unsafe_allow_html=True)
                submit = st.form_submit_button("Lançar Fatura", type="primary", use_container_width=True)
                
                if submit:
                    if valor_total is None or cat_sel is None:
                        st.error("Por favor, preencha o Valor Total e a Categoria.")
                    else:
                        valor_parcela_base = round(valor_total / parcelas, 2)
                        diferenca_centavos = round(valor_total - (valor_parcela_base * parcelas), 2)
                        
                        novos_lancamentos = []
                        base_id = agora_brasilia().strftime("%Y%m%d%H%M%S")
                        for i in range(parcelas):
                            valor_desta_parcela = valor_parcela_base + diferenca_centavos if i == 0 else valor_parcela_base
                            mes_fatura = mes_comp + i
                            ano_fatura = ano_comp + (mes_fatura - 1) // 12
                            mes_fatura = (mes_fatura - 1) % 12 + 1
                            
                            ultimo_dia_mes = calendar.monthrange(ano_fatura, mes_fatura)[1]
                            data_vencimento = datetime(ano_fatura, mes_fatura, min(dia_vencimento_sug, ultimo_dia_mes))
                            
                            texto_parc = f"(Parc. {i+1}/{parcelas})" if parcelas > 1 else ""
                            desc_final = f"{desc} {texto_parc} - {cartao_sel}".strip()
                            
                            novos_lancamentos.append({
                                "ID": base_id + f"_{i}",
                                "Data_Ocorrencia": data_compra.strftime("%Y-%m-%d"),
                                "Data_Efetivacao": data_vencimento.strftime("%Y-%m-%d"),
                                "Tipo": "Saída",
                                "Categoria": cat_sel,
                                "Descricao": desc_final,
                                "Valor": -valor_desta_parcela,
                                "Status": "A",
                                "Origem": "Cartão de Crédito",
                                "Cartao": cartao_sel         
                            })
                        
                        df_novos = pd.DataFrame(novos_lancamentos)
                        df_atual = get_data("Fluxo_Caixa")
                        df_atualizado = df_novos if df_atual.empty else pd.concat([df_atual, df_novos], ignore_index=True)
                        save_data("Fluxo_Caixa", df_atualizado)
                        st.toast("✅ Compra de cartão registrada com sucesso!", icon="💳")
                        st.success(f"Compra registrada! {parcelas} parcela(s) lançada(s) com sucesso.")

# --- TELA 5: RECORRENTES ---
elif menu == "Recorrentes":
    st.title("🔁 Custos e Receitas Fixas")

    df_cadastros = get_data("Cadastros")
    colunas_reais = {c.lower(): c for c in df_cadastros.columns}
    categorias = df_cadastros[colunas_reais["categoria"]].dropna().unique().tolist() if "categoria" in colunas_reais else []
    categorias = [c for c in categorias if str(c).strip() != ""]

    try:
        df_recorrentes = get_data("Recorrentes")
        df_fluxo = get_data("Fluxo_Caixa")
    except Exception:
        st.error("⚠️ Crie a aba 'Recorrentes'.")
        st.stop()
        
    if df_recorrentes.empty:
        df_recorrentes = pd.DataFrame(columns=["ID", "Descricao", "Categoria", "Tipo", "Valor_Base", "Dia_Vencimento"])

    _, col_center, _ = st.columns([1.5, 7, 1.5])
    
    with col_center:
        # 1. BLOCO: CADASTRAR NOVO RECORRENTE
        with st.expander("➕ Cadastrar Novo Recorrente", expanded=False):
            with st.form("form_recorrente", clear_on_submit=True):
                st.markdown("<h3 style='text-align:center; color:#334155; font-family:Poppins; margin-bottom:20px; font-size:18px;'>Nova Conta Recorrente</h3>", unsafe_allow_html=True)
                c1, c2 = st.columns(2)
                desc_rec = c1.text_input("Descrição (Ex: Aluguel)")
                
                cat_rec = c2.selectbox("Categoria", categorias, index=None, placeholder="🔍 Digite para buscar...")
                
                c3, c4, c5 = st.columns([2, 2, 2])
                tipo_rec = c3.selectbox("Tipo", ["Saída", "Entrada"])
                valor_rec = c4.number_input("Valor Base (R$)", min_value=0.01, step=10.0, format="%.2f", value=None)
                dia_venc = c5.number_input("Dia Vencimento (1 a 31)", min_value=1, max_value=31, value=10)
                
                st.markdown("<br>", unsafe_allow_html=True)
                if st.form_submit_button("Salvar no Catálogo", type="primary", use_container_width=True):
                    if not desc_rec or valor_rec is None or cat_rec is None:
                        st.error("Preencha a Descrição, Valor Base e Categoria.")
                    else:
                        novo_rec = pd.DataFrame([{"ID": agora_brasilia().strftime("%Y%m%d%H%M%S"), "Descricao": desc_rec, "Categoria": cat_rec, "Tipo": tipo_rec, "Valor_Base": valor_rec, "Dia_Vencimento": dia_venc}])
                        df_recorrentes = pd.concat([df_recorrentes, novo_rec], ignore_index=True)
                        save_data("Recorrentes", df_recorrentes)
                        st.success("Item salvo no catálogo!")
                        st.rerun()

        # 2. BLOCO: EDITAR CATÁLOGO
        st.markdown("---")
        st.subheader("📋 Editar Catálogo")
        if not df_recorrentes.empty:
            df_edit_rec = df_recorrentes.copy()
            df_edit_rec["Excluir"] = False
            df_edit_rec["Dia_Vencimento"] = pd.to_numeric(df_edit_rec["Dia_Vencimento"], errors="coerce").fillna(1).astype(int)
            
            df_edit_rec["Valor_Base"] = df_edit_rec["Valor_Base"].apply(formatar_br)
            
            col_config_rec = {
                "ID": None, 
                "Excluir": st.column_config.CheckboxColumn("Excluir", default=False, width="small"), 
                "Valor_Base": st.column_config.TextColumn("Valor (R$)"),
                "Dia_Vencimento": st.column_config.NumberColumn("Dia Venc.", min_value=1, max_value=31), 
                "Tipo": st.column_config.SelectboxColumn("Tipo", options=["Saída", "Entrada"]), 
                "Categoria": st.column_config.SelectboxColumn("Categoria", options=categorias)
            }
            
            df_editado_rec = st.data_editor(df_edit_rec, column_config=col_config_rec, use_container_width=True, num_rows="fixed", key="editor_recorrentes")
            
            if st.button("Salvar Alterações e Atualizar Fluxo", type="primary"):
                df_editado_rec["Valor_Base"] = df_editado_rec["Valor_Base"].apply(parse_br_to_float)
                
                df_editado_rec["Excluir"] = df_editado_rec["Excluir"].fillna(False)
                ids_excluir = df_editado_rec[df_editado_rec["Excluir"] == True]["ID"].astype(str).tolist()
                df_salvar = df_editado_rec[df_editado_rec["Excluir"] == False].drop(columns=["Excluir"])
                save_data("Recorrentes", df_salvar)
                
                if not df_fluxo.empty and "ID" in df_fluxo.columns:
                    df_fluxo["ID"] = df_fluxo["ID"].astype(str)
                    df_fluxo_novo = df_fluxo.copy()
                    df_fluxo_novo["Data_Efetivacao_dt"] = pd.to_datetime(df_fluxo_novo["Data_Efetivacao"]).dt.date
                    hoje_date = agora_brasilia().date()
                    
                    for rec_id in ids_excluir:
                        mascara_apagar = (df_fluxo_novo["ID"].str.startswith(f"REC_{rec_id}")) & (df_fluxo_novo["Status"] == "A") & (df_fluxo_novo["Data_Efetivacao_dt"] >= hoje_date)
                        df_fluxo_novo = df_fluxo_novo[~mascara_apagar]
                    
                    for _, row in df_salvar.iterrows():
                        mascara_atualizar = (df_fluxo_novo["ID"].str.startswith(f"REC_{str(row['ID'])}")) & (df_fluxo_novo["Status"] == "A") & (df_fluxo_novo["Data_Efetivacao_dt"] >= hoje_date)
                        if mascara_atualizar.any():
                            df_fluxo_novo.loc[mascara_atualizar, "Valor"] = -float(row["Valor_Base"]) if row["Tipo"] == "Saída" else float(row["Valor_Base"])
                            df_fluxo_novo.loc[mascara_atualizar, "Descricao"] = row["Descricao"]
                            df_fluxo_novo.loc[mascara_atualizar, "Categoria"] = row["Categoria"]
                            df_fluxo_novo.loc[mascara_atualizar, "Tipo"] = row["Tipo"]
                            
                            novas_datas = []
                            for d in pd.to_datetime(df_fluxo_novo.loc[mascara_atualizar, "Data_Efetivacao"]):
                                novas_datas.append(datetime(d.year, d.month, min(int(row["Dia_Vencimento"]), calendar.monthrange(d.year, d.month)[1])).strftime("%Y-%m-%d"))
                            df_fluxo_novo.loc[mascara_atualizar, "Data_Efetivacao"] = novas_datas

                    save_data("Fluxo_Caixa", df_fluxo_novo.drop(columns=["Data_Efetivacao_dt"]))
                st.success("Sincronizado com sucesso!")
                st.rerun()

        # 3. BLOCO: INJETAR PREVISÕES
        st.markdown("---")
        st.subheader("📅 Projetar Previsões Futuras")
        
        opcoes_itens = ["Todos"] + df_recorrentes["Descricao"].tolist() if not df_recorrentes.empty else ["Todos"]
        hoje_br = agora_brasilia()
        
        col_item, col_proj1, col_proj2, col_proj3 = st.columns([3, 2, 2, 2])
        itens_selecionados = col_item.multiselect("Itens a Projetar", opcoes_itens, default=["Todos"], placeholder="🔍 Escolha ou digite...")
        
        meses_projetar = col_proj1.selectbox("Qtd. de Meses", [3, 6, 12, 24, 36], index=2)
        mes_inicio = col_proj2.selectbox("Mês Início", list(range(1, 13)), index=hoje_br.month-1)
        ano_inicio = col_proj3.number_input("Ano Início", min_value=2020, max_value=2030, value=hoje_br.year)
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚀 Injetar Previsões", type="primary", use_container_width=True):
            if df_recorrentes.empty:
                st.warning("Cadastre itens primeiro.")
            elif not itens_selecionados:
                st.warning("Por favor, selecione pelo menos um item ou 'Todos'.")
            else:
                novos_lancamentos = []
                hoje = agora_brasilia()
                
                if "Todos" in itens_selecionados:
                    df_alvo = df_recorrentes
                else:
                    df_alvo = df_recorrentes[df_recorrentes["Descricao"].isin(itens_selecionados)]
                
                for _, row in df_alvo.iterrows():
                    try:
                        dia_venc = int(float(row["Dia_Vencimento"]))
                        valor_base = float(row["Valor_Base"])
                        rec_id = str(row["ID"])
                    except Exception:
                        continue 
                    
                    valor_final = -valor_base if row["Tipo"] == "Saída" else valor_base
                    for i in range(meses_projetar):
                        mes_alvo, ano_alvo = mes_inicio + i, ano_inicio
                        ano_alvo += (mes_alvo - 1) // 12
                        mes_alvo = (mes_alvo - 1) % 12 + 1
                        dia_efetivo = min(dia_venc, calendar.monthrange(ano_alvo, mes_alvo)[1])
                        id_rastreavel = f"REC_{rec_id}_{ano_alvo}{mes_alvo:02d}"
                        
                        if not (not df_fluxo.empty and "ID" in df_fluxo.columns and id_rastreavel in df_fluxo["ID"].values):
                            novos_lancamentos.append({
                                "ID": id_rastreavel, 
                                "Data_Ocorrencia": hoje.strftime("%Y-%m-%d"), 
                                "Data_Efetivacao": datetime(ano_alvo, mes_alvo, dia_efetivo).strftime("%Y-%m-%d"), 
                                "Tipo": row["Tipo"], 
                                "Categoria": row["Categoria"], 
                                "Descricao": row["Descricao"], 
                                "Valor": valor_final, 
                                "Status": "A",
                                "Origem": "Recorrente", 
                                "Cartao": ""
                            })
                if novos_lancamentos:
                    df_fluxo_atualizado = pd.concat([df_fluxo, pd.DataFrame(novos_lancamentos)], ignore_index=True) if not df_fluxo.empty else pd.DataFrame(novos_lancamentos)
                    save_data("Fluxo_Caixa", df_fluxo_atualizado)
                    
                    st.toast(f"✅ {len(novos_lancamentos)} previsões criadas com sucesso!", icon="🎉")
                    st.success(f"✅ Sucesso! {len(novos_lancamentos)} previsões foram geradas no seu Fluxo de Caixa.")
                else:
                    st.toast("ℹ️ As previsões já estavam em dia.", icon="ℹ️")
                    st.info("As previsões para os itens e período selecionados já estavam projetadas no seu fluxo de caixa.")

# --- TELA 6: CADASTROS ---
elif menu == "Cadastros":
    st.title("⚙️ Configurações")
    df_cadastros = get_data("Cadastros")
    
    st.subheader("💰 Saldo de Partida")
    saldo_atual = float(df_cadastros["Saldo_Inicial"].iloc[0]) if "Saldo_Inicial" in df_cadastros.columns and not df_cadastros.empty and pd.notna(df_cadastros["Saldo_Inicial"].iloc[0]) and str(df_cadastros["Saldo_Inicial"].iloc[0]).strip() != "" else 0.0
    
    col_saldo, _ = st.columns([3, 7])
    novo_saldo_ini = col_saldo.number_input("Saldo Atual em Conta", value=saldo_atual)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🏷️ Categorias")
        df_cat = df_cadastros[["Categoria"]].dropna() if "Categoria" in df_cadastros.columns else pd.DataFrame(columns=["Categoria"])
        df_cat.index = range(1, len(df_cat) + 1)
        df_cat["Excluir"] = False
        res_cat = st.data_editor(
            df_cat,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "Categoria": st.column_config.TextColumn("Categoria", width="medium"),
                "Excluir": st.column_config.CheckboxColumn("Excluir", default=False, width="small"),
            },
            key="ed_cat"
        )
    
    with col2:
        st.subheader("💳 Cartões")
        colunas_cartao = ["Cartao", "Vencimento_Cartao", "Melhor_Dia_Compra"]
        if "Cartao" in df_cadastros.columns:
            df_cart = df_cadastros[[c for c in colunas_cartao if c in df_cadastros.columns]].dropna(how="all")
            if "Vencimento_Cartao" not in df_cart.columns: df_cart["Vencimento_Cartao"] = None
            if "Melhor_Dia_Compra" not in df_cart.columns: df_cart["Melhor_Dia_Compra"] = None
        else:
            df_cart = pd.DataFrame(columns=colunas_cartao)
        df_cart["Vencimento_Cartao"] = pd.to_numeric(df_cart["Vencimento_Cartao"], errors="coerce")
        df_cart["Melhor_Dia_Compra"] = pd.to_numeric(df_cart["Melhor_Dia_Compra"], errors="coerce")
        df_cart.index = range(1, len(df_cart) + 1)
        df_cart["Excluir"] = False
        
        res_cart = st.data_editor(
            df_cart,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "Cartao": st.column_config.TextColumn("Cartão", width="medium"),
                "Vencimento_Cartao": st.column_config.NumberColumn("Dia Venc.", min_value=1, max_value=31, step=1, format="%d"),
                "Melhor_Dia_Compra": st.column_config.NumberColumn("Melhor Dia", min_value=1, max_value=31, step=1, format="%d"),
                "Excluir": st.column_config.CheckboxColumn("Excluir", default=False, width="small"),
            },
            key="ed_cart"
        )

    if st.button("Salvar Tudo", type="primary"):
        res_cat["Excluir"] = res_cat["Excluir"].fillna(False)
        res_cart["Excluir"] = res_cart["Excluir"].fillna(False)
        cat_salvas = res_cat[(res_cat["Excluir"] == False) & (res_cat["Categoria"].notna()) & (res_cat["Categoria"] != "")].drop(columns=["Excluir"]).reset_index(drop=True)
        cart_salvos = res_cart[(res_cart["Excluir"] == False) & (res_cart["Cartao"].notna()) & (res_cart["Cartao"] != "")].drop(columns=["Excluir"]).reset_index(drop=True)
        df_final = pd.concat([cat_salvas, cart_salvos], axis=1)
        df_final.loc[0, "Saldo_Inicial"] = novo_saldo_ini
        save_data("Cadastros", df_final)
        st.success("Configurações salvas!")
        st.rerun()
