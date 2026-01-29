"""
Reusable UI Components with Jupiter Dark Mode Styling.

These components provide consistent branding across the application.
"""

import reflex as rx
from ..state import TaxState

# Grey/Neutral Brand Colors (replacing orange palette)
ACCENT_GREY = "#6B6B6B"
ACCENT_GREY_DEEP = "#4A4A4A"
ACCENT_GREY_LIGHT = "#9CA3AF"
NEUTRAL_CREAM = "#F5F5F3"
NEUTRAL_BROWN = "#5C5C5C"
NEUTRAL_RUST = "#707070"

# Legacy aliases for backwards compatibility (all now grey)
JUPITER_ORANGE = ACCENT_GREY
JUPITER_ORANGE_DEEP = ACCENT_GREY_DEEP
JUPITER_TAN = ACCENT_GREY_LIGHT
JUPITER_CREAM = NEUTRAL_CREAM

# Khaki & Off-White (Authentic Jupiter)
JUPITER_KHAKI = "#C4B896"
JUPITER_OFF_WHITE = "#F0EBE0"
JUPITER_SAND = "#D4C9A8"

# Dark Mode Backgrounds
BG_PRIMARY = "#0a0a0a"
BG_SECONDARY = "#171717"
BG_TERTIARY = "#262626"
BG_ELEVATED = "#1a1a1a"

# Text Colors
TEXT_PRIMARY = "#fafafa"
TEXT_SECONDARY = "#a1a1a1"
TEXT_TERTIARY = "#737373"

# Semantic Colors
EMERALD = "#10B981"
WARNING = "#F59E0B"
ERROR = "#EF4444"
INFO = "#3B82F6"


# =============================================================================
# PREMIUM BACKGROUND & DECORATIVE COMPONENTS
# =============================================================================

def workflow_background() -> rx.Component:
    """Premium animated background layers for workflow pages.

    Creates an immersive environment with:
    - Panning grid (subtle animated grid pattern)
    - Volumetric haze (orange atmospheric glow)
    - Vignette overlay (focus drawing effect)
    - Noise texture (film-like quality)
    - Wing gradients (fill side space with warmth)
    - Ambient orbs (subtle floating visual interest)

    NOTE: Uses rx.box (not rx.el.div) for proper Reflex class application.
    Each box has explicit position:absolute to ensure rendering.
    """
    return rx.fragment(
        # Panning grid layer
        rx.box(
            class_name="panning-grid",
            style={
                "position": "absolute",
                "inset": "-100px",
                "background-image": "linear-gradient(rgba(107, 107, 107, 0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(107, 107, 107, 0.03) 1px, transparent 1px)",
                "background-size": "60px 60px",
                "animation": "grid-pan 30s linear infinite",
                "opacity": "0.8",
                "pointer-events": "none",
                "z-index": "0",
            },
        ),
        # Volumetric orange haze
        rx.box(
            class_name="volumetric-haze",
            style={
                "position": "absolute",
                "inset": "0",
                "background": "radial-gradient(ellipse 80% 60% at 50% 50%, rgba(107, 107, 107, 0.15) 0%, transparent 70%)",
                "filter": "blur(80px)",
                "pointer-events": "none",
                "z-index": "0",
            },
        ),
        # Vignette for focus
        rx.box(
            class_name="vignette-overlay",
            style={
                "position": "absolute",
                "inset": "0",
                "background": "radial-gradient(ellipse 70% 70% at 50% 50%, transparent 0%, rgba(0, 0, 0, 0.4) 100%)",
                "pointer-events": "none",
                "z-index": "0",
            },
        ),
        # Noise texture for premium feel
        rx.box(
            class_name="noise-overlay",
            style={
                "position": "absolute",
                "inset": "0",
                "opacity": "0.03",
                "pointer-events": "none",
                "z-index": "0",
                "background-image": "url(\"data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E\")",
                "mix-blend-mode": "overlay",
            },
        ),
        # Decorative wing gradients (fill side space)
        rx.box(class_name="workflow-wing-left"),
        rx.box(class_name="workflow-wing-right"),
        # Ambient floating orbs
        rx.box(class_name="ambient-orb ambient-orb-1"),
        rx.box(class_name="ambient-orb ambient-orb-2"),
    )


