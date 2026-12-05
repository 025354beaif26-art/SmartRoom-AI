
import streamlit as st

st.set_page_config(page_title="SmartRoom AI")

if "page" not in st.session_state:
    st.session_state.page = "home"

if st.session_state.page == "home":

    st.title("🏠✨ SmartRoom AI")
    st.subheader("Welcome to SmartRoom AI!")

    st.write("Your Smart Room Designer")
    st.write("Analyze. Organize. Redesign.")

    if st.button("🪄 Start Designing"):
        st.session_state.page = "select"
        st.rerun()

elif st.session_state.page == "select":

    st.title("🏠 Select Your Space")

    room = st.selectbox(
        "Which space do you want to redesign?",
        [
            "Bedroom",
            "Living Room",
            "Kitchen",
            "Classroom",
            "Study Room",
            "Office",
            "Dining Room",
            "Kids Room",
            "Bathroom",
            "Hotel Room",
            "Shop",
            "Other"
        ]
    )

    if room == "Other":
        room = st.text_input("Enter your space type")

    if st.button("Continue ➡️"):
        if room:
            st.session_state.selected_room = room
            st.session_state.page = "upload"
            st.rerun()
