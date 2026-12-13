<<<<<<< HEAD

=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
import streamlit as st
from src.graph import ask_hr


<<<<<<< HEAD
# 1. Page configuration
=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
st.set_page_config(
    page_title="TechNova HR Assistant",
    page_icon="💼",
    layout="centered"
)

<<<<<<< HEAD

# 2. Initialize session state BEFORE using it
if "messages" not in st.session_state:
    st.session_state.messages = []


# 3. Sidebar
with st.sidebar:

=======
# Initialize UI chat history before using it in the sidebar
if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("💼 TechNova HR Assistant")
st.caption("Ask questions about company HR policies.")

# Sidebar
with st.sidebar:
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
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
<<<<<<< HEAD
        st.caption(
            f"Entered work location: **{employee_location.strip()}**"
        )

    st.divider()
=======
        st.caption(f"Entered work location: **{employee_location.strip()}**")
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

<<<<<<< HEAD

# 4. Main interface
st.title("💼 TechNova HR Assistant")

st.caption("Ask questions about company HR policies.")


# 5. Welcome message
if not st.session_state.messages:

=======
# Welcome message
if not st.session_state.messages:
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    with st.chat_message("assistant"):
        st.write(
            "Hello! I'm your TechNova HR assistant. "
            "Ask me about leave, attendance, WFH, expenses "
            "or other company policies."
        )

<<<<<<< HEAD

# 6. Display previous conversation
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):

            with st.expander("View policy sources"):

=======
# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sources"):
            with st.expander("View policy sources"):
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
                for source in message["sources"]:
                    st.write(
                        f"[{source['id']}] "
                        f"{source['filename']} — "
                        f"Page {source['page']}"
                    )

<<<<<<< HEAD

# 7. Chat input
question = st.chat_input("Ask your HR question...")


if question:

    # Display and save employee question
=======
# Chat input
question = st.chat_input("Ask your HR question...")

if question:
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

<<<<<<< HEAD
    # Generate assistant response
    with st.chat_message("assistant"):

        if not employee_location.strip():

            answer = (
                "Please enter your work location in the "
                "sidebar first."
            )

            sources = []

            st.warning(answer)

        else:

            with st.spinner("Checking HR policies..."):

                try:

=======
    with st.chat_message("assistant"):
        if not employee_location.strip():
            answer = "Please enter your work location in the sidebar first."
            sources = []
            st.warning(answer)
        else:
            with st.spinner("Checking HR policies..."):
                try:
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
                    result = ask_hr(
                        question,
                        employee_location=employee_location.strip()
                    )
<<<<<<< HEAD

=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
                    answer = result["answer"]
                    sources = result["sources"]

                    st.markdown(answer)

                    if sources:
<<<<<<< HEAD

                        with st.expander("View policy sources"):

=======
                        with st.expander("View policy sources"):
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
                            for source in sources:
                                st.write(
                                    f"[{source['id']}] "
                                    f"{source['filename']} — "
                                    f"Page {source['page']}"
                                )
<<<<<<< HEAD

=======
>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
                except Exception:
                    answer = (
                        "Sorry, something went wrong while "
                        "processing your question. Please try again."
                    )
<<<<<<< HEAD

                    sources = []

                    st.error(answer)

    # 8. Save assistant response
=======
                    sources = []
                    st.error(answer)

>>>>>>> d62be86c54b5340797a9278d59c8fed95341ba5d
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources
    })
