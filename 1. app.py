
# ---------- HOME ----------
if st.session_state.page == "home":
    header("Home")

    st.markdown("""
    <div class="hero">
        <div class="pill">✨ AI-POWERED ROOM DESIGN</div>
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
    """, unsafe_allow_html=True)

    # MAIN ACTION
    col1, col2 = st.columns([1, 3])

    with col1:
        if st.button(
            "✨ Start Designing",
            type="primary",
            use_container_width=True
        ):
            go("select")

    st.markdown("<br>", unsafe_allow_html=True)

    # FEATURE HIGHLIGHTS
    st.markdown(
        '<div class="section-kicker">YOUR SMART DESIGN STUDIO</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div style="
        display:grid;
        grid-template-columns:repeat(3,1fr);
        gap:15px;
        margin-top:15px;
    ">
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
    """, unsafe_allow_html=True)

    footer()