# Mini sphere HTML structure - simplified version of landing page sphere
# Includes inline styles to ensure rendering regardless of CSS loading
# Updated to larger size (240px) for better visual presence
MINI_SPHERE_HTML = """
<div class="mini-sphere-container-large" style="position: fixed; top: 120px; right: 40px; width: 240px; height: 240px; pointer-events: none; z-index: 5; opacity: 0.6; display: flex; align-items: center; justify-content: center;">
    <!-- Core Glow -->
    <div class="mini-sphere-core" style="position: absolute; width: 55%; height: 55%; border-radius: 50%; background: radial-gradient(circle at 30% 30%, rgba(200, 200, 200, 0.4) 0%, transparent 40%), radial-gradient(circle at 70% 60%, rgba(107, 107, 107, 0.3) 0%, transparent 35%), radial-gradient(circle at 50% 50%, rgba(156, 163, 175, 0.25) 0%, rgba(74, 74, 74, 0.1) 50%, transparent 70%); filter: blur(30px); animation: mini-core-glow 8s ease-in-out infinite;"></div>

    <!-- Wireframe Rings -->
    <div class="mini-wireframe-container" style="position: absolute; width: 100%; height: 100%; transform-style: preserve-3d; animation: mini-sphere-rotate 40s linear infinite;">
        <div class="mini-wireframe-ring mini-ring-1" style="position: absolute; top: 50%; left: 50%; width: 80%; height: 80%; border: 1.5px solid rgba(156, 163, 175, 0.18); border-radius: 50%; transform: translate(-50%, -50%) rotateX(75deg);"></div>
        <div class="mini-wireframe-ring mini-ring-2" style="position: absolute; top: 50%; left: 50%; width: 80%; height: 80%; border: 1.5px solid rgba(156, 163, 175, 0.14); border-radius: 50%; transform: translate(-50%, -50%) rotateY(90deg);"></div>
        <div class="mini-wireframe-ring mini-ring-3" style="position: absolute; top: 50%; left: 50%; width: 80%; height: 80%; border: 1px solid rgba(156, 163, 175, 0.10); border-radius: 50%; transform: translate(-50%, -50%) rotateY(45deg);"></div>
    </div>
</div>
"""


def mini_jupiter_sphere() -> rx.Component:
    """Decorative mini Jupiter sphere for ambient visual continuity.

    A simplified version of the landing page sphere positioned in the
    top-right corner with reduced opacity so it doesn't distract.

    Uses rx.html() to inject proper 3D transformed HTML like the landing page.
    Includes inline styles as fallback to ensure rendering.

    NOTE: This is deprecated in favor of dual_jupiter_spheres() which provides
    two larger spheres on left and right for a more immersive experience.
    """
    return rx.html(MINI_SPHERE_HTML)


# Dual Jupiter Spheres - Large wireframe spheres on left and right
LEFT_SPHERE_HTML = """
<div class="workflow-sphere workflow-sphere-left">
    <div class="sphere-core-large"></div>
    <div class="wireframe-container-large">
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-latitude-large"></div>
        <div class="wireframe-latitude-large"></div>
        <div class="wireframe-latitude-large"></div>
        <div class="wireframe-equator-large"></div>
    </div>
</div>
"""

RIGHT_SPHERE_HTML = """
<div class="workflow-sphere workflow-sphere-right">
    <div class="sphere-core-large"></div>
    <div class="wireframe-container-large">
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-ring-large"></div>
        <div class="wireframe-latitude-large"></div>
        <div class="wireframe-latitude-large"></div>
        <div class="wireframe-latitude-large"></div>
        <div class="wireframe-equator-large"></div>
    </div>
</div>
"""


