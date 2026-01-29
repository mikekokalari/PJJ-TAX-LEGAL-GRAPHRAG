"""
Jupiter Tax Workflow System - Reflex Frontend

A professional tax analysis workflow with two UI modes:
    1. Chat UI (Harvey-style): Clean, professional chat interface
    2. Step UI (Jupiter-style): Dark mode with animated backgrounds

Workflow Steps:
    Step 0: Landing Page        - Jupiter sphere hero / Chat welcome
    Step 1: Enter Question      - User submits tax question
    Step 2: Confirm Categories  - User confirms tax categories
    Step 3: Past Responses      - Select relevant past memoranda
    Step 4: Source Documents    - Select tax regulations
    Step 5: Review Draft        - Review synthesized response
    Step 6: Complete            - Final response display

Run with:
    cd apps/reflex_app
    reflex run
"""

import reflex as rx

from .state import TaxState
from .components.landing import landing_page
from .components.progress import combined_header_bar
from .components.step_1 import step_1
from .components.step_2 import step_2
from .components.step_3 import step_3
from .components.step_4 import step_4
from .components.step_5 import step_5
from .components.step_6 import step_6
from .components.galaxy import galaxy_background
from .components.ui import dual_jupiter_spheres
from .components.chat import chat_page
from .components.sidebar import history_sidebar
from .components.shared.cursor_fix import cursor_fix_script

# Grey/Neutral Dark Mode Colors
BG_PRIMARY = "#0a0a0a"
ACCENT_GREY = "#6B6B6B"
ACCENT_GREY_LIGHT = "#9CA3AF"


def workflow_page() -> rx.Component:
    """Premium workflow page with immersive full-page layout.

    Features:
    - History sidebar on the left
    - WebGL animated galaxy/starfield background
    - Dual large Jupiter wireframe spheres (left and right)
    - Combined glassmorphic header + progress bar
    - Full-height glassmorphic content card
    - Premium footer

    NOTE: Uses rx.box for proper Reflex rendering. The workflow-page container
    is position:relative so background layers (position:absolute) work correctly.
    """
    return rx.box(
        # Universal cursor fix for all textareas
        cursor_fix_script(),

        # History Sidebar
        history_sidebar(),

        # Main content wrapper (offset by sidebar)
        rx.box(
            # Layer 0: WebGL galaxy starfield background (position: fixed, z-index: 0)
            galaxy_background(),

            # Layer 1: Dual Jupiter spheres flanking content (position: fixed, z-index: 2)
            dual_jupiter_spheres(),

            # Main layout container
            rx.box(
                # Combined header + progress bar (glassmorphic)
                combined_header_bar(),

                # Main content area - flex: 1 to fill remaining space
                rx.box(
                    rx.cond(TaxState.current_step == 1, step_1()),
                    rx.cond(TaxState.current_step == 2, step_2()),
                    rx.cond(TaxState.current_step == 3, step_3()),
                    rx.cond(TaxState.current_step == 4, step_4()),
                    rx.cond(TaxState.current_step == 5, step_5()),
                    rx.cond(TaxState.current_step == 6, step_6()),
                    class_name="workflow-content",
                ),

                # Premium footer
                rx.box(
                    rx.hstack(
                        rx.text(
                            "Tax Workflow System",
                            style={
                                "font-size": "0.75rem",
                                "font-weight": "500",
                                "color": "rgba(255, 255, 255, 0.4)",
                            },
                        ),
                        rx.box(
                            style={
                                "width": "1px",
                                "height": "1rem",
                                "background": "rgba(255, 255, 255, 0.1)",
                            },
                        ),
                        rx.hstack(
                            rx.text(
                                "Powered by",
                                style={
                                    "font-size": "0.75rem",
                                    "color": "rgba(255, 255, 255, 0.3)",
                                },
                            ),
                            rx.el.span(
                                "Jupiter",
                                class_name="footer-jupiter-badge",
                            ),
                            spacing="2",
                            align="center",
                        ),
                        spacing="4",
                        align="center",
                        justify="center",
                    ),
                    class_name="workflow-footer",
                ),

                class_name="workflow-layout",
            ),

            # Main content styling with sidebar offset
            # 4-state conditional: sidebar open/closed × right panel open/closed
            class_name=rx.cond(
                TaxState.sidebar_open,
                rx.cond(
                    TaxState.right_panel_open,
                    "main-content-with-sidebar right-panel-open",
                    "main-content-with-sidebar",
                ),
                rx.cond(
                    TaxState.right_panel_open,
                    "main-content-with-sidebar sidebar-collapsed right-panel-open",
                    "main-content-with-sidebar sidebar-collapsed",
                ),
            ),
            style={
                "position": "relative",
                "min-height": "100vh",
                "width": "100%",
                "background": "linear-gradient(180deg, #010409 0%, #030712 100%)",
                "overflow": "hidden",
            },
        ),

        class_name="workflow-page",
    )


def index() -> rx.Component:
    """Main page - shows chat UI or step-based UI based on toggle."""
    return rx.cond(
        TaxState.use_chat_ui,
        # Harvey-style chat UI
        chat_page(),
        # Original step-based UI
        rx.cond(
            TaxState.current_step == 0,
            # Landing page (step 0)
            landing_page(),
            # Workflow (steps 1-6)
            workflow_page(),
        ),
    )


# Create app with Jupiter styling
app = rx.App(
    theme=rx.theme(
        accent_color="gray",
        gray_color="slate",
        radius="medium",
        scaling="100%",
    ),
    stylesheets=[
        "/styles/galaxy.css",
        "/styles/jupiter-theme.css",
        "/styles/jupiter-landing.css",
        "/styles/harvey-theme.css",  # Harvey-style chat UI
        "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap",
        "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap",
    ],
)

app.add_page(index, title="Jupiter - Tax Intelligence Platform")
