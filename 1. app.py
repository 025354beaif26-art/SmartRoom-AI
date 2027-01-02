import textwrap
import streamlit as st
import requests
import io
import base64
from PIL import Image
from ai_engine import predict_room_condition


# =========================================================
# SMARTROOM AI - PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="SmartRoom AI | Your Space, Your Style",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "page": "home",
    "mode": "auto_clean",
    "selected_room": "Bedroom",
    "other_room": "",
    "uploaded_images": [],
    "results": [],
    "custom_style": "Modern",
    "custom_color": "Warm Beige",
    "custom_lighting": "Warm",
    "permission": "Preserve my room",
    "instructions": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# DESIGN CSS
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f5f4ef;
    color: #28352e;
}

#MainMenu, footer, header {
    visibility: hidden;
}

.block-container {
    max-width: 1250px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif;
    color: #26372d;
}

p {
    color: #647168;
}

button[kind="primary"] {
    background: #637d68 !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.55rem 1.3rem !important;
}

button[kind="secondary"] {
    border: 1px solid #9aab9a !important;
    color: #405b47 !important;
    border-radius: 10px !important;
}

.stButton button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 42px;
}

div[data-testid="stFileUploader"] {
    background: white;
    border: 1px dashed #9aaa9a;
    border-radius: 14px;
    padding: 18px;
}

div[data-testid="stCameraInput"] {
    border-radius: 14px;
}

div[data-testid="stSelectbox"] label,
div[data-testid="stTextInput"] label,
div[data-testid="stTextArea"] label {
    color: #405b47;
    font-weight: 600;
}

div[data-testid="stImage"] img {
    border-radius: 14px;
}

.card {
    background: white;
    border: 1px solid #e4e6df;
    border-radius: 16px;
    padding: 22px;
    min-height: 150px;
    box-shadow: 0 4px 16px rgba(40, 55, 45, 0.04);
}

.room-card {
    background: white;
    border: 1px solid #e0e5dc;
    border-radius: 13px;
    padding: 17px 12px;
    text-align: center;
    min-height: 75px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #34483a;
    font-weight: 600;
}

.section-label {
    color: #718575;
    letter-spacing: 2px;
    font-size: 12px;
    font-weight: 700;
}

.hero {
    min-height: 78vh;
    border-radius: 22px;
    background:
        linear-gradient(90deg,
        rgba(18, 29, 23, 0.75),
        rgba(18, 29, 23, 0.30)),
        url("https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=2200&q=90");
    background-size: cover;
    background-position: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 7%;
    color: white;
}

.hero h1 {
    color: white !important;
    font-size: clamp(42px, 6vw, 76px);
    line-height: 1.12;
    max-width: 700px;
}

.hero p {
    color: #f0f0e9 !important;
    font-size: 17px;
    max-width: 550px;
    line-height: 1.7;
}

.hero-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 65px;
    color: white;
}

.hero-brand {
    font-family: 'Playfair Display', serif;
    font-size: 25px;
    font-weight: 700;
}

.hero-tagline {
    font-size: 11px;
    letter-spacing: 2px;
    color: white;
}

.mode-image {
    width: 100%;
    height: 190px;
    object-fit: cover;
    border-radius: 13px;
}

.idea-image {
    width: 100%;
    height: 210px;
    object-fit: cover;
    border-radius: 13px;
}

.small-note {
    color: #7c887e;
    font-size: 13px;
}