def dual_jupiter_spheres() -> rx.Component:
    """Two large decorative Jupiter spheres flanking the content.

    Creates an immersive visual with:
    - Left sphere: Rotates clockwise, positioned off-screen left
    - Right sphere: Rotates counter-clockwise, positioned off-screen right
    - Both have glowing cores and wireframe rings
    - Styled via galaxy.css for consistent appearance

    Use this instead of mini_jupiter_sphere() for the full immersive experience.
    """
    return rx.fragment(
        rx.html(LEFT_SPHERE_HTML),
        rx.html(RIGHT_SPHERE_HTML),
    )


def glow_card(*children, accent: str = "jupiter") -> rx.Component:
    """Premium card with animated glowing border effect.

    Uses CSS ::before for static gradient border and ::after for
    animated conic-gradient glow on hover.
    """
    accent_classes = {
        "jupiter": "glow-card",
        "emerald": "glow-card glow-card-emerald",
        "tan": "glow-card glow-card-tan",
    }

    return rx.el.div(
        rx.el.div(
            *children,
            class_name="glow-card-content",
        ),
        class_name=accent_classes.get(accent, "glow-card"),
    )


def gradient_title(text: str, size: str = "xl") -> rx.Component:
    """Animated gradient text for step titles.

    Text with animated gradient background that shifts colors.
    """
    size_styles = {
        "sm": {"font-size": "1rem"},
        "md": {"font-size": "1.25rem"},
        "lg": {"font-size": "1.5rem"},
        "xl": {"font-size": "1.75rem"},
        "2xl": {"font-size": "2rem"},
    }

    return rx.el.h2(
        text,
        class_name="gradient-title",
        style={
            "font-weight": "700",
            **size_styles.get(size, size_styles["xl"]),
        },
    )


def glow_button(
    text: str,
    on_click,
    icon: str = None,
    icon_right: bool = False,
    disabled=False,
    variant: str = "primary",
) -> rx.Component:
    """Premium button with glowing effect.

    Features animated glow on hover with box-shadow expansion.
    """
    variant_classes = {
        "primary": "btn-glow",
        "secondary": "btn-glow btn-glow-secondary",
        "outline": "btn-glow btn-glow-outline",
    }

    return rx.el.button(
        rx.hstack(
            rx.cond(
                icon is not None and not icon_right,
                rx.icon(icon, size=16),
                rx.fragment(),
            ),
            rx.text(text),
            rx.cond(
                icon is not None and icon_right,
                rx.icon(icon, size=16),
                rx.fragment(),
            ),
            spacing="2",
            align="center",
        ),
        on_click=on_click,
        disabled=disabled,
        class_name=variant_classes.get(variant, "btn-glow"),
    )


def premium_step_header(icon_name: str, title: str, description: str) -> rx.Component:
    """Premium step header with gradient animated title.

    Features:
    - Icon in gradient box with glow
    - Animated gradient title text
    - Subtle description
    """
    return rx.vstack(
        rx.box(
            rx.icon(icon_name, size=28, color=BG_PRIMARY),
            class_name="feature-icon",
            style={
                "width": "3.5rem",
                "height": "3.5rem",
                "border-radius": "1rem",
                "background": f"linear-gradient(135deg, {ACCENT_GREY_LIGHT}, {ACCENT_GREY})",
                "display": "flex",
                "align-items": "center",
                "justify-content": "center",
                "box-shadow": f"0 8px 25px rgba(0, 0, 0, 0.3)",
            },
        ),
        gradient_title(title, size="xl"),
        rx.text(
            description,
            style={
                "color": TEXT_SECONDARY,
                "line-height": "1.625",
                "text-align": "center",
                "max-width": "500px",
            },
        ),
        spacing="3",
        align="center",
        width="100%",
    )


