"""
Jupiter Landing Page Component

A stunning landing page featuring an animated wireframe Jupiter sphere
with parallax effects, glassmorphism hero content, and feature cards.
"""
import reflex as rx
from ..state import TaxState


# =============================================================================
# FEATURE DATA
# =============================================================================

FEATURES = [
    {
        "icon": "brain",
        "title": "Smart Categorization",
        "description": "AI automatically categorizes your tax questions",
    },
    {
        "icon": "history",
        "title": "Historical Analysis",
        "description": "Search through past memoranda",
    },
    {
        "icon": "file-text",
        "title": "Document Integration",
        "description": "Access relevant tax regulations",
    },
    {
        "icon": "sparkles",
        "title": "AI Synthesis",
        "description": "Generate comprehensive responses",
    },
]


# =============================================================================
# PARALLAX SCRIPT
# =============================================================================

PARALLAX_SCRIPT = """
(function() {
    let mouseX = 0, mouseY = 0;
    let currentX = 0, currentY = 0;
    const lerp = 0.08;

    document.addEventListener('mousemove', function(e) {
        mouseX = (e.clientX / window.innerWidth - 0.5) * 2;
        mouseY = (e.clientY / window.innerHeight - 0.5) * 2;
    });

    function animate() {
        currentX += (mouseX - currentX) * lerp;
        currentY += (mouseY - currentY) * lerp;

        var sphere = document.querySelector('.wireframe-container');
        if (sphere) {
            var rotateX = currentY * 10;
            var rotateY = currentX * -10;
            sphere.style.transform = 'rotateX(' + (-15 + rotateX) + 'deg) rotateY(' + rotateY + 'deg)';
        }

        requestAnimationFrame(animate);
    }

    // Disable parallax on mobile
    if (!('ontouchstart' in window)) {
        animate();
    }
})();
"""


# =============================================================================
# SPHERE HTML STRUCTURE
# =============================================================================

SPHERE_HTML = """
<div class="jupiter-sphere-container" data-parallax="1">
    <!-- Core Glow -->
    <div class="jupiter-core"></div>

    <!-- Atmosphere -->
    <div class="jupiter-atmosphere"></div>

    <!-- Wireframe Rings -->
    <div class="wireframe-container">
        <!-- Longitude Rings (Vertical) -->
        <div class="wireframe-ring longitude longitude-1"></div>
        <div class="wireframe-ring longitude longitude-2"></div>
        <div class="wireframe-ring longitude longitude-3"></div>
        <div class="wireframe-ring longitude longitude-4"></div>
        <div class="wireframe-ring longitude longitude-5"></div>
        <div class="wireframe-ring longitude longitude-6"></div>

        <!-- Latitude Rings (Horizontal) -->
        <div class="wireframe-ring latitude latitude-1"></div>
        <div class="wireframe-ring latitude latitude-2"></div>
        <div class="wireframe-ring latitude latitude-3"></div>
        <div class="wireframe-ring latitude latitude-4"></div>
        <div class="wireframe-ring latitude latitude-5"></div>
    </div>
</div>
"""


# =============================================================================
# COMPONENT FUNCTIONS
# =============================================================================

def background_layers() -> rx.Component:
    """Background layers: grid, haze, vignette, noise."""
    return rx.fragment(
        # Panning Grid
        rx.box(class_name="panning-grid"),
        # Volumetric Haze
        rx.box(class_name="volumetric-haze"),
        # Vignette
        rx.box(class_name="vignette-overlay"),
        # Noise
        rx.box(class_name="noise-overlay"),
    )


def jupiter_sphere() -> rx.Component:
    """The animated Jupiter wireframe sphere."""
    return rx.html(SPHERE_HTML)


def hero_content() -> rx.Component:
    """Hero section with title, subtitle, and CTA buttons."""
    return rx.box(
        rx.box(
            rx.vstack(
                # Title
                rx.text(
                    "Jupiter",
                    class_name="hero-title",
                ),
                # Subtitle
                rx.text(
                    "AI-Powered Tax Intelligence Platform",
                    class_name="hero-subtitle",
                ),
                # CTA Buttons
                rx.hstack(
                    rx.el.button(
                        rx.hstack(
                            rx.text("Get Started"),
                            rx.icon("arrow-right", size=18),
                            spacing="2",
                            align="center",
                        ),
                        class_name="btn-jupiter-primary",
                        on_click=TaxState.start_workflow,
                    ),
                    rx.el.button(
                        "Learn More",
                        class_name="btn-jupiter-ghost",
                    ),
                    spacing="4",
                ),
                spacing="4",
                align="center",
            ),
            class_name="hero-glass",
        ),
        class_name="hero-content",
    )


def feature_card(icon: str, title: str, description: str) -> rx.Component:
    """Individual feature card with glowing border effect."""
    return rx.box(
        rx.box(
            rx.icon(icon, size=22, color="white"),
            class_name="feature-icon",
        ),
        rx.text(title, class_name="feature-title"),
        rx.text(description, class_name="feature-desc"),
        class_name="feature-card",
    )


def features_section() -> rx.Component:
    """Bottom feature cards section - centered horizontally."""
    return rx.box(
        rx.hstack(
            *[
                feature_card(
                    icon=f["icon"],
                    title=f["title"],
                    description=f["description"],
                )
                for f in FEATURES
            ],
            spacing="6",
            justify="center",
            align="center",
            width="100%",
        ),
        class_name="features-container",
    )


def parallax_script() -> rx.Component:
    """Inject the parallax JavaScript."""
    return rx.script(PARALLAX_SCRIPT)


# =============================================================================
# MAIN LANDING PAGE COMPONENT
# =============================================================================

def landing_page() -> rx.Component:
    """
    Main landing page component.

    Features:
    - Animated Jupiter wireframe sphere (centered)
    - Parallax mouse tracking
    - Glassmorphism hero content overlaid on sphere
    - Feature cards at bottom
    - Animated background layers
    """
    return rx.box(
        # Background layers
        background_layers(),

        # Jupiter Sphere (centered, behind content)
        jupiter_sphere(),

        # Hero Content (overlaid on sphere)
        hero_content(),

        # Feature Cards (bottom)
        features_section(),

        # Parallax Script
        parallax_script(),

        class_name="landing-container",
    )
