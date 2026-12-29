import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# ---------- Database setup ----------
DB = "microfinance.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            id_number TEXT UNIQUE NOT NULL,
            location TEXT,
            date_created TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            interest_rate REAL NOT NULL,
            term_months INTEGER NOT NULL,
            status TEXT DEFAULT 'pending',
            date_applied TEXT,
            FOREIGN KEY(client_id) REFERENCES clients(id)
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS repayments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            loan_id INTEGER NOT NULL,
            amount_paid REAL NOT NULL,
            payment_date TEXT,
            FOREIGN KEY(loan_id) REFERENCES loans(id)
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- Helper functions ----------
def add_client(name, phone, id_no, location):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO clients (full_name, phone, id_number, location, date_created) VALUES (?, ?, ?, ?, ?)",
                  (name, phone, id_no, location, str(date.today())))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def add_loan(client_id, amount, rate, months):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO loans (client_id, amount, interest_rate, term_months, status, date_applied) VALUES (?, ?, ?, ?, ?, ?)",
              (client_id, amount, rate, months, 'pending', str(date.today())))
    conn.commit()
    conn.close()

def get_clients():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM clients", conn)
    conn.close()
    return df

def get_loans():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("""
        SELECT l.id, c.full_name, l.amount, l.interest_rate, l.term_months, l.status, l.date_applied
        FROM loans l JOIN clients c ON l.client_id = c.id
    """, conn)
    conn.close()
    return df

