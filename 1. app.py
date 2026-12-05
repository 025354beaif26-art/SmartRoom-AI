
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

elif st.session_state.page == "upload":

    st.title("📸 Upload Your Room Images")

    st.write(
        f"Selected Space: {st.session_state.selected_room}"
    )

    st.subheader("📁 Option 1: Upload from Gallery")

    uploaded_images = st.file_uploader(
        "Choose room pictures",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True
    )

    if uploaded_images:
        st.write("Your uploaded pictures:")
        for img in uploaded_images:
            st.image(img, width=300)

    st.divider()

    st.subheader("📷 Option 2: Take Photo with Camera")

    camera_image = st.camera_input("Take a room picture")

    if camera_image:
        st.image(camera_image, caption="Camera Picture")

    st.divider()

    if uploaded_images or camera_image:
        st.success("Your room pictures are ready!")

    if st.button("⬅️ Back to Room Selection"):
        st.session_state.page = "select"
        st.rerun()




    
