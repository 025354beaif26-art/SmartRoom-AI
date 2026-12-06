
import streamlit as st
import requests
import io
import base64

from PIL import Image
from ai_engine import predict_room_condition


# PAGE SETTINGS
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
                (
                    img.name,
                    Image.open(img).convert("RGB")
                )
            )

        if camera_image:
            images_to_analyze.append(
                (
                    "Camera Picture",
                    Image.open(camera_image).convert("RGB")
                )
            )

        if not images_to_analyze:
            st.warning(
                "Please upload or capture a room picture."
            )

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

    # REDESIGN STYLE SELECTION
    st.divider()
    st.header("🎨 AI Room Redesign")

    design_style = st.selectbox(
        "Choose your interior design style",
        [
            "Modern",
            "Luxury",
            "Minimalist",
            "Simple",
            "Classic",
            "Scandinavian"
        ]
    )

    st.caption(
        "Select a style and generate an AI redesign "
        "of your uploaded room."
    )

    for index, (image_name, image) in enumerate(
        st.session_state.images_to_analyze
    ):

        st.divider()

        st.subheader("📷 " + image_name)

        with st.spinner("AI is analyzing your room..."):

            try:

                # ROOM CONDITION
                condition, condition_confidence = (
                    predict_room_condition(image)
                )

                # ROOM CONDITION ANALYSIS
                st.subheader("🧹 Room Condition Analysis")

                if condition == "Messy":

                    st.warning(
                        f"Room Condition: Messy "
                        f"({condition_confidence}% model score)"
                    )

                    st.write(
                        "✨ Your room needs some organization."
                    )

                    st.write(
                        "✨ Arrange scattered items in their proper places."
                    )

                    st.write(
                        "✨ Keep the floor and walking areas clear."
                    )

                    st.write(
                        "✨ Organize furniture and storage spaces."
                    )

                elif condition == "Clean":

                    st.success(
                        f"Room Condition: Clean "
                        f"({condition_confidence}% model score)"
                    )

                    st.write(
                        "✨ Your room appears organized."
                    )

                    st.write(
                        "✨ Try adding decorative plants."
                    )

                    st.write(
                        "✨ Use matching colours for a coordinated look."
                    )

                    st.write(
                        "✨ Improve the atmosphere with suitable lighting."
                    )

                else:

                    st.info(
                        "AI could not determine the room condition "
                        "confidently. Try another picture with "
                        "better lighting."
                    )

                # ROOM ANALYSIS REPORT
                st.subheader("📋 Room Analysis Report")

                st.write(f"Room Type: {room_type}")
                st.write(f"Room Condition: {condition}")
                st.write(
                    f"Model Score: {condition_confidence}%"
                )

                # ORGANIZATION SUGGESTIONS
                st.subheader("🧺 Room Organization Suggestions")

                if condition == "Messy":

                    organization_tips = [
                        "Arrange scattered items in their proper places.",
                        "Keep furniture properly arranged.",
                        "Organize shelves and storage spaces.",
                        "Keep floors and walking areas clear.",
                        "Remove unnecessary clutter."
                    ]

                    for tip in organization_tips:
                        st.write("✨ " + tip)

                elif condition == "Clean":

                    st.success(
                        "Your room looks organized. "
                        "Maintain its cleanliness."
                    )

                else:

                    st.info(
                        "Organization suggestions are unavailable "
                        "because the room condition is uncertain."
                    )

                # DECORATION SUGGESTIONS
                st.subheader("🎨 Decoration Suggestions")

                decoration_tips = [
                    f"Choose a colour theme suitable for your {room_type}.",
                    "Use suitable lighting to create a welcoming atmosphere.",
                    "Arrange furniture to maintain comfortable walking space.",
                    "Add suitable decorative items to improve the room's appearance.",
                    "Use matching colours for a coordinated look."
                ]

                for tip in decoration_tips:
                    st.write("✨ " + tip)

                st.caption(
                    "AI results are preliminary and may vary "
                    "depending on image quality and training data."
                )

            except Exception as error:

                st.error("Analysis could not be completed.")
                st.write(str(error))

        # AI REDESIGN BUTTON
        st.divider()

        st.subheader("✨ Generate Your Dream Room")

        if st.button(
            "🪄 Generate AI Redesign",
            key=f"redesign_{index}"
        ):

            try:

                worker_url = st.secrets["WORKER_URL"]
                app_secret = st.secrets["APP_SECRET"]

                # PREPARE IMAGE
                resized_image = image.copy().convert("RGB")
                resized_image.thumbnail((500, 500))

                image_buffer = io.BytesIO()

                resized_image.save(
                    image_buffer,
                    format="JPEG",
                    quality=85
                )

                image_bytes = image_buffer.getvalue()

                # CONNECT TO CLOUDFLARE WORKER
                with st.spinner(
                    "🎨 AI is redesigning your room. Please wait..."
                ):

                    response = requests.post(
                        worker_url,
                        headers={
                            "x-app-key": app_secret
                        },
                        files={
                            "image": (
                                "room.jpg",
                                image_bytes,
                                "image/jpeg"
                            )
                        },
                        data={
                            "room_type": room_type,
                            "style": design_style
                        },
                        timeout=180
                    )

                if response.status_code != 200:

                    st.error(
                        "AI redesign failed. Please check "
                        "the Worker settings."
                    )

                    st.write(response.text[:1000])

                else:

                    result = response.json()

                    if result.get("success") and result.get("image"):

                        image_data = result["image"]

                        if image_data.startswith("data:"):
                            image_data = image_data.split(",", 1)[1]

                        redesigned_image = base64.b64decode(
                            image_data
                        )

                        st.success(
                            "🎉 Your AI room redesign is ready!"
                        )

                        st.subheader("🖼️ Before & After")

                        col1, col2 = st.columns(2)

                        with col1:
                            st.write("Original Room")
                            st.image(
                                image,
                                use_container_width=True
                            )

                        with col2:
                            st.write("AI Redesigned Room")
                            st.image(
                                redesigned_image,
                                use_container_width=True
                            )

                        st.download_button(
                            "⬇️ Download Redesigned Room",
                            data=redesigned_image,
                            file_name="SmartRoom_AI_Redesign.png",
                            mime="image/png",
                            key=f"download_{index}"
                        )

                    else:

                        st.error(
                            result.get(
                                "error",
                                "Image generation was unsuccessful."
                            )
                        )

            except requests.RequestException as error:

                st.error("Could not connect to the AI service.")
                st.write(str(error))

            except Exception as error:

                st.error("Redesign could not be completed.")
                st.write(str(error))

    st.divider()

    if st.button("⬅️ Upload More Pictures"):
        st.session_state.page = "upload"
        st.rerun()