hr {
    border-color: #e4e7df;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def go(page):
    st.session_state.page = page
    st.rerun()


def header():
    left, right = st.columns([1, 1])

    with left:
        st.markdown(
            "<h3 style='margin-bottom:0;'>SmartRoom AI</h3>",
            unsafe_allow_html=True
        )

    with right:
        st.markdown(
            "<p style='text-align:right;letter-spacing:2px;"
            "font-size:11px;color:#718575;font-weight:700;'>"
            "ANALYZE · ORGANIZE · REFRESH</p>",
            unsafe_allow_html=True
        )

    st.divider()


def page_heading(title, subtitle):
    st.markdown(
        f"""
        <div style="margin:25px 0 28px 0;">
            <div class="section-label">SMARTROOM AI</div>
            <h1 style="font-size:38px;margin:8px 0;">{title}</h1>
            <p style="font-size:15px;">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def footer():
    st.markdown("---")
    st.markdown(
        """
        <p style="text-align:center;font-size:12px;color:#879187;">
        SmartRoom AI · Same Room, Better Look · Analyze. Organize. Refresh.
        </p>
        """,
        unsafe_allow_html=True
    )


def open_image(uploaded_file):
    image = Image.open(uploaded_file).convert("RGB")
    return image


def image_to_bytes(image):
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=90)
    buffer.seek(0)
    return buffer


# =========================================================
# AI IMAGE GENERATION
# =========================================================

def generate_room_image(original_image, index):

    try:
        worker_url = st.secrets["WORKER_URL"]
        app_secret = st.secrets["APP_SECRET"]

        image_buffer = image_to_bytes(original_image)

        files = {
            "image": (
                f"room_{index}.jpg",
                image_buffer,
                "image/jpeg"
            )
        }

        data = {
            "room_type": st.session_state.selected_room,
            "mode": st.session_state.mode,
            "style": st.session_state.custom_style,
            "color": st.session_state.custom_color,
            "lighting": st.session_state.custom_lighting,
            "permission": st.session_state.permission,
            "instructions": st.session_state.instructions
        }

        response = requests.post(
            worker_url,
            headers={"x-app-key": app_secret},
            data=data,
            files=files,
            timeout=180
        )

        if response.status_code != 200:
            return None, f"Worker error: {response.status_code} - {response.text[:300]}"

        result = response.json()

        if not result.get("success"):
            return None, result.get("error", "Image generation failed.")

        image_data = result.get("image")

        if not image_data:
            return None, "AI did not return an image."

        if isinstance(image_data, str):
            if image_data.startswith("data:") and "," in image_data:
                image_data = image_data.split(",", 1)[1]

            decoded = base64.b64decode(image_data)
            generated = Image.open(io.BytesIO(decoded)).convert("RGB")

        elif isinstance(image_data, list):
            generated = Image.open(
                io.BytesIO(bytes(image_data))
            ).convert("RGB")

        else:
            generated = Image.open(
                io.BytesIO(image_data)
            ).convert("RGB")

        return generated, None

    except Exception as e:
        return None, str(e)

# =========================================================
# HOME PAGE
# =========================================================

if st.session_state.page == "home":

    hero_html = textwrap.dedent("""
    <div class="hero">

        <div class="hero-top">
            <div class="hero-brand">SmartRoom AI</div>
            <div class="hero-tagline">
                ANALYZE · ORGANIZE · REFRESH
            </div>
        </div>

        <div class="section-label" style="color:#d5e0d4;">
            YOUR PERSONAL ROOM DESIGN ASSISTANT
        </div>

        <h1>Your Space.<br>Your Style.</h1>

        <p>
        Transform your room with AI-powered room analysis,
        smart organization and beautiful design ideas.
        </p>

    </div>
    """)

    st.markdown(hero_html, unsafe_allow_html=True)

    st.write("")

    left, center, right = st.columns([1, 1, 1])

    with center:
        if st.button(
            "Start Designing →",
            type="primary",
            use_container_width=True
        ):
            go("modes")


# =========================================================
# MODE SELECTION PAGE
# =========================================================

elif st.session_state.page == "modes":

    header()

    page_heading(
        "How would you like to transform your space?",
        "Choose the experience that matches your vision."
    )

    mode_data = [
        {
            "name": "Auto Clean",
            "description": "Clean up the room while keeping its original look and layout.",
            "image": "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=900&q=85",
            "mode": "auto_clean"
        },
        {
            "name": "Custom Design",
            "description": "Choose your style, colours, lighting and design preferences.",
            "image": "https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?auto=format&fit=crop&w=900&q=85",
            "mode": "custom_design"
        },
        {
            "name": "Explore Ideas",
            "description": "Explore different interior styles and get design inspiration.",
            "image": "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=900&q=85",
            "mode": "explore"
        }
    ]

    columns = st.columns(3)

    for i, item in enumerate(mode_data):

        with columns[i]:

            st.image(item["image"], use_container_width=True)

            st.markdown(
                f"""
                <div class="card">
                    <h3>{item['name']}</h3>
                    <p>{item['description']}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                "Explore Ideas →" if item["mode"] == "explore" else "Choose Mode →",
                key=f"mode_{i}",
                use_container_width=True
            ):

                if item["mode"] == "explore":
                    go("explore")

                else:
                    st.session_state.mode = item["mode"]
                    go("rooms")

    st.write("")

    if st.button("← Back to Home"):
        go("home")

    footer()


# =========================================================
# ROOM SELECTION PAGE - TEXT ONLY, NO PICTURES
# =========================================================

elif st.session_state.page == "rooms":

    header()

    page_heading(
        "Choose Your Room",
        "Select the space you want to transform."
    )

    rooms = [
        "Bedroom",
        "Living Room",
        "Kitchen",
        "Study Room",
        "Dining Room",
        "Kids Room",
        "Office",
        "Bathroom",
        "Classroom",
        "Hotel Room",
        "Shop",
        "Other"
    ]

    st.markdown(
        "<p style='font-weight:600;color:#405b47;'>"
        "SELECT ROOM TYPE</p>",
        unsafe_allow_html=True
    )

    columns = st.columns(4)

    for i, room in enumerate(rooms):

        with columns[i % 4]:

            selected = st.session_state.selected_room == room

            if selected:
                st.markdown(
                    f"""
                    <div class="room-card"
                    style="border:2px solid #718d73;
                    background:#edf2eb;">
                    ✓ &nbsp; {room}
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f"""
                    <div class="room-card">
                    {room}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            if st.button(
                "Selected" if selected else "Choose",
                key=f"room_{i}",
                use_container_width=True
            ):
                st.session_state.selected_room = room
                st.rerun()

    if st.session_state.selected_room == "Other":

        st.session_state.other_room = st.text_input(
            "Enter your room type",
            value=st.session_state.other_room,
            placeholder="For example: Studio, Library..."
        )

    st.write("")

    back, space, next_col = st.columns([1, 2, 1])

    with back:
        if st.button("← Back", use_container_width=True):
            go("modes")

    with next_col:

        if st.button("Continue →", type="primary", use_container_width=True):

            if st.session_state.selected_room == "Other":

                if not st.session_state.other_room.strip():
                    st.warning("Please enter your room type.")

                else:
                    st.session_state.selected_room = st.session_state.other_room.strip()
                    go("upload")

            else:
                go("upload")

    footer()


# =========================================================
# UPLOAD AND CUSTOM DESIGN PAGE
# =========================================================

elif st.session_state.page == "upload":

    header()

    page_heading(
        "Upload Your Room",
        "Add a room photo or capture one using your camera."
    )

    st.markdown(
        f"""
        <div class="card">
            <p class="section-label">SELECTED ROOM</p>
            <h3>{st.session_state.selected_room}</h3>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    if st.session_state.mode == "custom_design":

        st.markdown("### Customize Your Design")
        st.caption("Choose the design preferences for your room.")

        c1, c2 = st.columns(2)

        with c1:

            st.session_state.custom_style = st.selectbox(
                "Design Style",
                [
                    "Modern",
                    "Minimalist",
                    "Japandi",
                    "Scandinavian",
                    "Luxury",
                    "Cozy"
                ],
                index=[
                    "Modern",
                    "Minimalist",
                    "Japandi",
                    "Scandinavian",
                    "Luxury",
                    "Cozy"
                ].index(st.session_state.custom_style)
            )

            st.session_state.custom_color = st.selectbox(
                "Colour Theme",
                [
                    "Warm Beige",
                    "Sage Green",
                    "White",
                    "Pastel",
                    "Earthy Tones",
                    "Neutral"
                ],
                index=[
                    "Warm Beige",
                    "Sage Green",
                    "White",
                    "Pastel",
                    "Earthy Tones",
                    "Neutral"
                ].index(st.session_state.custom_color)
            )

        with c2:

            st.session_state.custom_lighting = st.selectbox(
                "Lighting",
                ["Warm", "Natural", "Bright"]
            )

            st.session_state.permission = st.selectbox(
                "How much can AI change?",
                [
                    "Preserve my room",
                    "Allow decor changes",
                    "Allow furniture changes",
                    "Full redesign"
                ]
            )

        st.session_state.instructions = st.text_area(
            "Your Instructions (Optional)",
            placeholder="Example: Make my bedroom cozy with soft lighting and beautiful decor."
        )

        st.divider()

    st.markdown("### Add Room Photo")

    upload_col, camera_col = st.columns(2)

    with upload_col:

        st.markdown("#### Upload Images")

        uploaded_files = st.file_uploader(
            "Choose room pictures",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=True,
            key="room_uploader"
        )

    with camera_col:

        st.markdown("#### Use Camera")

        camera_file = st.camera_input(
            "Capture your room",
            key="room_camera"
        )

    images = []

    if uploaded_files:

        for file in uploaded_files:
            try:
                images.append(open_image(file))
            except Exception:
                st.error(f"Could not read {file.name}")

    if camera_file:

        try:
            images.append(open_image(camera_file))
        except Exception:
            st.error("Could not read camera image.")

    st.session_state.uploaded_images = images

    if images:

        st.success(f"{len(images)} image(s) ready.")

        preview_columns = st.columns(min(len(images), 3))

        for i, image in enumerate(images):

            with preview_columns[i % len(preview_columns)]:
                st.image(
                    image,
                    caption=f"Room Image {i + 1}",
                    use_container_width=True
                )

    st.write("")

    back, space, next_col = st.columns([1, 2, 1])

    with back:

        if st.button("← Back", use_container_width=True):
            go("rooms")

    with next_col:

        if st.button(
            "Analyze My Room →",
            type="primary",
            use_container_width=True
        ):

            if not images:
                st.warning("Please upload or capture at least one room image.")

            else:
                st.session_state.results = []
                go("analysis")

    footer()


# =========================================================
# ANALYSIS PAGE
# =========================================================

elif st.session_state.page == "analysis":

    header()

    page_heading(
        "Room Analysis",
        "AI is analyzing your room and preparing its improvement preview."
    )

    images = st.session_state.uploaded_images

    if not images:
        st.warning("No room images found.")
        if st.button("Go Back"):
            go("upload")

    else:

        if st.button("Start AI Analysis", type="primary"):

            st.session_state.results = []

            progress = st.progress(0)
            status = st.empty()

            for i, original in enumerate(images):

                status.info(f"Analyzing image {i + 1} of {len(images)}...")

                condition = "Unable to classify"
                confidence = None

                try:
                    prediction = predict_room_condition(original)

                    if isinstance(prediction, (tuple, list)):

                        condition = str(prediction[0])

                        if len(prediction) > 1:
                            confidence = float(prediction[1])

                    else:
                        condition = str(prediction)

                except Exception as e:
                    condition = "Analysis unavailable"

                status.info(f"Generating AI preview for image {i + 1}...")

                generated, error = generate_room_image(original, i)

                st.session_state.results.append({
                    "original": original,
                    "generated": generated,
                    "condition": condition,
                    "confidence": confidence,
                    "error": error
                })

                progress.progress((i + 1) / len(images))

            status.success("Analysis process completed.")
            st.session_state.page = "results"
            st.rerun()

        st.write("")

        if st.button("← Back to Upload"):
            go("upload")

    footer()


# =========================================================
# RESULTS PAGE
# =========================================================

elif st.session_state.page == "results":

    header()

    page_heading(
        "Your Room Transformation",
        "Compare your original room with the AI-generated preview."
    )

    results = st.session_state.results

    if not results:

        st.warning("No results available. Please analyze your room first.")

        if st.button("Start Again"):
            go("upload")

    else:

        for i, result in enumerate(results):

            st.markdown(f"### Room Image {i + 1}")

            condition = result["condition"]
            confidence = result["confidence"]

            st.markdown(
                f"""
                <div class="card">
                    <p class="section-label">AI ROOM ANALYSIS</p>
                    <h3>{condition}</h3>
                    <p>
                    Model confidence:
                    {f"{confidence:.1%}" if confidence is not None else "Not available"}
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("")

            before, after = st.columns(2)

            with before:

                st.markdown("#### Before")
                st.image(
                    result["original"],
                    use_container_width=True
                )

            with after:

                st.markdown("#### AI Preview")

                if result["generated"] is not None:

                    st.image(
                        result["generated"],
                        use_container_width=True
                    )

                    download_buffer = image_to_bytes(
                        result["generated"]
                    )

                    st.download_button(
                        "Download AI Room Image",
                        data=download_buffer,
                        file_name=f"SmartRoom_AI_Room_{i + 1}.jpg",
                        mime="image/jpeg",
                        key=f"download_{i}",
                        use_container_width=True
                    )

                else:

                    st.warning(
                        "AI image generation was not successful."
                    )

                    if result["error"]:
                        st.caption(result["error"])

            st.divider()

    a, b = st.columns(2)

    with a:

        if st.button("Try Another Room", use_container_width=True):
            st.session_state.uploaded_images = []
            st.session_state.results = []
            go("rooms")

    with b:

        if st.button("Back to Home", use_container_width=True):
            st.session_state.uploaded_images = []
            st.session_state.results = []
            go("home")

    footer()


# =========================================================
# EXPLORE IDEAS PAGE
# =========================================================

elif st.session_state.page == "explore":

    header()

    page_heading(
        "Explore Design Ideas",
        "Discover different styles and find inspiration for your space."
    )

    ideas = [
        {
            "name": "Modern",
            "description": "Clean lines, modern furniture and elegant details.",
            "image": "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=900&q=85"
        },
        {
            "name": "Minimalist",
            "description": "Simple spaces with a calm and uncluttered feel.",
            "image": "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=900&q=85"
        },
        {
            "name": "Japandi",
            "description": "A blend of natural textures and simple design.",
            "image": "https://images.unsplash.com/photo-1616486029423-aaa4789e8c9a?auto=format&fit=crop&w=900&q=85"
        },
        {
            "name": "Scandinavian",
            "description": "Bright spaces, natural materials and soft tones.",
            "image": "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=900&q=85"
        },
        {
            "name": "Luxury",
            "description": "Sophisticated details and a refined atmosphere.",
            "image": "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?auto=format&fit=crop&w=900&q=85"
        },
        {
            "name": "Cozy",
            "description": "Warm lighting, comfortable furniture and soft colours.",
            "image": "https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?auto=format&fit=crop&w=900&q=85"
        }
    ]

    columns = st.columns(3)

    for i, idea in enumerate(ideas):

        with columns[i % 3]:

            st.image(
                idea["image"],
                use_container_width=True
            )

            st.markdown(
                f"""
                <div class="card">
                    <h3>{idea['name']}</h3>
                    <p>{idea['description']}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                f"Try {idea['name']} Style",
                key=f"idea_{i}",
                use_container_width=True
            ):

                st.session_state.mode = "custom_design"
                st.session_state.custom_style = idea["name"]
                go("rooms")

    st.write("")

    if st.button("← Back to Modes"):
        go("modes")

    footer()

