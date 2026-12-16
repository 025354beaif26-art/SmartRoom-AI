
import streamlit as st
import requests
import io
import base64
import textwrap
from PIL import Image
from ai_engine import predict_room_condition

# =========================================================
# SMARTROOM AI - PROFESSIONAL STREAMLIT WEBSITE
# =========================================================

st.set_page_config(
    page_title="SmartRoom AI | Smart Interior Designer",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =========================================================
# SESSION STATE
# =========================================================

DEFAULTS = {
    "page": "home",
    "selected_room": "Bedroom",
    "images_to_analyze": [],
    "design_style": "Modern"
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# HTML RENDERING HELPER
# =========================================================

def render_html(content):
    st.markdown(
        textwrap.dedent(content).strip(),
        unsafe_allow_html=True
    )


# =========================================================
# PROFESSIONAL WEBSITE STYLING
# =========================================================

render_html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

:root {
    --ink: #20231f;
    --muted: #6d7169;
    --cream: #f6f4ee;
    --paper: #fffefa;
    --sage: #74816d;
    --sage-dark: #52634f;
    --line: #e8e5dc;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f6f4ee;
    color: var(--ink);
}

[data-testid="stHeader"] {
    background: rgba(246,244,238,0.92);
}

.block-container {
    max-width: 1180px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}

h1, h2, h3 {
    color: #20231f;
    letter-spacing: -0.03em;
}

h1 {
    font-family: 'Playfair Display', serif;
}

p, label {
    color: #454a42;
}

.brand {
    font-size: 1.2rem;
    font-weight: 800;
    letter-spacing: -0.04em;
    color: #20231f;
}

.brand span {
    color: #74816d;
}

.topline {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.3rem 0 1.15rem 0;
    border-bottom: 1px solid #e8e5dc;
    margin-bottom: 2rem;
}

.navhint {
    color: #777c73;
    font-size: 0.88rem;
}

.hero {
    background: linear-gradient(
        115deg,
        #e8e9df 0%,
        #f0eee5 54%,
        #e5e8df 100%
    );
    border: 1px solid #e1e2d8;
    border-radius: 28px;
    padding: clamp(2rem, 5vw, 4.5rem);
    min-height: 350px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    margin-bottom: 1.5rem;
}

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(2.5rem, 5vw, 4.5rem);
    line-height: 1.08;
    letter-spacing: -0.045em;
    color: #20231f;
    max-width: 760px;
    margin: 0 0 1rem 0;
}

.hero-copy {
    color: #60675d;
    font-size: 1.08rem;
    max-width: 610px;
    line-height: 1.7;
}

.pill {
    display: inline-block;
    border: 1px solid #d5d9ce;
    background: #f9faf5;
    border-radius: 999px;
    padding: 0.42rem 0.8rem;
    color: #53634e;
    font-size: 0.78rem;
    font-weight: 700;
    margin-bottom: 1rem;
    width: fit-content;
}

.section-kicker {
    color: #74816d;
    font-size: 0.75rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.15em;
}

.feature-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
    margin-top: 15px;
}

.feature-card {
    background: #fffefa;
    border: 1px solid #e8e5dc;
    border-radius: 18px;
    padding: 1.25rem;
    min-height: 145px;
}

.feature-icon {
    font-size: 1.6rem;
    margin-bottom: 0.55rem;
}

.feature-title {
    font-weight: 800;
    color: #252a23;
    margin-bottom: 0.35rem;
}

.feature-copy {
    color: #73786f;
    font-size: 0.9rem;
    line-height: 1.55;
}

.soft-panel {
    background: #fffefa;
    border: 1px solid #e8e5dc;
    border-radius: 20px;
    padding: 1.4rem;
}

.result-label {
    color: #74816d;
    font-size: 0.76rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.12em;
}

