"""
Context Level Panel for Jupiter Tax Platform.

Displays the 6-level knowledge hierarchy with hover explanations:
1. Global - KPMG-wide standards, OECD guidelines
2. Country - Country-specific regulations
3. Office - Local office knowledge
4. Team - Team-specific expertise
5. Project - Client-specific, confidential
6. Individual - Personal exploration (ephemeral)

Design follows Master_Frontend.md Harvey-style principles.
See: /docs/planning/Master_Frontend.md for color tokens, typography, spacing.
"""

import reflex as rx
from ..state import TaxState

# Colors (matching Master_Frontend.md)
# See: /docs/planning/Master_Frontend.md - Color System section
BG_PANEL = "#FFFFFF"  # --bg-card
BG_LEVEL_ACTIVE = "#F5F5F3"  # Changed to neutral grey (--bg-hover)
BG_LEVEL_HOVER = "#F5F5F3"  # --bg-hover
TEXT_PRIMARY = "#2D2D2D"  # --text-primary
TEXT_SECONDARY = "#6B6B6B"  # --text-secondary
TEXT_TERTIARY = "#9CA3AF"  # --text-tertiary
BORDER_LIGHT = "#E8E8E8"  # --border-light
ACCENT_PRIMARY = "#2D2D2D"  # Changed to charcoal (--text-primary)

# Font - Georgia serif for professional look
FONT_FAMILY = "Georgia, 'Times New Roman', serif"

# Level definitions with KPMG/Jupiter context explanations
# NO EMOJIS - text only per user preference
CONTEXT_LEVELS = [
    {
        "id": "global",
        "name": "Global",
        "icon": "globe",  # Lucide icon name
        "description": "KPMG-wide standards and OECD guidelines",
        "hover": "Firm-wide policies, international tax treaties, OECD transfer pricing guidelines, and global compliance standards. This knowledge applies universally across KPMG.",
    },
    {
        "id": "country",
        "name": "Country",
        "subtitle": "Vietnam",
        "icon": "flag",
        "description": "Vietnam-specific tax circulars and local interpretations",
        "hover": "Local tax laws, Ministry of Finance circulars, Vietnam-specific rulings, and country interpretations of international guidelines. Overrides global guidance where local law differs.",
    },
    {
        "id": "office",
        "name": "Office",
        "subtitle": "Ho Chi Minh",
        "icon": "building-2",
        "description": "Knowledge from your local KPMG office",
        "hover": "Regional client patterns, local authority relationships, office-specific procedures, and insights from your KPMG location. Includes historical dealings with local tax authorities.",
    },
    {
        "id": "team",
        "name": "Team",
        "subtitle": "Tax Advisory",
        "icon": "users",
        "description": "Specialized approaches from your team",
        "hover": "Team-specific methodologies (e.g., transfer pricing calculation methods), standard templates, successful approaches from past engagements, and team expertise areas.",
    },
    {
        "id": "project",
        "name": "Project",
        "subtitle": "Nam Long",
        "icon": "folder",
        "description": "Client-specific work and confidential documents",
        "hover": "Engagement-specific documents, client correspondence, work-in-progress memoranda, and confidential project materials. Strictly limited to authorized team members.",
    },
    {
        "id": "individual",
        "name": "Individual",
        "subtitle": "Ephemeral",
        "icon": "user",
        "description": "Personal exploration, not saved to knowledge base",
        "hover": "Temporary context for exploratory queries. Responses are not saved to the knowledge hierarchy. Use this for testing ideas or personal research that shouldn't affect team knowledge.",
    },
]


