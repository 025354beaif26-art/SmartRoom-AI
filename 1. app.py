
import streamlit as st
import requests
import io
import base64
import textwrap
from PIL import Image
from ai_engine import predict_room_condition

# =====================================================
# SMARTROOM AI
# =====================================================

st.set_page_config(
    page_title="SmartRoom AI | Your Space, Your Style",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =====================================================
# SESSION STATE
# =====================================================

DEFAULTS = {
    "page": "home",
    "selected_room": "Bedroom",
    "images_to_analyze": []
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


def go(page):
    st.session_state.page = page
    st.rerun()


def render_html(content):
    st.html(textwrap.dedent(content).strip())


# =====================================================
# WEBSITE DESIGN
# =====================================================

render_html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --cream: #f7f5ef;
    --paper: #fffefa;
    --sage: #74816d;
    --dark: #283027;
    --muted: #777b70;
    --line: #e7e4da;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: var(--cream);
    color: var(--dark);
}

[data-testid="stHeader"] {
    background: rgba(247,245,239,0.95);
}

.block-container {
    max-width: 1200px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}

h1, h2, h3 {
    color: var(--dark);
    letter-spacing: -0.035em;
}

h1 {
    font-family: 'Playfair Display', serif;
}

p, label {
    color: #555b51;
}

.brand {
    font-size: 1.3rem;
    font-weight: 800;
    color: var(--dark);
    letter-spacing: -0.05em;
}

.brand span {
    color: var(--sage);
}

.navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.5rem 0 1.2rem;
    margin-bottom: 1.8rem;
    border-bottom: 1px solid var(--line);
}

.nav-links {
    color: #687064;
    font-size: 0.88rem;
    font-weight: 600;
}

.hero {
    min-height: 440px;
    border-radius: 26px;
    overflow: hidden;
    padding: clamp(2rem, 5vw, 4rem);
    display: flex;
    flex-direction: column;
    justify-content: center;
    background:
    linear-gradient(90deg,
        rgba(24,32,25,0.82) 0%,
        rgba(24,32,25,0.55) 48%,
        rgba(24,32,25,0.05) 100%),
    url("https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1800&q=85")
    center/cover;
    margin-bottom: 1.5rem;
}

.hero-tag {
    color: #e2e9d9;
    font-size: 0.76rem;
    font-weight: 800;
    letter-spacing: 0.17em;
    margin-bottom: 1.2rem;
}

.hero-title {
    font-family: 'Playfair Display', serif;
    color: #fffefa;
    font-size: clamp(2.7rem, 6vw, 5rem);
    line-height: 1.08;
    max-width: 650px;
    letter-spacing: -0.045em;
    margin-bottom: 1rem;
}

.hero-copy {
    color: #f0f0e9;
    font-size: 1.03rem;
    line-height: 1.7;
    max-width: 510px;
}

.section-kicker {
    color: var(--sage);
    font-size: 0.75rem;
    font-weight: 800;
    letter-spacing: 0.15em;
    text-transform: uppercase;
}

.section-heading {
    font-family: 'Playfair Display', serif;
    font-size: clamp(2rem, 4vw, 2.8rem);
    color: var(--dark);
    margin: 0.5rem 0;
}

.section-copy {
    color: var(--muted);
    line-height: 1.7;
    margin-bottom: 1.2rem;
}

.feature-card {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 1.3rem;
    min-height: 160px;
}

.feature-icon {
    font-size: 1.7rem;
    margin-bottom: 0.7rem;
}

.feature-title {
    font-weight: 800;
    font-size: 1rem;
    color: var(--dark);
    margin-bottom: 0.4rem;
}

.feature-copy {
    color: var(--muted);
    font-size: 0.88rem;
    line-height: 1.6;
}

.soft-panel {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 20px;
    padding: 1.4rem;
}

.result-label {
    color: var(--sage);
    font-size: 0.76rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}

.footer {
    border-top: 1px solid var(--line);
    margin-top: 3rem;
    padding-top: 1.2rem;
    color: #858980;
    font-size: 0.82rem;
}

