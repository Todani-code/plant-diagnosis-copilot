import pandas as pd
import requests
import streamlit as st

API = "http://127.0.0.1:8000"
st.title("Plant Diagnosis Copilot")
equipment = st.sidebar.text_input("Equipment", "Reactor B")
operator = st.sidebar.text_input("Operator name")


@st.fragment(run_every=2)
def live_charts():
    data = requests.get(f"{API}/readings/{equipment}", timeout=5).json()
    if data:
        frame = pd.DataFrame(data)
        for column in frame.columns:
            st.caption(column)
            st.line_chart(frame[column], height=160)


live_charts()
st.button("Refresh alerts")
for a in requests.get(f"{API}/alerts", timeout=5).json():
    with st.expander(f"#{a['id']} {a['severity'].upper()}: {a['title']} ({a['equipment']})"):
        st.write(a["message"])
        if not operator:
            st.info("Enter your name to continue.")
            continue
        if st.button("Find SOP guidance", key=f"g{a['id']}"):
            with st.spinner("Reading the procedures..."):
                result = requests.post(f"{API}/alerts/{a['id']}/guidance",
                                       json={"operator": operator}, timeout=200).json()
            answer = result["answer"]
            if answer["covered"]:
                for n, step in enumerate(answer["steps"], 1):
                    st.markdown(f"**{n}. {step['instruction']}** "
                                f"({step['file']}, page {step['page']})")
                    st.caption(f"Manual says: {step['quote']}")
            else:
                st.warning(f"{answer['reason']} Escalate to your supervisor.")
            for p in result["passages"]:
                st.markdown(f"**Source: {p['file']}, page {p['page']}**")
                st.write(p["text"])
        action = st.selectbox("Action", ["acknowledged", "resolved", "false_alarm"],
                              key=f"a{a['id']}")
        comment = st.text_input("Comment", key=f"c{a['id']}")
        if st.button("Sign off", key=f"s{a['id']}"):
            requests.post(f"{API}/alerts/{a['id']}/signoff", timeout=5,
                          json={"operator": operator, "action": action, "comment": comment})
            st.success("Recorded")