def level_item(level: dict) -> rx.Component:
    """Single level row with indicator bar and hover tooltip.

    Design follows Master_Frontend.md card and hover patterns.
    See: /docs/planning/Master_Frontend.md - Component Patterns section
    """
    is_active = TaxState.context_level == level["id"]

    return rx.tooltip(
        rx.box(
            rx.hstack(
                # Indicator bar (accent color when active)
                rx.box(
                    style={
                        "width": "4px",
                        "height": "100%",
                        "min-height": "56px",
                        "background": rx.cond(is_active, ACCENT_PRIMARY, BORDER_LIGHT),
                        "border-radius": "2px",
                        "transition": "background-color 0.2s ease",
                    },
                ),
                # Content
                rx.vstack(
                    rx.hstack(
                        rx.icon(level["icon"], size=14, color=TEXT_SECONDARY),
                        rx.text(
                            level["name"],
                            style={
                                "font-family": FONT_FAMILY,
                                "font-size": "0.875rem",
                                "font-weight": "500",
                                "color": TEXT_PRIMARY,
                            },
                        ),
                        rx.cond(
                            level.get("subtitle", "") != "",
                            rx.text(
                                f": {level.get('subtitle', '')}",
                                style={
                                    "font-family": FONT_FAMILY,
                                    "font-size": "0.875rem",
                                    "color": TEXT_SECONDARY,
                                },
                            ),
                            rx.fragment(),
                        ),
                        spacing="2",
                        align="center",
                    ),
                    rx.text(
                        level["description"],
                        style={
                            "font-family": FONT_FAMILY,
                            "font-size": "0.75rem",
                            "color": TEXT_TERTIARY,
                            "line-height": "1.4",
                        },
                    ),
                    spacing="1",
                    align="start",
                    flex="1",
                ),
                # Info icon (indicates tooltip available)
                rx.icon("info", size=14, color=TEXT_TERTIARY),
                spacing="3",
                align="start",
                width="100%",
                padding="0.75rem",
            ),
            style={
                "background": rx.cond(is_active, BG_LEVEL_ACTIVE, "transparent"),
                "border-radius": "8px",
                "cursor": "pointer",
                "transition": "background 0.15s ease",
            },
            _hover={"background": BG_LEVEL_HOVER},
            on_click=lambda: TaxState.set_context_level(level["id"]),
        ),
        content=level["hover"],
        side="left",
        delay_duration=200,
    )


def context_breadcrumb() -> rx.Component:
    """Shows current context inheritance path.

    Example: Active: Project | Inherits from parent levels
    """
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(
                    "Active:",
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.75rem",
                        "font-weight": "500",
                        "color": TEXT_SECONDARY,
                    },
                ),
                rx.text(
                    TaxState.context_level,
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.75rem",
                        "color": TEXT_PRIMARY,
                        "text-transform": "capitalize",
                    },
                ),
                spacing="1",
            ),
            rx.cond(
                TaxState.context_breadcrumb.length() > 1,
                rx.text(
                    "Inherits from parent levels",
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.6875rem",
                        "color": TEXT_TERTIARY,
                    },
                ),
                rx.text(
                    "Top-level context",
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.6875rem",
                        "color": TEXT_TERTIARY,
                    },
                ),
            ),
            spacing="1",
            align="start",
        ),
        padding="0.75rem",
        border_top=f"1px solid {BORDER_LIGHT}",
    )


def context_onboarding() -> rx.Component:
    """First-time user explanation of the knowledge hierarchy.

    Design follows Master_Frontend.md empty state patterns.
    See: /docs/planning/Master_Frontend.md - Issue #11: Empty State Neglect
    """
    return rx.cond(
        ~TaxState.has_seen_context_onboarding,
        rx.box(
            rx.vstack(
                rx.text(
                    "Welcome to Jupiter's Knowledge Hierarchy",
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.875rem",
                        "font-weight": "600",
                        "color": TEXT_PRIMARY,
                    },
                ),
                rx.text(
                    "Jupiter organizes knowledge into 6 levels, from global KPMG standards down to your personal exploration space.",
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.8125rem",
                        "color": TEXT_SECONDARY,
                        "line-height": "1.5",
                    },
                ),
                rx.text(
                    "Click any level below to set your research context.",
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.8125rem",
                        "color": TEXT_SECONDARY,
                    },
                ),
                rx.el.button(
                    "Got it",
                    on_click=TaxState.dismiss_context_onboarding,
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.8125rem",
                        "font-weight": "500",
                        "background": "#4A4A4A",  # Dark grey button
                        "color": "white",
                        "border": "none",
                        "border-radius": "6px",
                        "padding": "0.5rem 1rem",
                        "cursor": "pointer",
                        "margin-top": "0.5rem",
                        "transition": "transform 0.1s ease, box-shadow 0.1s ease",
                    },
                    _hover={
                        "transform": "translateY(-1px)",
                        "box-shadow": "0 2px 8px rgba(0, 0, 0, 0.15)",  # Neutral grey shadow
                    },
                ),
                spacing="3",
                padding="1rem",
                background=BG_LEVEL_ACTIVE,
                border_radius="8px",
                margin="0.5rem",
            ),
        ),
        rx.fragment(),
    )


