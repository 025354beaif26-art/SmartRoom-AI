
import streamlit as st
import requests
import io
import base64
import textwrap
from PIL import Image
from ai_engine import predict_room_condition


# =====================================================
# SMARTROOM AI — PAGE CONFIGURATION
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
    "mode": "auto_clean",
    "selected_room": "Bedroom",
    "images_to_analyze": [],
    "design_style": "Modern",
    "design_color": "Warm Beige",
    "design_lighting": "Natural",
    "design_permission": "Preserve my room",
    "design_instructions": ""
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
# GLOBAL CSS
# =====================================================

is_home = st.session_state.page == "home"

render_html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif;
    letter-spacing: -0.035em;
}

.block-container {
    max-width: 1200px;
    padding-top: 1.2rem;
    padding-bottom: 3rem;
}

.navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.7rem 0 1.3rem;
    margin-bottom: 1.5rem;
    border-bottom: 1px solid var(--nav-line);
}

.brand {
    font-size: 1.35rem;
    font-weight: 800;
    letter-spacing: -0.05em;
    color: var(--nav-text);
}

.brand span {
    color: var(--nav-accent);
}

.nav-links {
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    color: var(--nav-text);
}

.hero {
    min-height: 68vh;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 2rem 1.5rem;
}

.hero-tag {
    font-size: 0.76rem;
    font-weight: 800;
    letter-spacing: 0.16em;
    margin-bottom: 1.2rem;
}

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(3rem, 7vw, 6.2rem);
    line-height: 1.04;
    letter-spacing: -0.045em;
    max-width: 760px;
    margin: 0 0 1.2rem 0;
}

.hero-copy {
    font-size: 1.05rem;
    line-height: 1.8;
    max-width: 570px;
}