.footer {
    border-top: 1px solid #e8e5dc;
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
    padding: 0.58rem 1.25rem;
    min-height: 2.7rem;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover {
    border-color: #52634f;
    background: #52634f;
    color: white;
}

div[data-testid="stFileUploader"] {
    background: #fffefa;
    border: 1px dashed #c9cec1;
    border-radius: 16px;
    padding: 0.7rem;
}

div[data-testid="stSelectbox"] > div > div {
    border-radius: 12px;
}

[data-testid="stImage"] img {
    border-radius: 14px;
}

.stAlert {
    border-radius: 14px;
}

@media (max-width: 700px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero {
        border-radius: 20px;
        min-height: 300px;
    }

    .feature-grid {
        grid-template-columns: 1fr;
    }

    .navhint {
        font-size: 0.7rem;
    }
}

</style>
""")


# =========================================================
# HEADER AND FOOTER
# =========================================================

def header(active="Home"):

    render_html(f"""
    <div class="topline">
        <div class="brand">🏠 <span>SmartRoom</span> AI</div>
        <div class="navhint">
            Your intelligent room design studio · {active}
        </div>
    </div>
    """)


def footer():

    render_html("""
    <div class="footer">
        <b>SmartRoom AI</b> · Analyze. Organize. Redesign.
        <span style="float:right">
            AI-assisted ideas for better spaces
        </span>
    </div>
    """)


def go(page):
    st.session_state.page = page
    st.rerun()


# =========================================================
# HOME PAGE
# =========================================================

if st.session_state.page == "home":

    header("Home")

    render_html("""
    <div class="hero">

        <div class="pill">
            ✨ AI-POWERED ROOM DESIGN
        </div>

        <div class="hero-title">
            Your Space.<br>
            Your Style.<br>
            A Smarter Design.
        </div>

        <div class="hero-copy">
            Discover the potential of your room with AI-powered
            room analysis, smart organization suggestions,
            and creative redesign ideas.
        </div>

    </div>
    """)

    if st.button(
        "✨ Start Designing →",
        type="primary"
    ):
        go("select")

    st.markdown("<br>", unsafe_allow_html=True)

    render_html("""
    <div class="section-kicker">
        YOUR SMART DESIGN STUDIO
    </div>

    <div class="feature-grid">

        <div class="feature-card">
            <div class="feature-icon">🧠</div>
            <div class="feature-title">AI Room Analysis</div>
            <div class="feature-copy">
                Understand your room's current condition.
            </div>
        </div>

        <div class="feature-card">
            <div class="feature-icon">💡</div>
            <div class="feature-title">Smart Suggestions</div>
            <div class="feature-copy">
                Discover practical organization ideas.
            </div>
        </div>

        <div class="feature-card">
            <div class="feature-icon">🎨</div>
            <div class="feature-title">AI Redesign</div>
            <div class="feature-copy">
                Explore beautiful new room concepts.
            </div>
        </div>

    </div>
    """)

    footer()


# =========================================================
# ROOM SELECTION
# =========================================================

elif st.session_state.page == "select":

    header("Choose a space")

    st.markdown(
        '<div class="section-kicker">STEP 01 · YOUR SPACE</div>',
        unsafe_allow_html=True
    )

    st.title("What would you like to refresh?")

    st.write(
        "Choose the type of room or space you want SmartRoom AI to analyze."
    )

    room_options = [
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

    current = st.session_state.selected_room

    default_index = (
        room_options.index(current)
        if current in room_options
        else 0
    )

    room = st.selectbox(
        "Select your room type",
        room_options,
        index=default_index
    )

    if room == "Other":

        room = st.text_input(
            "Enter your space type",
            value=""
        )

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


# =========================================================
# IMAGE UPLOAD
# =========================================================

elif st.session_state.page == "upload":

    header("Upload photos")

    st.markdown(
        '<div class="section-kicker">STEP 02 · ADD YOUR PHOTO</div>',
        unsafe_allow_html=True
    )

    st.title("Show us your space")

    st.write(
        f"Selected space: **{st.session_state.selected_room}**"
    )

    st.info(
        "For the clearest analysis, use a well-lit photo "
        "where most of the room is visible."
    )

    uploaded_images = st.file_uploader(
        "Choose one or more room pictures",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True,
        help="Supported formats: JPG, JPEG and PNG."
    )

    if uploaded_images:

        preview_cols = st.columns(
            min(3, len(uploaded_images))
        )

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

        if st.button(
            "Analyze my room →",
            type="primary"
        ):

            images_to_analyze = []

            for img in uploaded_images or []:

                try:

                    img.seek(0)

                    images_to_analyze.append(
                        (
                            img.name,
                            Image.open(img).convert("RGB")
                        )
                    )

                except Exception:

                    st.warning(
                        f"Could not read {img.name}. Please try another image."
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


# =========================================================
# ANALYSIS AND REDESIGN
# =========================================================

elif st.session_state.page == "analysis":

    header("AI room studio")

    st.markdown(
        '<div class="section-kicker">STEP 03 · ANALYSIS & REDESIGN</div>',
        unsafe_allow_html=True
    )

    st.title("Your room design studio")

    room_type = st.session_state.selected_room

    st.write(f"Space selected: **{room_type}**")

    design_styles = [
        "Modern",
        "Luxury",
        "Minimalist",
        "Simple",
        "Classic",
        "Scandinavian"
    ]

    current_style = st.session_state.design_style

    style_index = (
        design_styles.index(current_style)
        if current_style in design_styles
        else 0
    )

    design_style = st.selectbox(
        "Choose a redesign style",
        design_styles,
        index=style_index
    )

    st.session_state.design_style = design_style

    st.caption(
        "Your selected style will be used when you generate the redesign."
    )

    if not st.session_state.images_to_analyze:

        st.warning("No room pictures found. Please upload a picture first.")

        if st.button("Go to image upload"):
            go("upload")

    for index, (image_name, image) in enumerate(
        st.session_state.images_to_analyze
    ):

        st.markdown("---")

        st.subheader(
            f"Room photo {index + 1}: {image_name}"
        )

        image_col, analysis_col = st.columns(
            [1.05, 0.95],
            gap="large"
        )

        # ORIGINAL IMAGE

        with image_col:

            st.image(
                image,
                caption="Original room",
                use_container_width=True
            )

        # ROOM CONDITION ANALYSIS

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
                            "Remove unnecessary clutter where possible."
                        ]

                    elif condition == "Clean":

                        st.success(
                            f"Clean · {condition_confidence}% model score"
                        )

                        st.write(
                            "Your room appears organized. "
                            "Consider refreshing its look."
                        )

                        tips = [
                            "Try adding a decorative plant.",
                            "Use a coordinated colour palette.",
                            "Improve the atmosphere with suitable lighting.",
                            "Keep furniture placement comfortable and practical."
                        ]

                    else:

                        st.info(
                            "Uncertain · Try a clearer, well-lit room photo."
                        )

                        tips = [
                            "Try another photo showing more of the room in good lighting."
                        ]

                    st.markdown("#### Smart suggestions")

                    for tip in tips:
                        st.write(f"• {tip}")

                    st.caption(
                        "AI results are estimates and may vary with lighting, "
                        "image quality, and the examples used to train the model."
                    )

                except Exception as error:

                    st.error(
                        "Room analysis could not be completed."
                    )

                    st.exception(error)

        # AI DESIGN GENERATOR

        render_html("""
        <div class="soft-panel">
            <div class="result-label">AI DESIGN GENERATOR</div>
        </div>
        """)

        st.subheader("Imagine a refreshed version")

        st.write(
            f"Generate a **{design_style}** redesign concept "
            f"for this {room_type.lower()}."
        )

        if st.button(
            "✨ Generate AI redesign",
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
                    "AI is creating your room redesign. This may take a little while..."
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
                        "AI redesign service returned an error."
                    )

                    st.code(response.text[:1000])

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
                            "Your AI redesign is ready."
                        )

                        before, after = st.columns(
                            2,
                            gap="medium"
                        )

                        with before:

                            st.markdown("**BEFORE · ORIGINAL**")

                            st.image(
                                image,
                                use_container_width=True
                            )

                        with after:

                            st.markdown("**AFTER · AI CONCEPT**")

                            st.image(
                                redesigned_image,
                                use_container_width=True
                            )

                        st.download_button(
                            "↓ Download redesigned image",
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

                st.error(
                    "Could not connect to the AI redesign service."
                )

                st.caption(str(error))

            except Exception as error:

                st.error(
                    "Redesign could not be completed. Check the service settings."
                )

                st.caption(str(error))

    # BOTTOM NAVIGATION

    st.markdown("---")

    left, right = st.columns(2)

    with left:

        if st.button("＋ Upload more photos"):
            go("upload")

    with right:

        if st.button("⌂ Back to home"):
            go("home")

    footer()
