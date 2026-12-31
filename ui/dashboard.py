import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1")

st.title("ExpensePulse")
description = st.text_input("Description")
amount = st.number_input("Amount", min_value=0.0, step=1.0)
category = st.selectbox("Category", ["general", "food", "travel", "utilities"])

try:
    if st.button("Add expense"):
        token = os.getenv("AUTH_TOKEN", "")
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

    res = requests.get(f"{API_URL}/expenses", timeout=5)
    res.raise_for_status()
    st.dataframe(res.json(), use_container_width=True)
except requests.RequestException:
    st.error("Cannot reach the ExpensePulse API. Start it, then reload.")