div.stButton > button,
div.stDownloadButton > button {
    border-radius: 999px;
    border: 1px solid #71816a;
    background: #71816a;
    color: white;
    font-weight: 700;
    padding: 0.65rem 1.35rem;
    min-height: 2.8rem;
    transition: all .25s ease;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover {
    background: #52634f;
    border-color: #52634f;
    color: white;
    transform: translateY(-2px);
}

div[data-testid="stFileUploader"] {
    border: 1px dashed #b9c2b2;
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

.section-kicker,
.result-label {
    font-size: 0.75rem;
    font-weight: 800;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #71816a;
}

.soft-panel {
    background: #fffefa;
    border: 1px solid #e7e4da;
    border-radius: 18px;
    padding: 1.2rem;
}

.footer {
    border-top: 1px solid var(--nav-line);
    margin-top: 3rem;
    padding-top: 1rem;
    color: var(--footer-text);
    font-size: 0.82rem;
}

/* PREMIUM MODE CARDS */

.mode-photo-card {
    background: #fffefa;
    border: 1px solid #e6e2d8;
    border-radius: 20px;
    overflow: hidden;
    height: 100%;
    transition: all .3s ease;
    box-shadow: 0 3px 12px rgba(40,48,39,.025);
}

.mode-photo-card:hover {
    transform: translateY(-7px);
    box-shadow: 0 16px 35px rgba(47,60,45,.13);
    border-color: #87977e;
}

.mode-photo-card img {
    width: 100%;
    height: 245px;
    object-fit: cover;
    display: block;
    transition: transform .4s ease;
}

.mode-photo-card:hover img {
    transform: scale(1.045);
}

.mode-card-content {
    padding: 22px;
}

.mode-number {
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 800;
    color: #829078;
    margin-bottom: 10px;
}

.mode-card-title {
    font-size: 23px;
    font-weight: 700;
    color: #293329;
    margin-bottom: 9px;
}

.mode-card-copy {
    font-size: 14px;
    line-height: 1.7;
    color: #777d72;
    min-height: 72px;
}

.mode-card-button-space {
    padding: 0 18px 18px;
}

.inspiration-card {
    background: #fffefa;
    border: 1px solid #e7e4da;
    border-radius: 18px;
    padding: 15px;
    margin-bottom: 18px;
}

.inspiration-card img {
    width: 100%;
    height: 220px;
    object-fit: cover;
    border-radius: 13px;
}

@media(max-width:700px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero {
        min-height: 65vh;
        padding: 1rem 0.5rem;
    }

    .hero-title {
        font-size: 3rem;
    }

    .nav-links {
        font-size: 0.65rem;
    }

    .mode-photo-card img {
        height: 190px;
    }

    .mode-card-copy {
        min-height: auto;
    }
}
</style>
""")


# =====================================================
# PAGE THEMES
# =====================================================

if is_home:

    render_html("""
    <style>
    :root {
        --nav-text: #ffffff;
        --nav-accent: #dce6d3;
        --nav-line: rgba(255,255,255,0.25);
        --footer-text: #ffffff;
    }

    .stApp,
    [data-testid="stAppViewContainer"] {
        background:
        linear-gradient(
            90deg,
            rgba(20, 29, 22, 0.82) 0%,
            rgba(20, 29, 22, 0.55) 48%,
            rgba(20, 29, 22, 0.15) 100%
        ),
        url("https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=2200&q=90")
        center center / cover fixed no-repeat !important;
    }

    [data-testid="stHeader"],
    [data-testid="stToolbar"] {
        background: transparent;
    }

    .block-container {
        min-height: 100vh;
    }

    .hero-tag,
    .hero-title,
    .hero-copy {
        color: #ffffff;
    }

    .hero-copy {
        text-shadow: 0 1px 5px rgba(0,0,0,0.25);
    }

    div.stButton > button {
        background: #78866e;
        border-color: #78866e;
        color: #ffffff;
    }

    div.stButton > button:hover {
        background: #586950;
        border-color: #586950;
    }
    </style>
    """)

else:

    render_html("""
    <style>
    :root {
        --nav-text: #283027;
        --nav-accent: #71816a;
        --nav-line: #e7e4da;
        --footer-text: #858980;
    }

    .stApp,
    [data-testid="stAppViewContainer"] {
        background: #f7f5ef;
        color: #283027;
    }

    [data-testid="stHeader"] {
        background: #f7f5ef;
    }
    </style>
    """)


# =====================================================
# HEADER AND FOOTER
# =====================================================

def header():
    render_html("""
    <div class="navbar">
        <div class="brand">SmartRoom <span>AI</span></div>
        <div class="nav-links">
            ANALYZE · ORGANIZE · REFRESH
        </div>
    </div>
    """)


def footer():
    render_html("""
    <div class="footer">
        <b>SmartRoom AI</b> · Your Room, Your Rules.
        <span style="float:right">Same room. Better look.</span>
    </div>
    """)


# =====================================================
# AI IMAGE GENERATION
# =====================================================

def generate_room_image(image, mode, index):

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

    request_data = {
        "room_type": st.session_state.selected_room,
        "mode": mode
    }

    if mode == "custom_design":
        request_data.update({
            "style": st.session_state.design_style,
            "color": st.session_state.design_color,
            "lighting": st.session_state.design_lighting,
            "permission": st.session_state.design_permission,
            "instructions": st.session_state.design_instructions
        })

    with st.spinner(
        "AI is creating your room preview. Please wait..."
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
            data=request_data,
            timeout=180
        )

    if response.status_code != 200:
        st.error("AI service returned an error.")
        st.code(response.text[:1000])
        return

    result = response.json()

    if result.get("success") and result.get("image"):

        image_data = result["image"]

        if image_data.startswith("data:"):
            image_data = image_data.split(",", 1)[1]

        redesigned_image = base64.b64decode(image_data)

        st.success("Your AI room preview is ready!")

        before, after = st.columns(2, gap="medium")

        with before:
            st.markdown("**BEFORE · ORIGINAL ROOM**")
            st.image(image, use_container_width=True)

        with after:
            st.markdown("**AFTER · AI PREVIEW**")
            st.image(redesigned_image, use_container_width=True)

        filename = (
            "SmartRoom_AI_Clean_Room.png"
            if mode == "auto_clean"
            else "SmartRoom_AI_Custom_Design.png"
        )

        st.download_button(
            "↓ Download AI room image",
            data=redesigned_image,
            file_name=filename,
            mime="image/png",
            key=f"download_{mode}_{index}"
        )

        st.caption(
            "AI-generated previews may make visual changes. "
            "Compare the result with your original photo."
        )

    else:
        st.error(
            result.get(
                "error",
                "Image generation was unsuccessful."
            )
        )


# =====================================================
# HOMEPAGE
# =====================================================

if st.session_state.page == "home":

    header()

    render_html("""
    <div class="hero">
        <div class="hero-tag">
            AI-POWERED INTERIOR & ROOM ORGANIZER
        </div>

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
        go("modes")


# =====================================================
# PREMIUM MODE SELECTION
# =====================================================

elif st.session_state.page == "modes":

    header()

    render_html("""
    <div class="section-kicker">CHOOSE YOUR EXPERIENCE</div>

    <div style="
        font-family:'Playfair Display',serif;
        font-size:clamp(30px,4vw,46px);
        font-weight:700;
        color:#293329;
        letter-spacing:-1.5px;
        line-height:1.2;
        margin:12px 0 10px;">
        How would you like to transform your space?
    </div>

    <div style="
        color:#777d72;
        font-size:16px;
        margin-bottom:28px;">
        Choose an AI experience to get started.
    </div>
    """)

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:

        render_html("""
        <div class="mode-photo-card">
            <img src="https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?auto=format&fit=crop&w=1000&q=90">
            <div class="mode-card-content">
                <div class="mode-number">01 · ORGANIZE</div>
                <div class="mode-card-title">Auto Clean</div>
                <div class="mode-card-copy">
                    Organize your room while trying to preserve
                    its original layout and furniture.
                </div>
            </div>
        </div>
        """)

        if st.button(
            "Choose Auto Clean →",
            key="auto_mode",
            use_container_width=True
        ):
            st.session_state.mode = "auto_clean"
            go("select")

    with col2:

        render_html("""
        <div class="mode-photo-card">
            <img src="https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1000&q=90">
            <div class="mode-card-content">
                <div class="mode-number">02 · PERSONALIZE</div>
                <div class="mode-card-title">Custom Design</div>
                <div class="mode-card-copy">
                    Select a style, colours and lighting, and
                    decide how much you want to change.
                </div>
            </div>
        </div>
        """)

        if st.button(
            "Choose Custom Design →",
            key="custom_mode",
            use_container_width=True
        ):
            st.session_state.mode = "custom_design"
            go("select")

    with col3:

        render_html("""
        <div class="mode-photo-card">
            <img src="https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1000&q=90">
            <div class="mode-card-content">
                <div class="mode-number">03 · GET INSPIRED</div>
                <div class="mode-card-title">Explore Ideas</div>
                <div class="mode-card-copy">
                    Explore beautiful interior styles and get
                    inspiration for your next room design.
                </div>
            </div>
        </div>
        """)

        if st.button(
            "Explore Ideas →",
            key="explore_mode",
            use_container_width=True
        ):
            go("explore")

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("← Home", key="modes_home"):
        go("home")

    footer()


# =====================================================
# EXPLORE IDEAS
# =====================================================

elif st.session_state.page == "explore":

    header()

    st.markdown(
        '<div class="section-kicker">DESIGN INSPIRATION</div>',
        unsafe_allow_html=True
    )

    st.title("Explore beautiful room styles")

    st.write(
        "Discover different interior styles and choose one "
        "as inspiration for your own room."
    )

    ideas = [
        {
            "name": "Modern",
            "description": "Clean lines, balanced furniture and a contemporary look.",
            "image": "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?w=900"
        },
        {
            "name": "Minimalist",
            "description": "Simple spaces, fewer distractions and functional design.",
            "image": "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?w=900"
        },
        {
            "name": "Japandi",
            "description": "Natural materials, warm wood and calm neutral tones.",
            "image": "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?w=900"
        },
        {
            "name": "Scandinavian",
            "description": "Bright rooms, natural textures and comfortable details.",
            "image": "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?w=900"
        },
        {
            "name": "Luxury",
            "description": "Elegant details, rich textures and refined lighting.",
            "image": "https://images.unsplash.com/photo-1600607687920-4e2a09cf159d?w=900"
        },
        {
            "name": "Cozy",
            "description": "Soft lighting, warm colours and inviting decor.",
            "image": "https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?w=900"
        }
    ]

    for start in range(0, len(ideas), 2):

        columns = st.columns(2, gap="large")

        for column, idea in zip(
            columns,
            ideas[start:start + 2]
        ):

            with column:

                render_html(f"""
                <div class="inspiration-card">
                    <img src="{idea['image']}">
                    <div style="
                        font-size:23px;
                        font-weight:700;
                        color:#293329;
                        margin-top:14px;">
                        {idea['name']}
                    </div>
                    <div style="
                        color:#777d72;
                        font-size:14px;
                        line-height:1.6;
                        margin-top:6px;">
                        {idea['description']}
                    </div>
                </div>
                """)

                if st.button(
                    f"Use {idea['name']} style →",
                    key=f"idea_{idea['name']}"
                ):
                    st.session_state.mode = "custom_design"
                    st.session_state.design_style = idea["name"]
                    go("select")

    if st.button("← Back to experiences"):
        go("modes")

    footer()


# =====================================================
# ROOM SELECTION
# =====================================================

elif st.session_state.page == "select":

    header()

    st.markdown(
        '<div class="section-kicker">STEP 01 · YOUR SPACE</div>',
        unsafe_allow_html=True
    )

    st.title("Which room would you like to design?")

    st.write(
        f"Selected experience: **{st.session_state.mode.replace('_', ' ').title()}**"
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
        if st.button("← Back"):
            go("modes")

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

    header()

    st.markdown(
        '<div class="section-kicker">STEP 02 · ADD YOUR PHOTO</div>',
        unsafe_allow_html=True
    )

    st.title("Show us your space")

    st.write(
        f"Selected space: **{st.session_state.selected_room}**"
    )

    st.info(
        "For the clearest result, use a well-lit photo "
        "where most of the room is visible."
    )

    uploaded_images = st.file_uploader(
        "Choose one or more room pictures",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True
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

        if st.button("Continue to room →", type="primary"):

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
# ROOM ANALYSIS + AUTO CLEAN + CUSTOM DESIGN
# =====================================================

elif st.session_state.page == "analysis":

    header()

    room_type = st.session_state.selected_room
    mode = st.session_state.mode

    st.markdown(
        '<div class="section-kicker">STEP 03 · ROOM EXPERIENCE</div>',
        unsafe_allow_html=True
    )

    st.title("Your room workspace")

    st.write(f"Space selected: **{room_type}**")

    if mode == "auto_clean":

        st.subheader("Auto Clean")

        st.write(
            "AI will analyze your room and prepare a tidier preview, "
            "while trying to preserve the original room layout."
        )

    else:

        st.subheader("Custom Design")

        st.write(
            "Choose your preferred design settings before generating "
            "your personalized room preview."
        )

        st.markdown("### Design preferences")

        style_options = [
            "Modern",
            "Minimalist",
            "Japandi",
            "Scandinavian",
            "Luxury",
            "Cozy"
        ]

        color_options = [
            "Sage Green",
            "Warm Beige",
            "White",
            "Pastel"
        ]

        lighting_options = [
            "Warm",
            "Natural",
            "Bright"
        ]

        permission_options = [
            "Preserve my room",
            "Allow decor changes",
            "Allow furniture changes",
            "Full redesign"
        ]

        st.session_state.design_style = st.selectbox(
            "Choose design style",
            style_options,
            index=style_options.index(
                st.session_state.design_style
            )
            if st.session_state.design_style in style_options else 0
        )

        st.session_state.design_color = st.selectbox(
            "Choose colour theme",
            color_options,
            index=color_options.index(
                st.session_state.design_color
            )
        )

        st.session_state.design_lighting = st.selectbox(
            "Choose lighting",
            lighting_options,
            index=lighting_options.index(
                st.session_state.design_lighting
            )
        )

        st.session_state.design_permission = st.selectbox(
            "How much should AI change?",
            permission_options,
            index=permission_options.index(
                st.session_state.design_permission
            )
        )

        st.session_state.design_instructions = st.text_area(
            "Your own instructions (optional)",
            value=st.session_state.design_instructions,
            placeholder=(
                "Example: Make my bedroom cozy with soft lighting "
                "and beautiful decor."
            )
        )

        st.info(
            "The selected permission level guides the AI. "
            "Generated images may still contain visual differences."
        )

    if not st.session_state.images_to_analyze:

        st.warning(
            "No room pictures found. Please upload a picture first."
        )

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

        with image_col:

            st.image(
                image,
                caption="Original room",
                use_container_width=True
            )

        with analysis_col:

            if mode == "auto_clean":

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
                                "Put loose belongings in their usual places."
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
                            "AI results are estimates and may vary with "
                            "lighting, image quality and training examples."
                        )

                    except Exception as error:

                        st.error(
                            "Room analysis could not be completed."
                        )

                        st.caption(str(error))

                st.markdown("### AI clean-up preview")

                st.write(
                    "Generate a tidier version of your room photo."
                )

                if st.button(
                    "✨ Clean & Organize My Room",
                    key=f"clean_{index}",
                    type="primary"
                ):

                    try:

                        generate_room_image(
                            image,
                            "auto_clean",
                            index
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

            else:

                st.markdown("### Your selected design")

                st.write(
                    f"**Style:** {st.session_state.design_style}"
                )

                st.write(
                    f"**Colour:** {st.session_state.design_color}"
                )

                st.write(
                    f"**Lighting:** {st.session_state.design_lighting}"
                )

                st.write(
                    f"**Changes:** {st.session_state.design_permission}"
                )

                if st.button(
                    "🎨 Generate My Custom Design",
                    key=f"custom_{index}",
                    type="primary"
                ):

                    try:

                        generate_room_image(
                            image,
                            "custom_design",
                            index
                        )

                    except requests.RequestException as error:

                        st.error(
                            "Could not connect to the AI design service."
                        )

                        st.caption(str(error))

                    except Exception as error:

                        st.error(
                            "Custom design could not be completed. "
                            "Check the service settings."
                        )

                        st.caption(str(error))

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        if st.button("＋ Upload more photos"):
            go("upload")

    with right:
        if st.button("⌂ Back to experiences"):
            go("modes")

    footer()
