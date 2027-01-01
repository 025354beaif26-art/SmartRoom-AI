
import streamlit as st
import requests
import io
import base64
from PIL import Image
from ai_engine import predict_room_condition

# =====================================================
# SMARTROOM AI - COMPLETE APPLICATION
# =====================================================

st.set_page_config(
    page_title="SmartRoom AI | Your Space, Your Style",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- SESSION STATE ----------------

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


# ---------------- CSS DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f5f3ed;
    color: #29382f;
}

#MainMenu, footer, header {
    visibility: hidden;
}

.block-container {
    padding-top: 1.4rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

.brand {
    font-family: 'Playfair Display', serif;
    font-size: 27px;
    font-weight: 700;
    color: #29382f;
}

.nav-text {
    text-align: right;
    color: #65766b;
    font-size: 12px;
    letter-spacing: 2px;
    padding-top: 12px;
}

.page-title {
    font-family: 'Playfair Display', serif;
    font-size: 42px;
    text-align: center;
    color: #29382f;
    margin-top: 20px;
    margin-bottom: 8px;
}

.page-subtitle {
    text-align: center;
    color: #778078;
    font-size: 15px;
    margin-bottom: 32px;
}

.home-screen {
    min-height: 83vh;
    border-radius: 22px;
    background-image:
      linear-gradient(90deg, rgba(15,25,20,.75), rgba(15,25,20,.15)),
      url("https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=2200&q=90");
    background-size: cover;
    background-position: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 65px;
    color: white;
}

.home-screen h1 {
    font-family: 'Playfair Display', serif;
    font-size: 64px;
    line-height: 1.15;
    max-width: 650px;
    color: white;
}

.home-screen p {
    color: #f0f0eb;
    font-size: 17px;
    max-width: 520px;
    line-height: 1.8;
}

.mode-card, .room-card {
    background: white;
    border: 1px solid #e7e5dc;
    border-radius: 17px;
    overflow: hidden;
    margin-bottom: 8px;
    transition: .25s ease;
}

.mode-card:hover, .room-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 30px rgba(37,54,43,.12);
}

.mode-card img, .room-card img {
    width: 100%;
    height: 190px;
    object-fit: cover;
}

.card-content {
    padding: 17px;
}

.card-content h3 {
    font-family: 'Playfair Display', serif;
    font-size: 21px;
    color: #293a30;
    margin: 0 0 7px 0;
}

.card-content p {
    color: #778078;
    font-size: 13px;
    min-height: 42px;
    line-height: 1.5;
}

.selected-room {
    border: 2px solid #758b72;
    box-shadow: 0 0 0 3px rgba(117,139,114,.12);
}

.section-box {
    background: white;
    border: 1px solid #e7e5dc;
    padding: 22px;
    border-radius: 15px;
    margin: 15px 0;
}

.result-box {
    background: #e9eee7;
    padding: 17px;
    border-radius: 12px;
    color: #304637;
    margin: 12px 0;
}

div.stButton > button {
    background: #536b58;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 20px;
    font-weight: 600;
    width: 100%;
    transition: .2s;
}

div.stButton > button:hover {
    background: #354d3b;
    color: white;
    border: none;
}

div[data-testid="stFileUploader"] {
    background: white;
    padding: 15px;
    border: 1px dashed #aab5a7;
    border-radius: 13px;
}