def context_panel() -> rx.Component:
    """Main context level panel component.

    Positioned on right side of screen, vertically centered.
    Collapsible with smooth animation.

    Design follows Master_Frontend.md layout and z-index patterns.
    See: /docs/planning/Master_Frontend.md - Layout Patterns, Issue #4
    """
    return rx.cond(
        TaxState.right_panel_open,
        # Expanded panel
        rx.box(
            # Header
            rx.hstack(
                rx.text(
                    "KNOWLEDGE CONTEXT",
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.6875rem",
                        "font-weight": "600",
                        "color": TEXT_TERTIARY,
                        "letter-spacing": "0.05em",
                    },
                ),
                rx.spacer(),
                rx.el.button(
                    rx.icon("panel-right-close", size=14, color=TEXT_SECONDARY),
                    on_click=TaxState.toggle_right_panel,
                    title="Collapse panel",
                    style={
                        "width": "28px",
                        "height": "28px",
                        "border-radius": "6px",
                        "background": "transparent",
                        "border": f"1px solid {BORDER_LIGHT}",
                        "cursor": "pointer",
                        "display": "flex",
                        "align-items": "center",
                        "justify-content": "center",
                        "transition": "all 0.15s ease",
                    },
                    _hover={"background": BG_LEVEL_HOVER},
                ),
                width="100%",
                padding="1rem",
                border_bottom=f"1px solid {BORDER_LIGHT}",
            ),

            # Onboarding (first-time users only)
            context_onboarding(),

            # Level list
            rx.vstack(
                *[level_item(level) for level in CONTEXT_LEVELS],
                spacing="1",
                padding="0.5rem",
                flex="1",
                overflow_y="auto",
            ),

            # Breadcrumb footer
            context_breadcrumb(),

            class_name="context-panel",
            style={
                "position": "fixed",
                "right": "0",
                "top": "0",
                "bottom": "0",
                "width": "280px",
                "height": "100vh",
                "background": BG_PANEL,
                "border-left": f"1px solid {BORDER_LIGHT}",
                "box-shadow": "-4px 0 12px rgba(0, 0, 0, 0.04)",
                "display": "flex",
                "flex-direction": "column",
                "z-index": "40",  # Below sidebar (50) per Master_Frontend.md
            },
        ),
        # Collapsed state - small expand button
        rx.el.button(
            rx.icon("panel-right-open", size=16, color=TEXT_SECONDARY),
            on_click=TaxState.toggle_right_panel,
            title="Open context panel",
            style={
                "position": "fixed",
                "right": "0",
                "top": "50%",
                "transform": "translateY(-50%)",
                "width": "32px",
                "height": "48px",
                "border-radius": "8px 0 0 8px",
                "background": BG_PANEL,
                "border": f"1px solid {BORDER_LIGHT}",
                "border-right": "none",
                "cursor": "pointer",
                "display": "flex",
                "align-items": "center",
                "justify-content": "center",
                "box-shadow": "-2px 0 8px rgba(0, 0, 0, 0.04)",
                "z-index": "40",
                "transition": "all 0.15s ease",
            },
            _hover={"background": BG_LEVEL_HOVER},
        ),
    )
