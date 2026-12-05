
import streamlit as st
from PIL import Image
from ai_engine import detect_objects, analyze_room

st.set_page_config(
    page_title="SmartRoom AI",
    page_icon="🏠",
    layout="wide"
)

if "page" not in st.session_state:
    st.session_state.page = "home"


# HOME PAGE
if st.session_state.page == "home":

    st.title("🏠✨ SmartRoom AI")
    st.subheader("Welcome to SmartRoom AI!")

    st.write("Your Smart Room Designer")
    st.write("Analyze. Organize. Redesign.")

    if st.button("🪄 Start Designing"):
        st.session_state.page = "select"
        st.rerun()


# ROOM SELECTION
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
        if room.strip():
            st.session_state.selected_room = room
            st.session_state.page = "upload"
            st.rerun()
        else:
            st.warning("Please enter your space type.")


# IMAGE UPLOAD PAGE
elif st.session_state.page == "upload":

    st.title("📸 Upload Your Room Images")

    st.write(
        f"Selected Space: {st.session_state.selected_room}"
    )

    st.subheader("📁 Upload from Gallery")

    uploaded_images = st.file_uploader(
        "Choose room pictures",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True
    )

    if uploaded_images:
        for img in uploaded_images:
            st.image(img, width=300)

    st.divider()

    st.subheader("📷 Take Photo with Camera")

    camera_image = st.camera_input("Take a room picture")

    if st.button("🤖 Analyze My Room"):

        images_to_analyze = []

        for img in uploaded_images or []:
            images_to_analyze.append(
                (img.name, Image.open(img).convert("RGB"))
            )

        if camera_image:
            images_to_analyze.append(
                ("Camera Picture",
                 Image.open(camera_image).convert("RGB"))
            )

        if not images_to_analyze:
            st.warning("Please upload or capture a room picture.")

        else:
            st.session_state.images_to_analyze = images_to_analyze
            st.session_state.page = "analysis"
            st.rerun()

    if st.button("⬅️ Back to Room Selection"):
        st.session_state.page = "select"
        st.rerun()


# AI ANALYSIS PAGE
elif st.session_state.page == "analysis":

    st.title("🤖 SmartRoom AI Analysis")

    room_type = st.session_state.selected_room

    st.write(f"Room Type: {room_type}")

    for image_name, image in st.session_state.images_to_analyze:

        st.subheader("📷 " + image_name)

        with st.spinner("AI is analyzing your room..."):

            try:
                objects, annotated_image, detected_items = (
                    detect_objects(image)
                )

                organization_tips, decoration_tips = (
                    analyze_room(objects, room_type)
                )

                st.subheader("🔍 AI Object Detection")

                display_image = annotated_image[:, :, ::-1]

                st.image(
                    display_image,
                    caption="Detected Objects with AI Boxes",
                    width=600
                )

                st.subheader("📦 Detected Objects")

                if detected_items:
                    for item in detected_items:
                        st.write(
                            f"• {item['name'].title()} "
                            f"— {item['confidence']}% confidence"
                        )
                else:
                    st.info("No supported objects detected.")

                st.subheader("📋 Room Analysis Report")

                st.write(
                    f"AI detected {len(objects)} different object types."
                )

                st.divider()

                st.subheader("🧺 Room Organization Suggestions")

                if organization_tips:
                    for tip in organization_tips:
                        st.write("✨ " + tip)
                else:
                    st.info(
                        "No specific organization suggestions "
                        "could be generated from the detected objects."
                    )

                st.divider()

                st.subheader("🎨 Decoration Suggestions")

                for tip in decoration_tips:
                    st.write("✨ " + tip)

                st.caption(
                    "Suggestions are based on supported detected "
                    "objects. This version does not yet reliably "
                    "classify a room as clean or messy."
                )

            except Exception as error:
                st.error("Analysis could not be completed.")
                st.write(str(error))

        st.divider()

    if st.button("⬅️ Upload More Pictures"):
        st.session_state.page = "upload"
        st.rerun()



    