def step_wrapper(*children, step_type: str = "input") -> rx.Component:
    """Wrapper for step content with full-height glassmorphic card.

    Provides three layout variants optimized for different step purposes:
    - "input" (steps 1, 2): Focused input, max-width 900px
    - "selection" (steps 3, 4): Medium width for accordions, max-width 1000px
    - "response" (steps 5, 6): Wider for reading content, max-width 1100px

    All use the workflow-card-fullheight base class for the immersive
    glassmorphic card that floats over the galaxy background.

    Args:
        *children: Step content components
        step_type: One of "input", "selection", or "response"
    """
    class_map = {
        "input": "workflow-card-fullheight",
        "selection": "workflow-card-fullheight workflow-card-medium",
        "response": "workflow-card-fullheight workflow-card-wide",
    }

    return rx.box(
        *children,
        class_name=class_map.get(step_type, "workflow-card-fullheight"),
    )


# =============================================================================
# ORIGINAL COMPONENTS (with minor enhancements)
# =============================================================================

def step_container(*children, max_width: str = "700px") -> rx.Component:
    """Container for step content with dark glassmorphic styling."""
    return rx.box(
        rx.box(
            *children,
            style={
                "background": "rgba(23, 23, 23, 0.7)",
                "backdrop-filter": "blur(16px)",
                "-webkit-backdrop-filter": "blur(16px)",
                "border-radius": "1rem",
                "box-shadow": "0 10px 40px rgba(0, 0, 0, 0.4)",
                "border": "1px solid rgba(255, 255, 255, 0.08)",
                "padding": "2rem",
            },
            width="100%",
            max_width=max_width,
        ),
        width="100%",
        display="flex",
        justify_content="center",
        padding_y="2",
        padding_x="4",
    )


def step_header(icon_name: str, title: str, description: str) -> rx.Component:
    """Styled step header with Jupiter gradient icon box."""
    return rx.vstack(
        rx.hstack(
            rx.box(
                rx.icon(icon_name, size=24, color=BG_PRIMARY),
                style={
                    "width": "3rem",
                    "height": "3rem",
                    "border-radius": "0.75rem",
                    "background": f"linear-gradient(to bottom right, {ACCENT_GREY_LIGHT}, {ACCENT_GREY})",
                    "display": "flex",
                    "align-items": "center",
                    "justify-content": "center",
                    "box-shadow": f"0 4px 14px rgba(0, 0, 0, 0.25)",
                },
            ),
            rx.heading(
                title,
                style={
                    "font-size": "1.5rem",
                    "font-weight": "700",
                    "color": ACCENT_GREY_LIGHT,
                },
            ),
            spacing="3",
            align="center",
        ),
        rx.text(
            description,
            style={
                "color": TEXT_SECONDARY,
                "line-height": "1.625",
            },
        ),
        spacing="2",
        align="start",
        width="100%",
    )