# ---------- Streamlit UI ----------
st.set_page_config(page_title="LAU Microfinance Management", page_icon="💼", layout="wide")
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root { --ink: #182b49; --muted: #75839a; --blue: #2457d6; --canvas: #f4f7fb; }
    .stApp { background: var(--canvas); color: var(--ink); font-family: 'DM Sans', sans-serif; }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] { background: #132746; }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.25rem; }
    [data-testid="stSidebar"] * { color: #edf3ff; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label { padding: .35rem .4rem; }
    .block-container { max-width: 1440px; padding: 2rem 2.5rem 3rem; }
    h1, h2, h3 { font-family: 'Manrope', sans-serif; color: var(--ink); letter-spacing: -.035em; }
    h1 { font-size: 2rem !important; font-weight: 800 !important; margin-bottom: .15rem !important; }
    h2 { font-size: 1.35rem !important; font-weight: 700 !important; }
    p, label { color: var(--muted); }
    [data-testid="stMetric"] { background: #fff; border: 1px solid #e8edf5; border-radius: 14px; padding: 1.1rem 1.2rem; box-shadow: 0 5px 18px rgba(27, 48, 82, .04); }
    [data-testid="stMetricLabel"] p { color: #748198; font-size: .84rem; font-weight: 600; }
    [data-testid="stMetricValue"] { color: var(--ink); font-family: 'Manrope', sans-serif; font-size: 1.65rem; font-weight: 800; }
    [data-testid="stForm"], [data-testid="stDataFrame"] { background: #fff; border: 1px solid #e8edf5; border-radius: 14px; padding: 1rem; }
    [data-testid="stFormSubmitButton"] button, [data-testid="stButton"] button { background: var(--blue); color: #fff; border: 0; border-radius: 9px; font-weight: 700; padding: .55rem 1rem; }
    [data-testid="stFormSubmitButton"] button:hover, [data-testid="stButton"] button:hover { background: #1948bd; color: #fff; }
    .brand { padding: .3rem .3rem 1.35rem; border-bottom: 1px solid rgba(255,255,255,.13); margin-bottom: 1.4rem; }
    .brand-mark { display: inline-grid; place-items: center; background: #2f66e3; width: 38px; height: 38px; border-radius: 11px; font-size: 1.2rem; margin-right: .55rem; vertical-align: middle; }
    .brand-name { display: inline-block; vertical-align: middle; font: 800 1rem 'Manrope', sans-serif; color: white; }
    .brand-caption { display: block; color: #aab9d2; font-size: .74rem; margin: .5rem 0 0 3.1rem; }
    .page-caption { color: var(--muted); margin-top: 0; margin-bottom: 1.6rem; }
    .section-label { color: #748198; font-size: .78rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; margin: 1.6rem 0 .7rem; }
    [data-testid="stAppViewContainer"] { background: #f7f8fb; }
    .topbar { height: 54px; display: flex; align-items: center; justify-content: space-between; border: 1px solid #edf0f5; border-radius: 8px; background: #fff; padding: 0 16px; margin: -1.3rem 0 1.5rem; color: #8b94a6; font-size: .78rem; }
    .topbar-profile { display: flex; align-items: center; gap: 8px; color: #4c5a70; font-weight: 600; text-transform: uppercase; }
    .dashboard-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
    .summary-card { overflow: hidden; border-radius: 7px; background: #fff; border: 1px solid #edf0f5; box-shadow: 0 2px 7px rgba(27, 48, 82, .06); }
    .summary-card:last-child:nth-child(odd) { max-width: calc(50% - 7px); }
    .summary-head { color: #fff; text-align: center; font-size: .86rem; font-weight: 700; padding: 13px 10px; }
    .summary-body { display: grid; grid-template-columns: repeat(3, 1fr); text-align: center; padding: 18px 8px 15px; }
    .summary-label { color: #8894a8; font-size: .68rem; white-space: nowrap; }
    .summary-value { color: #2457d6; font: 800 1.15rem 'Manrope', sans-serif; margin-top: 5px; }
    .blue { background: #2f55d7; } .violet { background: #d02cce; } .pink { background: #ed2e88; }
    .orange { background: #f59a13; } .cyan { background: #12a9d5; } .green { background: #38b86f; }
    .red { background: #ef4f56; }
    @media (max-width: 700px) { .block-container { padding: 1.25rem 1rem 2rem; } }
    @media (max-width: 700px) { .dashboard-grid { grid-template-columns: 1fr; } .summary-card:last-child:nth-child(odd) { max-width: none; } .topbar { font-size: .68rem; } }
</style>
""", unsafe_allow_html=True)

st.sidebar.markdown(
    '<div class="brand"><span class="brand-mark">L</span>'
    '<span class="brand-name">LAU</span>'
    '<span class="brand-caption">MICROFINANCE MANAGEMENT</span></div>',
    unsafe_allow_html=True,
)
st.sidebar.caption("OPERATIONS")
menu = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Registration", "Bookkeeping", "Reports"],
    label_visibility="collapsed",
    format_func=lambda item: {
        "Dashboard": "▦   Dashboard",
        "Registration": "♙   Registration",
        "Bookkeeping": "＋   Book-keeping",
        "Reports": "▤   Reports",
    }[item],
)
st.sidebar.markdown("---")
st.sidebar.caption("LAU MICROFINANCE PROFILE")

if menu == "Dashboard":
    clients = get_clients()
    loans = get_loans()
    pending_count = int((loans["status"] == "pending").sum()) if not loans.empty else 0
    approved_count = int((loans["status"] == "approve").sum()) if not loans.empty else 0
    rejected_count = int((loans["status"] == "reject").sum()) if not loans.empty else 0
    approved_amount = float(loans.loc[loans["status"] == "approve", "amount"].sum()) if not loans.empty else 0

    st.markdown(
        f'<div class="topbar"><span>Authorization Dashboard - Branch: Head Office | {date.today():%d %b %Y}</span>'
        '<span class="topbar-profile">👤 LAU Profile ⌄</span></div>',
        unsafe_allow_html=True,
    )

    def summary_card(title, head_color, to_verify, to_approve, approved):
        return (
            f'<div class="summary-card"><div class="summary-head {head_color}"># Of {title}</div>'
            '<div class="summary-body">'
            f'<div><div class="summary-label">To Be Verified</div><div class="summary-value">{to_verify}</div></div>'
            f'<div><div class="summary-label">To Be Approved</div><div class="summary-value">{to_approve}</div></div>'
            f'<div><div class="summary-label">Approved</div><div class="summary-value">{approved}</div></div>'
            '</div></div>'
        )

    st.markdown(
        '<div class="dashboard-grid">'
        + summary_card("Loan Applications", "blue", pending_count, len(loans) - pending_count - approved_count - rejected_count, approved_count)
        + summary_card("Receipts", "violet", 0, 0, approved_count)
        + summary_card("Expenses", "pink", 0, 0, 0)
        + summary_card("Approved Loans", "orange", 0, pending_count, approved_count)
        + summary_card("Client Registrations", "cyan", 0, 0, len(clients))
        + summary_card("Normal Transfers", "green", 0, 0, len(clients))
        + summary_card("Fundings", "red", 0, 0, f"${approved_amount:,.0f}")
        + '</div>',
        unsafe_allow_html=True,
    )

elif menu == "Registration":
    st.title("Clients")
    st.markdown('<p class="page-caption">Register new members and review your client directory.</p>', unsafe_allow_html=True)
    register_tab, directory_tab = st.tabs(["Register client", "Client directory"])
    with register_tab:
        with st.form("client_form", clear_on_submit=True):
            st.subheader("Client details")
            col1, col2 = st.columns(2)
            name = col1.text_input("Full name")
            phone = col2.text_input("Phone number")
            id_no = col1.text_input("National ID / passport number")
            location = col2.text_input("Location / district")
            submitted = st.form_submit_button("Register client")
            if submitted:
                if not all(value.strip() for value in (name, phone, id_no)):
                    st.error("Full name, phone number, and ID number are required.")
                elif add_client(name.strip(), phone.strip(), id_no.strip(), location.strip()):
                    st.success("Client registered successfully.")
                else:
                    st.error("A client with that phone number or ID already exists.")
    with directory_tab:
        clients = get_clients()
        if clients.empty:
            st.info("No clients registered yet.")
        else:
            st.dataframe(
                clients.rename(columns={
                    "id": "Client ID", "full_name": "Full name", "phone": "Phone",
                    "id_number": "ID number", "location": "Location", "date_created": "Registered",
                }),
                use_container_width=True,
                hide_index=True,
            )

elif menu == "Bookkeeping":
    st.title("New loan application")
    st.markdown('<p class="page-caption">Enter the requested amount and repayment terms for a client.</p>', unsafe_allow_html=True)
    clients = get_clients()
    if clients.empty:
        st.warning("Register a client before creating a loan application.")
    else:
        with st.form("loan_form", clear_on_submit=True):
            st.subheader("Application details")
            client_options = {
                f"{row.full_name} · {row.phone}": int(row.id)
                for row in clients.itertuples(index=False)
            }
            client_choice = st.selectbox("Client", list(client_options))
            col1, col2, col3 = st.columns(3)
            amount = col1.number_input("Loan amount (USD)", min_value=10.0, step=10.0)
            rate = col2.number_input("Annual interest rate (%)", min_value=0.0, step=1.0, value=15.0)
            months = col3.number_input("Term (months)", min_value=1, max_value=36, value=6)
            submitted = st.form_submit_button("Submit application")
            if submitted:
                add_loan(client_options[client_choice], amount, rate, months)
                st.success("Loan application submitted for review.")

elif menu == "Reports":
    st.title("Loan management")
    st.markdown('<p class="page-caption">Review applications and update their decision status.</p>', unsafe_allow_html=True)
    loans = get_loans()
    if loans.empty:
        st.info("There are no loan applications to manage yet.")
    else:
        display_loans = loans.copy()
        display_loans["status"] = display_loans["status"].str.title()
        st.dataframe(
            display_loans.rename(columns={
                "id": "Loan ID", "full_name": "Client", "amount": "Amount (USD)",
                "interest_rate": "Rate (%)", "term_months": "Term (months)",
                "status": "Status", "date_applied": "Applied",
            }),
            use_container_width=True,
            hide_index=True,
        )
        st.markdown('<div class="section-label">Update an application</div>', unsafe_allow_html=True)
        loan_options = {
            f"Loan #{int(row.id)} · {row.full_name} · ${row.amount:,.2f} · {row.status.title()}": int(row.id)
            for row in loans.itertuples(index=False)
        }
        with st.form("loan_status_form"):
            selected_loan = st.selectbox("Select loan", list(loan_options))
            action = st.selectbox("Decision", ["approve", "reject"])
            update_status = st.form_submit_button("Save decision")
            if update_status:
                conn = sqlite3.connect(DB)
                try:
                    conn.execute("UPDATE loans SET status = ? WHERE id = ?", (action, loan_options[selected_loan]))
                    conn.commit()
                finally:
                    conn.close()
                st.success(f"Loan #{loan_options[selected_loan]} marked as {action}d.")
                st.rerun()
