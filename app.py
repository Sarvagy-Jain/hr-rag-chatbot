import streamlit as st
from src.graph import ask_hr


st.set_page_config(
    page_title="TechNova HR Assistant",
    page_icon="💼",
    layout="centered"
)

# Initialize UI chat history before using it in the sidebar
if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("💼 TechNova HR Assistant")
st.caption("Ask questions about company HR policies.")

# Sidebar
with st.sidebar:
    st.header("Employee Details")

    employee_location = st.text_input(
        "Your work location",
        placeholder="e.g. Bengaluru, Karnataka",
        key="employee_location"
    )

    st.info(
        "Enter your work location so the assistant "
        "can retrieve the applicable state policy."
    )

    if employee_location.strip():
        st.caption(f"Entered work location: **{employee_location.strip()}**")

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Welcome message
if not st.session_state.messages:
    with st.chat_message("assistant"):
        st.write(
            "Hello! I'm your TechNova HR assistant. "
            "Ask me about leave, attendance, WFH, expenses "
            "or other company policies."
        )

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sources"):
            with st.expander("View policy sources"):
                for source in message["sources"]:
                    st.write(
                        f"[{source['id']}] "
                        f"{source['filename']} — "
                        f"Page {source['page']}"
                    )

# Chat input
question = st.chat_input("Ask your HR question...")

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        if not employee_location.strip():
            answer = "Please enter your work location in the sidebar first."
            sources = []
            st.warning(answer)
        else:
            with st.spinner("Checking HR policies..."):
                try:
                    result = ask_hr(
                        question,
                        employee_location=employee_location.strip()
                    )
                    answer = result["answer"]
                    sources = result["sources"]

                    st.markdown(answer)

                    if sources:
                        with st.expander("View policy sources"):
                            for source in sources:
                                st.write(
                                    f"[{source['id']}] "
                                    f"{source['filename']} — "
                                    f"Page {source['page']}"
                                )
                except Exception:
                    answer = (
                        "Sorry, something went wrong while "
                        "processing your question. Please try again."
                    )
                    sources = []
                    st.error(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources
    })
