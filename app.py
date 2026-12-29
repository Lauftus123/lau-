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
    @media (max-width: 700px) { .block-container { padding: 1.25rem 1rem 2rem; } }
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
    ["Dashboard", "Clients", "Apply for Loan", "Manage Loans"],
    label_visibility="collapsed",
    format_func=lambda item: {
        "Dashboard": "▦   Dashboard",
        "Clients": "♙   Clients",
        "Apply for Loan": "＋   New loan application",
        "Manage Loans": "▤   Loan management",
    }[item],
)
st.sidebar.markdown("---")
st.sidebar.caption("Microfinance · Zimbabwe")

if menu == "Dashboard":
    clients = get_clients()
    loans = get_loans()
    pending_count = int((loans["status"] == "pending").sum()) if not loans.empty else 0
    approved_amount = float(loans.loc[loans["status"] == "approve", "amount"].sum()) if not loans.empty else 0

    st.title("Good day 👋")
    st.markdown('<p class="page-caption">Here’s what’s happening across your lending operations.</p>', unsafe_allow_html=True)
    st.markdown('<div class="section-label">Portfolio overview</div>', unsafe_allow_html=True)
    metric_cols = st.columns(4)
    metric_cols[0].metric("Total clients", f"{len(clients):,}")
    metric_cols[1].metric("Loan applications", f"{len(loans):,}")
    metric_cols[2].metric("Awaiting review", f"{pending_count:,}")
    metric_cols[3].metric("Approved portfolio", f"${approved_amount:,.2f}")

    left, right = st.columns([1.6, 1])
    with left:
        st.markdown('<div class="section-label">Recent loan applications</div>', unsafe_allow_html=True)
        if loans.empty:
            st.info("No loan applications yet. Register a client, then create a loan application.")
        else:
            recent = loans.sort_values("date_applied", ascending=False).head(8).copy()
            recent["status"] = recent["status"].str.title()
            recent = recent.rename(columns={
                "id": "Loan ID", "full_name": "Client", "amount": "Amount (USD)",
                "interest_rate": "Rate (%)", "term_months": "Term (months)",
                "status": "Status", "date_applied": "Applied",
            })
            st.dataframe(recent, use_container_width=True, hide_index=True)
    with right:
        st.markdown('<div class="section-label">Application status</div>', unsafe_allow_html=True)
        if loans.empty:
            st.info("Status summaries will appear when applications are added.")
        else:
            status_counts = loans["status"].str.title().value_counts().rename_axis("Status").to_frame("Applications")
            st.bar_chart(status_counts, color="#2457d6")
            st.caption("Applications grouped by their current review status.")

elif menu == "Clients":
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

elif menu == "Apply for Loan":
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

elif menu == "Manage Loans":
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