div.stButton > button,
div.stDownloadButton > button {
    border-radius: 999px;
    border: 1px solid #65745f;
    background: #65745f;
    color: white;
    font-weight: 700;
    padding: 0.6rem 1.3rem;
    min-height: 2.7rem;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover {
    background: #52634f;
    border-color: #52634f;
    color: white;
}

div[data-testid="stFileUploader"] {
    background: var(--paper);
    border: 1px dashed #c9cec1;
    border-radius: 16px;
    padding: 0.7rem;
}

div[data-testid="stSelectbox"] > div > div {
    border-radius: 12px;
}

[data-testid="stImage"] img {
    border-radius: 15px;
}

.stAlert {
    border-radius: 14px;
}

@media(max-width:700px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero {
        min-height: 360px;
        border-radius: 18px;
    }
}
</style>
""")


# =====================================================
# HEADER AND FOOTER
# =====================================================

def header(active="Home"):
    render_html(f"""
    <div class="navbar">
        <div class="brand">🏡 SmartRoom <span>AI</span></div>
        <div class="nav-links">
            ANALYZE · ORGANIZE · REFRESH
        </div>
    </div>
    """)


def footer():
    render_html("""
    <div class="footer">
        <b>SmartRoom AI</b> · Your Room, Your Rules.
        <span style="float:right">
            Same room. Better look.
        </span>
    </div>
    """)


# =====================================================
# HOMEPAGE
# =====================================================

if st.session_state.page == "home":

    header("Home")

    render_html("""
    <div class="hero">
        <div class="hero-tag">AI-POWERED INTERIOR & ROOM ORGANIZER</div>

        <div class="hero-title">
            Your Space.<br>
            Your Style.
        </div>

        <div class="hero-copy">
            Discover a smarter way to organize and refresh your room.
            Analyze your space, get helpful suggestions and explore
            beautiful room design possibilities.
        </div>
    </div>
    """)

    if st.button("✨ Start Designing →", type="primary"):
        go("select")

    st.markdown(" ")

    render_html("""
    <div class="section-kicker">FIND YOUR INSPIRATION</div>
    <div class="section-heading">Explore Your Space</div>
    <div class="section-copy">
        Every room has the potential to feel more organized and beautiful.
    </div>
    """)

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.image(
            "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=800&q=80",
            use_container_width=True
        )
        st.markdown("**Bedroom**")
        st.caption("Create a calm and comfortable space.")

    with col2:
        st.image(
            "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=800&q=80",
            use_container_width=True
        )
        st.markdown("**Living Room**")
        st.caption("Make your living space feel welcoming.")

    with col3:
        st.image(
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&w=800&q=80",
            use_container_width=True
        )
        st.markdown("**Study & Office**")
        st.caption("Build a neat and inspiring workspace.")

    st.markdown("---")

    render_html("""
    <div class="section-kicker">WHAT SMARTROOM AI DOES</div>
    <div class="section-heading">A smarter room experience</div>

    <div class="feature-grid">
        <div class="feature-card">
            <div class="feature-icon">🧠</div>
            <div class="feature-title">AI Room Analysis</div>
            <div class="feature-copy">
                Analyze your room and identify its current condition.
            </div>
        </div>

        <div class="feature-card">
            <div class="feature-icon">💡</div>
            <div class="feature-title">Smart Suggestions</div>
            <div class="feature-copy">
                Get practical ideas to organize your existing space.
            </div>
        </div>

        <div class="feature-card">
            <div class="feature-icon">✨</div>
            <div class="feature-title">AI Clean-up Preview</div>
            <div class="feature-copy">
                Preview a cleaner version while trying to preserve
                your original room.
            </div>
        </div>
    </div>
    """)

    st.markdown(" ")

    if st.button("Explore SmartRoom AI →"):
        go("select")

    footer()


# =====================================================
# ROOM SELECTION
# =====================================================

elif st.session_state.page == "select":

    header("Choose a space")

    st.markdown(
        '<div class="section-kicker">STEP 01 · YOUR SPACE</div>',
        unsafe_allow_html=True
    )

    st.title("Which room would you like to organize?")
    st.write("Choose the room you want SmartRoom AI to analyze.")

    room_options = [
        "Bedroom", "Living Room", "Kitchen", "Classroom",
        "Study Room", "Office", "Dining Room", "Kids Room",
        "Bathroom", "Hotel Room", "Shop", "Other"
    ]

    current = st.session_state.selected_room
    default_index = (
        room_options.index(current)
        if current in room_options else 0
    )

    room = st.selectbox(
        "Select your room type",
        room_options,
        index=default_index
    )

    if room == "Other":
        room = st.text_input("Enter your space type")

    left, right = st.columns([1, 5])

    with left:
        if st.button("← Home"):
            go("home")

    with right:
        if st.button("Continue →", type="primary"):
            if str(room).strip():
                st.session_state.selected_room = str(room).strip()
                go("upload")
            else:
                st.warning("Please enter your space type.")

    footer()


# =====================================================
# IMAGE UPLOAD
# =====================================================

elif st.session_state.page == "upload":

    header("Upload photos")

    st.markdown(
        '<div class="section-kicker">STEP 02 · ADD YOUR PHOTO</div>',
        unsafe_allow_html=True
    )

    st.title("Show us your space")
    st.write(f"Selected space: **{st.session_state.selected_room}**")

    st.info(
        "For the clearest analysis, use a well-lit photo "
        "where most of the room is visible."
    )

    uploaded_images = st.file_uploader(
        "Choose one or more room pictures",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True
    )

    if uploaded_images:
        preview_cols = st.columns(min(3, len(uploaded_images)))

        for i, img in enumerate(uploaded_images):
            with preview_cols[i % len(preview_cols)]:
                st.image(
                    img,
                    caption=img.name,
                    use_container_width=True
                )

    st.markdown("#### Or take a picture")
    camera_image = st.camera_input("Use your camera")

    left, right = st.columns([1, 5])

    with left:
        if st.button("← Back"):
            go("select")

    with right:
        if st.button("Analyze my room →", type="primary"):

            images_to_analyze = []

            for img in uploaded_images or []:
                try:
                    img.seek(0)
                    images_to_analyze.append(
                        (img.name, Image.open(img).convert("RGB"))
                    )
                except Exception:
                    st.warning(
                        f"Could not read {img.name}. Try another image."
                    )

            if camera_image:
                try:
                    images_to_analyze.append(
                        (
                            "Camera Picture",
                            Image.open(camera_image).convert("RGB")
                        )
                    )
                except Exception:
                    st.warning("Could not read the camera picture.")

            if not images_to_analyze:
                st.warning(
                    "Please upload or capture at least one room picture."
                )
            else:
                st.session_state.images_to_analyze = images_to_analyze
                go("analysis")

    footer()


# =====================================================
# ANALYSIS AND AI CLEAN-UP
# =====================================================

elif st.session_state.page == "analysis":

    header("AI room studio")

    st.markdown(
        '<div class="section-kicker">STEP 03 · ANALYSIS & CLEAN-UP</div>',
        unsafe_allow_html=True
    )

    st.title("Your room analysis")

    room_type = st.session_state.selected_room
    st.write(f"Space selected: **{room_type}**")

    if not st.session_state.images_to_analyze:
        st.warning("No room pictures found. Please upload a picture first.")
        if st.button("Go to image upload"):
            go("upload")

    for index, (image_name, image) in enumerate(
        st.session_state.images_to_analyze
    ):

        st.markdown("---")
        st.subheader(f"Room photo {index + 1}: {image_name}")

        image_col, analysis_col = st.columns(
            [1.05, 0.95],
            gap="large"
        )

        with image_col:
            st.image(
                image,
                caption="Original room",
                use_container_width=True
            )

        with analysis_col:

            with st.spinner("Analyzing room condition..."):

                try:
                    condition, condition_confidence = (
                        predict_room_condition(image)
                    )

                    st.markdown(
                        '<div class="result-label">ROOM CONDITION</div>',
                        unsafe_allow_html=True
                    )

                    if condition == "Messy":

                        st.warning(
                            f"Messy · {condition_confidence}% model score"
                        )

                        st.write(
                            "Your room may benefit from a little organization."
                        )

                        tips = [
                            "Arrange scattered items in their proper places.",
                            "Keep floors and walking areas clear.",
                            "Organize shelves and storage spaces.",
                            "Put loose belongings neatly in their usual places."
                        ]

                    elif condition == "Clean":

                        st.success(
                            f"Clean · {condition_confidence}% model score"
                        )

                        st.write(
                            "Your room appears organized. Keep it tidy "
                            "with small daily organization habits."
                        )

                        tips = [
                            "Keep frequently used items in their usual places.",
                            "Keep floors and walking areas clear.",
                            "Straighten bedding and cushions when needed.",
                            "Return loose belongings after use."
                        ]

                    else:

                        st.info(
                            "Uncertain · Try a clearer, well-lit room photo."
                        )

                        tips = [
                            "Try another photo showing more of the room "
                            "in good lighting."
                        ]

                    st.markdown("#### Smart suggestions")

                    for tip in tips:
                        st.write(f"• {tip}")

                    st.caption(
                        "AI results are estimates and may vary with lighting, "
                        "image quality and training examples."
                    )

                except Exception as error:
                    st.error("Room analysis could not be completed.")
                    st.exception(error)

        render_html("""
        <div class="soft-panel">
            <div class="result-label">SAME ROOM, BETTER LOOK</div>
        </div>
        """)

        st.subheader("AI clean-up preview")

        st.write(
            "Generate a tidier version of this photo. SmartRoom AI will "
            "try to preserve the original room, furniture, colours and layout."
        )

        if st.button(
            "✨ Clean & Organize My Room",
            key=f"redesign_{index}",
            type="primary"
        ):

            try:

                worker_url = st.secrets["WORKER_URL"]
                app_secret = st.secrets["APP_SECRET"]

                resized_image = image.copy().convert("RGB")
                resized_image.thumbnail((500, 500))

                image_buffer = io.BytesIO()

                resized_image.save(
                    image_buffer,
                    format="JPEG",
                    quality=85
                )

                image_bytes = image_buffer.getvalue()

                with st.spinner(
                    "AI is preparing your room clean-up preview..."
                ):

                    response = requests.post(
                        worker_url,
                        headers={"x-app-key": app_secret},
                        files={
                            "image": (
                                "room.jpg",
                                image_bytes,
                                "image/jpeg"
                            )
                        },
                        data={
                            "room_type": room_type
                        },
                        timeout=180
                    )

                if response.status_code != 200:

                    st.error("AI clean-up service returned an error.")
                    st.code(response.text[:1000])

                else:

                    result = response.json()

                    if result.get("success") and result.get("image"):

                        image_data = result["image"]

                        if image_data.startswith("data:"):
                            image_data = image_data.split(",", 1)[1]

                        redesigned_image = base64.b64decode(image_data)

                        st.success(
                            "Your room clean-up preview is ready."
                        )

                        before, after = st.columns(2, gap="medium")

                        with before:
                            st.markdown("**BEFORE · ORIGINAL ROOM**")
                            st.image(
                                image,
                                use_container_width=True
                            )

                        with after:
                            st.markdown("**AFTER · CLEAN-UP PREVIEW**")
                            st.image(
                                redesigned_image,
                                use_container_width=True
                            )

                        st.download_button(
                            "↓ Download clean room image",
                            data=redesigned_image,
                            file_name="SmartRoom_AI_Clean_Room.png",
                            mime="image/png",
                            key=f"download_{index}"
                        )

                        st.caption(
                            "AI-generated previews may make small visual "
                            "changes. Compare with your original photo."
                        )

                    else:

                        st.error(
                            result.get(
                                "error",
                                "Image generation was unsuccessful."
                            )
                        )

            except requests.RequestException as error:

                st.error(
                    "Could not connect to the AI clean-up service."
                )
                st.caption(str(error))

            except Exception as error:

                st.error(
                    "Clean-up preview could not be completed. "
                    "Check the service settings."
                )
                st.caption(str(error))

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        if st.button("＋ Upload more photos"):
            go("upload")

    with right:
        if st.button("⌂ Back to home"):
            go("home")

    footer()