def kpmg_button(
    text: str,
    on_click,
    variant: str = "primary",
    icon: str = None,
    icon_right: bool = False,
    disabled=False,
    loading=False,
    full_width: bool = False,
) -> rx.Component:
    """Jupiter-styled button with multiple variants."""

    variant_styles = {
        "primary": {
            "background": f"linear-gradient(to right, {ACCENT_GREY}, {ACCENT_GREY_DEEP})",
            "color": TEXT_PRIMARY,
            "box-shadow": "0 4px 14px 0 rgba(0, 0, 0, 0.25)",
            "_hover": {
                "background": f"linear-gradient(to right, {ACCENT_GREY_DEEP}, {ACCENT_GREY})",
                "transform": "translateY(-2px)",
                "box-shadow": "0 6px 20px 0 rgba(0, 0, 0, 0.35)",
            },
        },
        "secondary": {
            "background": ACCENT_GREY_LIGHT,
            "color": BG_PRIMARY,
            "box-shadow": "0 4px 6px -1px rgba(0, 0, 0, 0.3)",
            "_hover": {
                "background": NEUTRAL_CREAM,
                "transform": "translateY(-2px)",
            },
        },
        "outline": {
            "background": "transparent",
            "color": ACCENT_GREY_LIGHT,
            "border": f"2px solid {ACCENT_GREY_LIGHT}",
            "_hover": {
                "background": ACCENT_GREY_LIGHT,
                "color": BG_PRIMARY,
            },
        },
        "ghost": {
            "background": "transparent",
            "color": TEXT_SECONDARY,
            "_hover": {
                "background": BG_TERTIARY,
                "color": TEXT_PRIMARY,
            },
        },
        "success": {
            "background": EMERALD,
            "color": "white",
            "box-shadow": "0 4px 6px -1px rgba(0, 0, 0, 0.3)",
            "_hover": {
                "background": "#059669",
                "transform": "translateY(-2px)",
            },
        },
        "warning": {
            "background": WARNING,
            "color": "white",
            "box-shadow": "0 4px 6px -1px rgba(0, 0, 0, 0.3)",
            "_hover": {
                "background": "#d97706",
                "transform": "translateY(-2px)",
            },
        },
    }

    base_style = {
        "padding": "0.75rem 1.5rem",
        "border-radius": "0.75rem",
        "font-weight": "600",
        "cursor": "pointer",
        "transition": "all 0.2s ease",
        "display": "flex",
        "align-items": "center",
        "justify-content": "center",
        "gap": "0.5rem",
        "_disabled": {
            "opacity": "0.5",
            "cursor": "not-allowed",
        },
    }

    if full_width:
        base_style["width"] = "100%"

    style = {**base_style, **variant_styles.get(variant, variant_styles["primary"])}

    return rx.button(
        rx.cond(
            loading,
            rx.hstack(
                rx.spinner(size="1"),
                rx.text(text),
                spacing="2",
                align="center",
            ),
            rx.hstack(
                rx.cond(
                    icon != None and not icon_right,
                    rx.icon(icon, size=16),
                    rx.fragment(),
                ),
                rx.text(text),
                rx.cond(
                    icon != None and icon_right,
                    rx.icon(icon, size=16),
                    rx.fragment(),
                ),
                spacing="2",
                align="center",
            ),
        ),
        on_click=on_click,
        disabled=disabled,
        style=style,
    )


def info_callout(message: str) -> rx.Component:
    """Info callout - dark mode."""
    return rx.box(
        rx.hstack(
            rx.box(
                rx.icon("info", size=18, color=INFO),
                style={"flex-shrink": "0"},
            ),
            rx.text(message, style={"font-size": "0.875rem", "color": TEXT_PRIMARY}),
            spacing="3",
            align="start",
        ),
        style={
            "background": "rgba(59, 130, 246, 0.15)",
            "border": "1px solid rgba(59, 130, 246, 0.3)",
            "border-radius": "0.75rem",
            "padding": "0.75rem 1rem",
        },
        width="100%",
    )


def warning_callout(message: str) -> rx.Component:
    """Amber warning callout - dark mode."""
    return rx.box(
        rx.hstack(
            rx.icon("triangle-alert", size=18, color=WARNING),
            rx.text(message, style={"font-size": "0.875rem", "color": TEXT_PRIMARY}),
            spacing="3",
            align="start",
        ),
        style={
            "background": "rgba(245, 158, 11, 0.15)",
            "border": "1px solid rgba(245, 158, 11, 0.3)",
            "border-radius": "0.75rem",
            "padding": "0.75rem 1rem",
        },
        width="100%",
    )


def error_callout(message: str) -> rx.Component:
    """Red error callout - dark mode."""
    return rx.box(
        rx.hstack(
            rx.icon("circle-x", size=18, color=ERROR),
            rx.text(message, style={"font-size": "0.875rem", "color": "#fca5a5"}),
            spacing="3",
            align="start",
        ),
        style={
            "background": "rgba(239, 68, 68, 0.15)",
            "border": "1px solid rgba(239, 68, 68, 0.3)",
            "border-radius": "0.75rem",
            "padding": "0.75rem 1rem",
        },
        width="100%",
    )


