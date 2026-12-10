
import streamlit as st
import pandas as pd
from pathlib import Path

st.markdown("""
<style>
footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# ---------------- PAGE SETTINGS ----------------
st.set_page_config(
    page_title="CareFinance AI",
    page_icon="🏥",
    layout="wide"
)

DATA_FOLDER = Path("data")
BILLING_FILE = DATA_FOLDER / "hospital_billing.csv"
EXPENSE_FILE = DATA_FOLDER / "hospital_expenses.csv"

DATA_FOLDER.mkdir(exist_ok=True)

# ---------------- LOAD DATA ----------------
def load_data(file_path, columns):
    if file_path.exists():
        return pd.read_csv(file_path)
    return pd.DataFrame(columns=columns)

billing_columns = [
    "Bill_ID", "Patient_Name", "Department",
    "Bill_Amount", "Paid_Amount", "Status", "Date"
]

expense_columns = [
    "Expense_ID", "Category", "Department",
    "Amount", "Date"
]

billing = load_data(BILLING_FILE, billing_columns)
expenses = load_data(EXPENSE_FILE, expense_columns)

# Convert amounts to numbers
for column in ["Bill_Amount", "Paid_Amount"]:
    if column in billing.columns:
        billing[column] = pd.to_numeric(
            billing[column], errors="coerce"
        ).fillna(0)

if "Amount" in expenses.columns:
    expenses["Amount"] = pd.to_numeric(
        expenses["Amount"], errors="coerce"
    ).fillna(0)

# ---------------- SIDEBAR ----------------
st.sidebar.title("🏥 CareFinance AI")
page = st.sidebar.radio(
    "Navigate",
    [
        "Home",
        "Hospital Dashboard",
        "Patient Billing",
        "Financial Advisor",
        "Bill Explainer"
    ]
)

# ---------------- HOME PAGE ----------------
if page == "Home":
    st.title("🏥 CareFinance AI")
    st.subheader("Hospital Financial Analytics & Patient Financial Advisor")

    st.write(
        "A simple platform to understand hospital finances, "
        "manage patient bills and plan treatment expenses."
    )

    st.markdown("### Explore the platform")

    col1, col2 = st.columns(2)

    with col1:
        st.info("📊 **Hospital Dashboard**\n\n"
                "View revenue, expenses and department performance.")

        st.info("🧾 **Patient Billing**\n\n"
                "View, add and update patient billing records.")

    with col2:
        st.info("💰 **Financial Advisor**\n\n"
                "Estimate how much to save for a treatment.")

        st.info("🤖 **Bill Explainer**\n\n"
                "Understand common hospital bill charges.")

    st.caption(
        "Demo version: the included records are fictional sample data."
    )

# ---------------- HOSPITAL DASHBOARD ----------------
elif page == "Hospital Dashboard":
    st.title("📊 Hospital Administrator Dashboard")

    total_revenue = billing["Paid_Amount"].sum()
    total_billed = billing["Bill_Amount"].sum()
    total_expenses = expenses["Amount"].sum()
    pending_amount = max(total_billed - total_revenue, 0)
    net_balance = total_revenue - total_expenses

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Paid Revenue", f"₹{total_revenue:,.2f}")
    col2.metric("Total Billed", f"₹{total_billed:,.2f}")
    col3.metric("Expenses", f"₹{total_expenses:,.2f}")
    col4.metric("Pending Amount", f"₹{pending_amount:,.2f}")

    st.metric("Revenue after recorded expenses",
              f"₹{net_balance:,.2f}")

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        st.subheader("Revenue by Department")
        if not billing.empty:
            department_revenue = billing.groupby(
                "Department"
            )["Paid_Amount"].sum()
            st.bar_chart(department_revenue)
        else:
            st.info("No billing records available yet.")

    with right:
        st.subheader("Expenses by Category")
        if not expenses.empty:
            category_expenses = expenses.groupby(
                "Category"
            )["Amount"].sum()
            st.bar_chart(category_expenses)
        else:
            st.info("No expense records available yet.")

    st.subheader("Billing Records")
    st.dataframe(billing, use_container_width=True)

    st.subheader("Expense Records")
    st.dataframe(expenses, use_container_width=True)

    st.download_button(
        "Download Billing Report",
        billing.to_csv(index=False).encode("utf-8"),
        "billing_report.csv",
        "text/csv"
    )

# ---------------- PATIENT BILLING ----------------
elif page == "Patient Billing":
    st.title("🧾 Patient Billing Management")

    st.subheader("Add a New Bill")

    with st.form("billing_form"):
        patient_name = st.text_input("Patient name")
        department = st.selectbox(
            "Department",
            ["Cardiology", "Neurology", "Orthopedics",
             "General Medicine", "Pediatrics", "Other"]
        )
        bill_amount = st.number_input(
            "Total bill amount (₹)", min_value=0.0
        )
        paid_amount = st.number_input(
            "Amount paid (₹)", min_value=0.0
        )
        bill_date = st.date_input("Bill date")

        submitted = st.form_submit_button("Add Bill")

        if submitted:
            if not patient_name.strip():
                st.error("Please enter the patient's name.")
            elif paid_amount > bill_amount:
                st.error("Paid amount cannot exceed the bill amount.")
            else:
                new_id = len(billing) + 1
                status = (
                    "Paid" if paid_amount == bill_amount
                    else "Pending"
                )

                new_record = pd.DataFrame([{
                    "Bill_ID": new_id,
                    "Patient_Name": patient_name.strip(),
                    "Department": department,
                    "Bill_Amount": bill_amount,
                    "Paid_Amount": paid_amount,
                    "Status": status,
                    "Date": str(bill_date)
                }])

                updated_billing = pd.concat(
                    [billing, new_record], ignore_index=True
                )
                updated_billing.to_csv(BILLING_FILE, index=False)

                st.success("Bill added successfully!")
                st.rerun()

    st.markdown("---")
    st.subheader("Search Patient Bills")

    search_name = st.text_input("Search by patient name")

    filtered_billing = billing[
        billing["Patient_Name"].astype(str).str.contains(
            search_name, case=False, na=False
        )
    ]

    st.dataframe(filtered_billing, use_container_width=True)

    st.download_button(
        "Download Patient Bills",
        filtered_billing.to_csv(index=False).encode("utf-8"),
        "patient_bills.csv",
        "text/csv"
    )

# ---------------- FINANCIAL ADVISOR ----------------
elif page == "Financial Advisor":
    st.title("💰 Patient Financial Advisor")

    st.write("Estimate a monthly savings target for a planned treatment.")

    income = st.number_input(
        "Monthly income (₹)", min_value=0.0
    )
    monthly_expenses = st.number_input(
        "Monthly expenses (₹)", min_value=0.0
    )
    current_savings = st.number_input(
        "Current savings (₹)", min_value=0.0
    )
    treatment_cost = st.number_input(
        "Estimated treatment cost (₹)", min_value=0.0
    )
    months = st.number_input(
        "Months available to save",
        min_value=1, max_value=120, value=6
    )

    if st.button("Calculate Savings Plan"):
        monthly_surplus = income - monthly_expenses
        remaining_cost = max(
            treatment_cost - current_savings, 0
        )
        monthly_target = remaining_cost / months

        st.subheader("Your Savings Estimate")

        st.write(f"Monthly money left: ₹{monthly_surplus:,.2f}")
        st.write(f"Remaining treatment cost: ₹{remaining_cost:,.2f}")
        st.write(f"Suggested monthly savings: ₹{monthly_target:,.2f}")

        if remaining_cost == 0:
            st.success("Your current savings cover the estimated cost.")
        elif monthly_surplus >= monthly_target:
            st.success("This savings target fits within your estimated monthly surplus.")
        else:
            st.warning(
                "This target is higher than your estimated monthly surplus. "
                "Consider checking verified assistance or payment options."
            )

    st.caption(
        "This is only a budgeting estimate, not financial, insurance "
        "or medical advice. Do not delay urgent treatment because of this estimate."
    )

# ---------------- BILL EXPLAINER ----------------
elif page == "Bill Explainer":
    st.title("🤖 Hospital Bill Explainer")

    st.write(
        "Enter the charges from a bill to see a simple explanation "
        "and calculate the total."
    )

    charge_names = {
        "Consultation": "A fee for a doctor's consultation.",
        "Room Charges": "The cost of using a hospital room or bed.",
        "Medicines": "The cost of medicines supplied or prescribed.",
        "Laboratory Tests": "Charges for blood tests and other lab investigations.",
        "Procedure": "Charges for a medical or surgical procedure."
    }

    total = 0

    for charge, explanation in charge_names.items():
        amount = st.number_input(
            f"{charge} (₹)",
            min_value=0.0,
            key=charge
        )
        total += amount

        if amount > 0:
            st.write(f"**{charge}:** {explanation}")

    st.markdown("---")
    st.subheader(f"Total entered charges: ₹{total:,.2f}")

    st.info(
        "This basic explainer uses general descriptions. "
        "It does not verify whether a charge is correct. "
        "Ask the hospital billing department about unclear entries."
    )

# ---------------- FOOTER ----------------
st.sidebar.markdown("---")
st.sidebar.caption("CareFinance AI | Demo Version")
st.markdown("""