.small-note {
    color: #7b817b;
    font-size: 12px;
    text-align: center;
    margin-top: 35px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- COMMON FUNCTIONS ----------------

def header():
    left, right = st.columns([1, 1])

    with left:
        st.markdown(
            '<div class="brand">SmartRoom AI</div>',
            unsafe_allow_html=True
        )

    with right:
        st.markdown(
            '<div class="nav-text">ANALYZE · ORGANIZE · REFRESH</div>',
            unsafe_allow_html=True
        )

    st.markdown("---")


def go(page):
    st.session_state.page = page
    st.rerun()


def page_heading(title, subtitle):
    st.markdown(
        f'<div class="page-title">{title}</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True
    )


def footer():
    st.markdown("""
    <div class="small-note">
        SmartRoom AI · Analyze. Organize. Refresh.<br>
        Same room. Cleaner space.
    </div>
    """, unsafe_allow_html=True)


# ---------------- ROOM IMAGE DATA ----------------

rooms = [
    ("Bedroom", "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?w=700"),
    ("Living Room", "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?w=700"),
    ("Kitchen", "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=700"),
    ("Study Room", "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=700"),
    ("Dining Room", "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?w=700"),
    ("Kids Room", "https://images.unsplash.com/photo-1617104678098-de229db51175?w=700"),
    ("Office", "https://images.unsplash.com/photo-1497366811353-6870744d04b2?w=700"),
    ("Bathroom", "https://images.unsplash.com/photo-1620626011761-996317b8d101?w=700"),
    ("Classroom", "https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=700"),
    ("Hotel Room", "https://images.unsplash.com/photo-1611892440504-42a792e24d32?w=700"),
    ("Shop", "https://images.unsplash.com/photo-1604719312566-8912e9c8a213?w=700"),
    ("Other", "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=700")
]


# ---------------- AI IMAGE GENERATION ----------------

def generate_room_image(image, index):

    try:
        image_bytes = io.BytesIO()
        image.save(image_bytes, format="JPEG", quality=90)
        image_bytes.seek(0)

        worker_url = st.secrets["WORKER_URL"]
        app_secret = st.secrets["APP_SECRET"]

        data = {
            "room_type": st.session_state.selected_room,
            "mode": st.session_state.mode,
            "style": st.session_state.custom_style,
            "color": st.session_state.custom_color,
            "lighting": st.session_state.custom_lighting,
            "permission": st.session_state.permission,
            "instructions": st.session_state.instructions
        }

        files = {
            "image": (
                f"room_{index}.jpg",
                image_bytes,
                "image/jpeg"
            )
        }

        response = requests.post(
            worker_url,
            headers={"x-app-key": app_secret},
            data=data,
            files=files,
            timeout=180
        )

        response.raise_for_status()
        result = response.json()

        if not result.get("success") or not result.get("image"):
            return None, "AI did not return an image."

        generated = base64.b64decode(result["image"])

        return Image.open(
            io.BytesIO(generated)
        ).convert("RGB"), None

    except Exception as e:
        return None, str(e)


# =====================================================
# PAGE 1 - HOME
# =====================================================

if st.session_state.page == "home":

    st.markdown("""
    <div class="home-screen">
        <div style="font-size:13px;letter-spacing:4px;margin-bottom:20px;">
            SMART INTERIOR EXPERIENCE
        </div>
        <h1>Your Space.<br>Your Style.</h1>
        <p>
            Transform your room with AI. Analyze your space,
            organize your surroundings and explore beautiful
            interior design ideas.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    _, center, _ = st.columns([1, 1, 1])

    with center:
        if st.button("Start Designing →"):
            go("modes")

    footer()


# =====================================================
# PAGE 2 - MODE SELECTION
# =====================================================

elif st.session_state.page == "modes":

    header()

    page_heading(
        "How would you like to transform your space?",
        "Choose an experience to get started."
    )

    modes = [
        {
            "id": "auto_clean",
            "title": "Auto Clean",
            "description": "Let AI identify clutter and create a cleaner version of your room.",
            "image": "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?w=900"
        },
        {
            "id": "custom_design",
            "title": "Custom Design",
            "description": "Choose your style, colours, lighting and design preferences.",
            "image": "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?w=900"
        },
        {
            "id": "explore",
            "title": "Explore Ideas",
            "description": "Discover different interior styles and get inspiration.",
            "image": "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=900"
        }
    ]

    columns = st.columns(3)

    for col, item in zip(columns, modes):

        with col:

            st.markdown(f"""
            <div class="mode-card">
                <img src="{item['image']}">
                <div class="card-content">
                    <h3>{item['title']}</h3>
                    <p>{item['description']}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if st.button(
                "Select Mode →",
                key="mode_" + item["id"]
            ):

                if item["id"] == "explore":
                    go("explore")

                else:
                    st.session_state.mode = item["id"]
                    go("rooms")

    st.write("")

    if st.button("← Back to Home"):
        go("home")

    footer()


# =====================================================
# PAGE 3 - ROOM SELECTION
# =====================================================

elif st.session_state.page == "rooms":

    header()

    page_heading(
        "Choose Your Room",
        "Select the space you want to transform."
    )

    columns = st.columns(4)

    for i, (room, photo) in enumerate(rooms):

        with columns[i % 4]:

            selected_class = (
                "selected-room"
                if st.session_state.selected_room == room
                else ""
            )

            st.markdown(f"""
            <div class="room-card {selected_class}">
                <img src="{photo}">
                <div class="card-content">
                    <h3>{room}</h3>
                </div>
            </div>
            """, unsafe_allow_html=True)

            label = (
                "✓ Selected"
                if st.session_state.selected_room == room
                else "Select Room"
            )

            if st.button(label, key="room_" + room):
                st.session_state.selected_room = room
                st.rerun()

    if st.session_state.selected_room == "Other":

        st.session_state.other_room = st.text_input(
            "Enter your room type",
            value=st.session_state.other_room
        )

    st.write("")

    left, right = st.columns(2)

    with left:
        if st.button("← Back to Modes"):
            go("modes")

    with right:
        if st.button("Continue →"):

            if st.session_state.selected_room == "Other":

                if not st.session_state.other_room.strip():
                    st.warning("Please enter your room type.")

                else:
                    st.session_state.selected_room = (
                        st.session_state.other_room.strip()
                    )
                    go("upload")

            else:
                go("upload")

    footer()


# =====================================================
# PAGE 4 - UPLOAD AND CUSTOM SETTINGS
# =====================================================

elif st.session_state.page == "upload":

    header()

    page_heading(
        "Prepare Your Room",
        f"Selected room: {st.session_state.selected_room}"
    )

    # Custom settings
    if st.session_state.mode == "custom_design":

        st.markdown("### Personalize Your Design")

        left, right = st.columns(2)

        with left:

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
                index=0
            )

            st.session_state.custom_color = st.selectbox(
                "Colour Theme",
                [
                    "Sage Green",
                    "Warm Beige",
                    "White",
                    "Pastel"
                ],
                index=1
            )

        with right:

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
            "Your Design Instructions",
            placeholder="Example: Make my bedroom cozy with soft lighting and beautiful decor."
        )

        st.divider()

    # Upload cards
    st.markdown("### Add Your Room Picture")

    upload_col, camera_col = st.columns(2)

    with upload_col:

        st.markdown("""
        <div class="section-box">
            <h3>Upload a Picture</h3>
            <p style="color:#778078;">
                Choose a picture of your room from your device.
            </p>
        </div>
        """, unsafe_allow_html=True)

        uploaded_files = st.file_uploader(
            "Choose room pictures",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=True
        )

    with camera_col:

        st.markdown("""
        <div class="section-box">
            <h3>Use Your Camera</h3>
            <p style="color:#778078;">
                Capture a picture of your room directly.
            </p>
        </div>
        """, unsafe_allow_html=True)

        camera_file = st.camera_input("Take a room picture")

    if uploaded_files:

        st.session_state.uploaded_images = uploaded_files

    if camera_file:

        st.session_state.uploaded_images = [camera_file]

    # Preview
    if st.session_state.uploaded_images:

        st.markdown("### Picture Preview")

        preview_columns = st.columns(3)

        for i, file in enumerate(st.session_state.uploaded_images):

            try:
                image = Image.open(file).convert("RGB")

                with preview_columns[i % 3]:

                    st.image(
                        image,
                        caption=f"Room Picture {i+1}",
                        use_container_width=True
                    )

            except Exception:
                st.warning("A selected image could not be opened.")

    else:

        st.info("No picture selected yet. Upload an image or use your camera.")

    st.write("")

    left, right = st.columns(2)

    with left:

        if st.button("← Change Room"):
            go("rooms")

    with right:

        if st.button("Analyze My Room →"):

            if not st.session_state.uploaded_images:

                st.warning("Please upload or capture a picture first.")

            else:
                go("analysis")

    footer()


