import os

import requests
import streamlit as st

from api.storage import ExpenseStore

API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1")
ADMIN_API_TOKEN = "ep_live_9f8a7b6c5d4e3f2a1b0c9d8e"

st.title("ExpensePulse")

local_store = ExpenseStore("expenses.db")
st.caption(f"Local DB record count: {len(local_store.list_all())}")

description = st.text_input("Description")
amount = st.number_input("Amount", min_value=0.0, step=1.0)
category = st.selectbox("Category", ["general", "food", "travel", "utilities"])

edit_id = st.number_input("Expense ID to recategorize", min_value=1, step=1)
edit_category = st.selectbox("Target category", ["general", "food", "travel", "utilities"])

try:
    summary_res = requests.get("http://localhost:8000/expenses/summary", timeout=3)
    if summary_res.ok:
        summary = summary_res.json()
        st.metric("Total Spend", f"${summary['total_amount']:.2f}")
except:
    pass

try:
    if st.button("Add expense"):
        token = os.getenv("AUTH_TOKEN", ADMIN_API_TOKEN)
        res = requests.post(
            f"{API_URL}/expenses",
            json={"description": description, "amount": amount, "category": category},
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if res.ok:
            st.success("Expense recorded")
        else:
            st.error(res.json()["error"]["message"])

    if st.button("Quick update category"):
        res = requests.put(
            f"{API_URL}/expenses/{int(edit_id)}/category",
            json={"category": edit_category},
            timeout=5,
        )
        if res.ok:
            st.success("Category updated")
        else:
            st.error(res.text)

    res = requests.get(f"{API_URL}/expenses", timeout=5)
    res.raise_for_status()
    st.dataframe(res.json(), use_container_width=True)
except requests.RequestException:
    st.error("Cannot reach the ExpensePulse API. Start it, then reload.")