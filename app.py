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
st.set_page_config(page_title="MicroFinance Prototype", page_icon="💰")
st.title("💰 MicroFinance Prototype")

menu = st.sidebar.selectbox("Menu", ["Dashboard", "Register Client", "Apply for Loan", "Manage Loans"])

if menu == "Dashboard":
    st.subheader("Dashboard")
    clients = get_clients()
    loans = get_loans()
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Clients", len(clients))
    col2.metric("Total Loan Applications", len(loans))
    col3.metric("Pending Loans", len(loans[loans['status'] == 'pending']) if not loans.empty else 0)

elif menu == "Register Client":
    st.subheader("Register New Client")
    with st.form("client_form"):
        name = st.text_input("Full Name")
        phone = st.text_input("Phone Number")
        id_no = st.text_input("ID / Passport Number")
        location = st.text_input("Location / District")
        submitted = st.form_submit_button("Register")
        if submitted:
            if add_client(name, phone, id_no, location):
                st.success("Client registered successfully!")
            else:
                st.error("Phone or ID already exists.")

elif menu == "Apply for Loan":
    st.subheader("New Loan Application")
    clients = get_clients()
    if clients.empty:
        st.warning("Please register a client first.")
    else:
        with st.form("loan_form"):
            client_choice = st.selectbox("Select Client", clients['full_name'])
            client_id = int(clients[clients['full_name'] == client_choice]['id'].iloc[0])
            amount = st.number_input("Loan Amount (USD)", min_value=10.0, step=10.0)
            rate = st.number_input("Interest Rate (% per annum)", min_value=0.0, step=1.0, value=15.0)
            months = st.number_input("Term (Months)", min_value=1, max_value=36, value=6)
            submitted = st.form_submit_button("Submit Application")
            if submitted:
                add_loan(client_id, amount, rate, months)
                st.success("Loan application submitted!")

elif menu == "Manage Loans":
    st.subheader("Loan Management")
    loans = get_loans()
    if loans.empty:
        st.info("No loans yet.")
    else:
        st.dataframe(loans, use_container_width=True)
        loan_id = st.number_input("Loan ID to Approve/Reject", min_value=1, step=1)
        action = st.selectbox("Action", ["approve", "reject"])
        if st.button("Update Status"):
            conn = sqlite3.connect(DB)
            c = conn.cursor()
            c.execute("UPDATE loans SET status = ? WHERE id = ?", (action, int(loan_id)))
            conn.commit()
            conn.close()
            st.success(f"Loan {loan_id} marked as {action}.")
            st.rerun()
