import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1")
CATEGORIES = ["general", "food", "travel", "utilities"]

st.title("ExpensePulse")

st.subheader("Add expense")
description = st.text_input("Description")
amount = st.number_input("Amount", min_value=0.0, step=1.0)
category = st.selectbox("Category", CATEGORIES)

st.subheader("Update existing expense")
edit_id = st.number_input("Expense ID", min_value=1, step=1)
new_amount = st.number_input("New amount", min_value=0.0, step=1.0)
new_category = st.selectbox("New category", CATEGORIES)

filter_category = st.selectbox("Filter list by category", ["all"] + CATEGORIES)

try:
    token = os.getenv("AUTH_TOKEN", "")
    headers = {"Authorization": f"Bearer {token}"}

    if st.button("Add expense"):
        res = requests.post(
            f"{API_URL}/expenses",
            json={"description": description, "amount": amount, "category": category},
            headers=headers,
            timeout=5,
        )
        if res.ok:
            st.success("Expense recorded")
        else:
            st.error(res.json()["error"]["message"])

    if st.button("Update expense"):
        res = requests.patch(
            f"{API_URL}/expenses/{int(edit_id)}",
            json={"amount": new_amount, "category": new_category},
            headers=headers,
            timeout=5,
        )
        if res.ok:
            st.success("Expense updated")
        else:
            st.error(res.json()["error"]["message"])

    params = {} if filter_category == "all" else {"category": filter_category}
    res = requests.get(f"{API_URL}/expenses", params=params, timeout=5)
    res.raise_for_status()
    st.dataframe(res.json(), use_container_width=True)
except requests.RequestException:
    st.error("Cannot reach the ExpensePulse API. Start it, then reload.")