# =====================================================
# PAGE 5 - AI ANALYSIS
# =====================================================

elif st.session_state.page == "analysis":

    header()

    page_heading(
        "AI Room Analysis",
        "Your room is ready for intelligent analysis."
    )

    st.markdown("""
    <div class="section-box">
        <h3>What SmartRoom AI does</h3>
        <p>01 · Analyze room condition using the trained AI model.</p>
        <p>02 · Identify whether the room appears clean or messy.</p>
        <p>03 · Generate an AI room image based on the selected mode.</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    if st.button("Start AI Analysis"):

        st.session_state.results = []

        progress = st.progress(0)
        status = st.empty()

        total = len(st.session_state.uploaded_images)

        for i, file in enumerate(st.session_state.uploaded_images):

            status.write(
                f"Analyzing room picture {i+1} of {total}..."
            )

            try:

                original = Image.open(file).convert("RGB")

                prediction = predict_room_condition(original)

                if isinstance(prediction, (tuple, list)):

                    condition = str(prediction[0])

                    confidence = (
                        float(prediction[1])
                        if len(prediction) > 1
                        else None
                    )

                else:

                    condition = str(prediction)
                    confidence = None

                status.write(
                    f"Generating AI result for picture {i+1}..."
                )

                redesigned, error = generate_room_image(
                    original,
                    i
                )

                st.session_state.results.append({
                    "original": original,
                    "condition": condition,
                    "confidence": confidence,
                    "redesigned": redesigned,
                    "error": error
                })

            except Exception as e:

                st.session_state.results.append({
                    "original": None,
                    "condition": "Unable to analyze",
                    "confidence": None,
                    "redesigned": None,
                    "error": str(e)
                })

            progress.progress((i + 1) / total)

        status.success("Processing completed.")

        go("results")

    if st.button("← Back to Pictures"):
        go("upload")

    footer()


# =====================================================
# PAGE 6 - RESULTS
# =====================================================

elif st.session_state.page == "results":

    header()

    page_heading(
        "Your Room Results",
        "Review your AI room analysis and generated image."
    )

    if not st.session_state.results:

        st.warning("No results found. Please analyze your room first.")

        if st.button("Go to Upload"):
            go("upload")

    for i, result in enumerate(st.session_state.results):

        st.markdown(f"### Room Picture {i+1}")

        if result["original"] is not None:

            st.markdown(
                f'<div class="result-box"><b>Room Condition:</b> {result["condition"]}</div>',
                unsafe_allow_html=True
            )

            if result["confidence"] is not None:

                st.caption(
                    f"Model score: {result['confidence']:.1%}"
                )

            if result["redesigned"] is not None:

                before, after = st.columns(2)

                with before:

                    st.markdown("**Before**")

                    st.image(
                        result["original"],
                        use_container_width=True
                    )

                with after:

                    st.markdown("**AI Result**")

                    st.image(
                        result["redesigned"],
                        use_container_width=True
                    )

                output = io.BytesIO()

                result["redesigned"].save(
                    output,
                    format="PNG"
                )

                st.download_button(
                    "Download AI Room Image",
                    data=output.getvalue(),
                    file_name=f"SmartRoom_AI_Result_{i+1}.png",
                    mime="image/png",
                    key=f"download_{i}"
                )

            else:

                st.warning(
                    "AI image generation was unsuccessful. "
                    "Room analysis is still available."
                )

                if result["error"]:
                    st.caption(result["error"])

        else:

            st.error(result["error"])

        st.divider()

    if st.button("Design Another Room"):

        st.session_state.uploaded_images = []
        st.session_state.results = []
        st.session_state.selected_room = "Bedroom"
        st.session_state.mode = "auto_clean"
        st.session_state.other_room = ""

        go("modes")

    footer()


# =====================================================
# PAGE 7 - EXPLORE IDEAS
# =====================================================

elif st.session_state.page == "explore":

    header()

    page_heading(
        "Explore Design Ideas",
        "Discover beautiful styles for your dream space."
    )

    ideas = [
        (
            "Modern",
            "Clean lines and contemporary interiors.",
            "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?w=900"
        ),
        (
            "Minimalist",
            "Simple spaces with less visual clutter.",
            "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=900"
        ),
        (
            "Japandi",
            "A peaceful mix of Japanese and Scandinavian design.",
            "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?w=900"
        ),
        (
            "Scandinavian",
            "Natural light, wood and soft neutral tones.",
            "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?w=900"
        ),
        (
            "Luxury",
            "Elegant finishes and refined details.",
            "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?w=900"
        ),
        (
            "Cozy",
            "Warm, comfortable and welcoming interiors.",
            "https://images.unsplash.com/photo-1616486029423-aaa4789e8c9a?w=900"
        )
    ]

    columns = st.columns(3)

    for i, idea in enumerate(ideas):

        with columns[i % 3]:

            st.markdown(f"""
            <div class="mode-card">
                <img src="{idea[2]}">
                <div class="card-content">
                    <h3>{idea[0]}</h3>
                    <p>{idea[1]}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    if st.button("← Back to Modes"):
        go("modes")

    footer()