def success_callout(message: str) -> rx.Component:
    """Green success callout - dark mode."""
    return rx.box(
        rx.hstack(
            rx.icon("circle-check", size=18, color=EMERALD),
            rx.text(message, style={"font-size": "0.875rem", "color": "#6ee7b7"}),
            spacing="3",
            align="start",
        ),
        style={
            "background": "rgba(16, 185, 129, 0.15)",
            "border": "1px solid rgba(16, 185, 129, 0.3)",
            "border-radius": "0.75rem",
            "padding": "0.75rem 1rem",
        },
        width="100%",
    )


def content_card(*children, accent: str = "default") -> rx.Component:
    """Content card with subtle accent border - dark mode."""
    accent_styles = {
        "default": {
            "border": "1px solid rgba(255, 255, 255, 0.08)",
            "background": BG_SECONDARY,
        },
        "jupiter": {
            "border": f"1px solid rgba(107, 107, 107, 0.3)",
            "background": "rgba(107, 107, 107, 0.08)",
        },
        "green": {
            "border": "1px solid rgba(16, 185, 129, 0.3)",
            "background": "rgba(16, 185, 129, 0.08)",
        },
        "khaki": {
            "border": f"1px solid rgba(196, 184, 150, 0.3)",
            "background": "rgba(196, 184, 150, 0.08)",
        },
        "tan": {
            "border": f"1px solid rgba(156, 163, 175, 0.3)",
            "background": "rgba(156, 163, 175, 0.08)",
        },
    }

    style = {
        "border-radius": "0.75rem",
        "padding": "1rem",
        **accent_styles.get(accent, accent_styles["default"]),
    }

    return rx.box(
        *children,
        style=style,
        width="100%",
    )


def styled_text_area(
    placeholder: str,
    value,
    on_change,
    min_height: str = "180px",
    textarea_id: str = None,
) -> rx.Component:
    """Jupiter-styled text area with focus states - dark mode.

    Args:
        textarea_id: Optional ID for cursor fix support. The universal cursor_fix.py
                     script will automatically preserve cursor position for textareas
                     with recognized IDs.
    """
    return rx.text_area(
        placeholder=placeholder,
        value=value,
        on_change=on_change,
        id=textarea_id,
        min_height=min_height,
        width="100%",
        style={
            "border-radius": "0.75rem",
            "border": "2px solid rgba(255, 255, 255, 0.12)",
            "padding": "1rem",
            "color": TEXT_PRIMARY,
            "background": BG_SECONDARY,
            "_focus": {
                "border-color": ACCENT_GREY,
                "box-shadow": "0 0 0 4px rgba(107, 107, 107, 0.2)",
                "outline": "none",
            },
            "_placeholder": {
                "color": TEXT_TERTIARY,
            },
        },
    )


def section_divider() -> rx.Component:
    """Simple section divider - dark mode."""
    return rx.divider(style={"margin": "1rem 0", "border-color": "rgba(255, 255, 255, 0.08)"})


def kpmg_badge(text: str, color: str = "grey") -> rx.Component:
    """Jupiter-styled badge."""
    color_styles = {
        "grey": {"background": ACCENT_GREY, "color": TEXT_PRIMARY},
        "tan": {"background": ACCENT_GREY_LIGHT, "color": BG_PRIMARY},
        "khaki": {"background": JUPITER_KHAKI, "color": BG_PRIMARY},
        "cream": {"background": NEUTRAL_CREAM, "color": BG_PRIMARY},
        "success": {"background": EMERALD, "color": "white"},
        "subtle": {"background": BG_TERTIARY, "color": TEXT_SECONDARY},
    }

    return rx.box(
        rx.text(text, style={"font-size": "0.75rem", "font-weight": "600"}),
        style={
            "padding": "0.25rem 0.75rem",
            "border-radius": "9999px",
            **color_styles.get(color, color_styles["grey"]),
        },
    )
