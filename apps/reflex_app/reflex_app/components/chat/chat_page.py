"""Main chat page layout component - Clean professional design."""

import reflex as rx
from ...state import TaxState
from .chat_input import chat_input_bar
from .messages.render_message import render_message
from .messages.file_preview_overlay import file_preview_overlay
from ..project_bar import project_bar
from ..context_panel import context_panel
from ..shared.cursor_fix import cursor_fix_script


# Workflow steps for progress bar
WORKFLOW_STEPS = [
    {"id": 1, "label": "Suitable Categories", "description": "AI analyzes your question and identifies relevant tax categories."},
    {"id": 2, "label": "Past Response Search", "description": "Search and select from relevant past memoranda."},
    {"id": 3, "label": "Database Search", "description": "Search and select from source regulations and documents."},
    {"id": 4, "label": "Draft", "description": "AI synthesizes a draft response based on selected sources."},
    {"id": 5, "label": "Final Response", "description": "Review and approve the final response with citations."},
]


def context_indicator_bar() -> rx.Component:
    """Subtle bar showing current context level below progress bar.

    Follows Master_Frontend.md for spacing and typography.
    See: /docs/planning/Master_Frontend.md - Typography section

    Wrapped in a box with class for CSS targeting to counter centering offset.
    Includes telemetry badge (US-701c) showing tokens and latency.
    """
    return rx.box(
        rx.hstack(
            rx.text(
                "Context:",
                style={
                    "font-family": "Georgia, 'Times New Roman', serif",
                    "font-size": "0.75rem",
                    "color": "#9CA3AF",  # TEXT_TERTIARY
                },
            ),
            rx.hstack(
                rx.foreach(
                    TaxState.context_breadcrumb,
                    lambda level, idx: rx.hstack(
                        rx.text(
                            level,
                            style={
                                "font-family": "Georgia, 'Times New Roman', serif",
                                "font-size": "0.75rem",
                                "color": rx.cond(
                                    idx == TaxState.context_breadcrumb.length() - 1,
                                    "#2D2D2D",  # TEXT_PRIMARY (active)
                                    "#6B6B6B",  # TEXT_SECONDARY
                                ),
                                "font-weight": rx.cond(
                                    idx == TaxState.context_breadcrumb.length() - 1,
                                    "500",
                                    "400",
                                ),
                            },
                        ),
                        rx.cond(
                            idx < TaxState.context_breadcrumb.length() - 1,
                            rx.icon("chevron-right", size=10, color="#9CA3AF"),
                            rx.fragment(),
                        ),
                        spacing="1",
                    ),
                ),
                spacing="1",
            ),
            rx.spacer(),
            # Telemetry badge (US-701c) - shows tokens and latency
            telemetry_badge(),
            rx.el.button(
                rx.text("Change", style={"font-size": "0.6875rem", "color": "#6B6B6B"}),  # TEXT_SECONDARY
                on_click=TaxState.toggle_right_panel,
                style={
                    "background": "transparent",
                    "border": "none",
                    "cursor": "pointer",
                    "padding": "2px 6px",
                },
                _hover={"text-decoration": "underline"},
            ),
            spacing="2",
            align="center",
            width="100%",
        ),
        class_name="jupiter-context-indicator-bar",
        style={
            "padding": "0.5rem 1rem",
            "background": "#F5F5F3",  # BG_HOVER
            "border-bottom": "1px solid #E8E8E8",  # BORDER_LIGHT
            "width": "100%",
        },
    )


def work_product_promotion_banner() -> rx.Component:
    """Banner allowing partner to promote approved response to shared work product.

    Only shows when:
    - current_user_role == "partner"
    - current_step == 6 (final response)
    - active_project_id != "" (project selected)
    """
    return rx.cond(
        (TaxState.current_user_role == "partner") &
        (TaxState.current_step == 6) &
        (TaxState.active_project_id != ""),
        rx.box(
            rx.hstack(
                rx.icon("badge-check", size=18, color="#2D2D2D"),
                rx.vstack(
                    rx.text("Response ready for approval", style={
                        "font-family": "Georgia, 'Times New Roman', serif",
                        "font-weight": "500",
                        "font-size": "0.875rem",
                        "color": "#2D2D2D",
                    }),
                    rx.text("Save this to project work products for team access", style={
                        "font-family": "Georgia, 'Times New Roman', serif",
                        "font-size": "0.75rem",
                        "color": "#6B6B6B",
                    }),
                    spacing="0",
                    align="start",
                ),
                rx.spacer(),
                rx.el.button(
                    "Promote to Work Product",
                    on_click=TaxState.promote_current_response,
                    style={
                        "background": "#2D2D2D",  # Charcoal, NOT orange
                        "color": "white",
                        "border": "none",
                        "padding": "0.5rem 1rem",
                        "border-radius": "6px",
                        "font-family": "Georgia, 'Times New Roman', serif",
                        "font-size": "0.8125rem",
                        "font-weight": "500",
                        "cursor": "pointer",
                    },
                    _hover={"background": "#1A1A1A"},
                ),
                spacing="3",
                align="center",
                width="100%",
            ),
            style={
                "padding": "1rem",
                "background": "#F5F5F3",  # Light grey, NOT salmon
                "border": "1px solid #E8E8E8",
                "border-radius": "8px",
                "margin-bottom": "1rem",
            },
        ),
        rx.fragment(),
    )


def promotion_success_toast() -> rx.Component:
    """Toast notification after successful promotion."""
    return rx.cond(
        TaxState.show_promotion_success,
        rx.box(
            rx.hstack(
                rx.icon("circle-check", size=16, color="#2D2D2D"),
                rx.text("Saved to project work products", style={
                    "font-family": "Georgia, serif",
                    "font-size": "0.8125rem",
                    "color": "#2D2D2D",
                }),
                rx.el.button(
                    rx.icon("x", size=14, color="#6B6B6B"),
                    on_click=TaxState.dismiss_promotion_success,
                    style={
                        "background": "transparent",
                        "border": "none",
                        "cursor": "pointer",
                        "padding": "2px",
                        "margin-left": "0.5rem",
                    },
                ),
                spacing="2",
                align="center",
            ),
            style={
                "position": "fixed",
                "bottom": "1rem",
                "right": "1rem",
                "padding": "0.75rem 1rem",
                "background": "white",
                "border": "1px solid #E8E8E8",
                "border-radius": "6px",
                "box-shadow": "0 2px 8px rgba(0,0,0,0.1)",
                "z-index": "50",  # Modal level
            },
        ),
        rx.fragment(),
    )


# =========================================================================
# SHARE SESSION COMPONENTS (US-512)
# =========================================================================

# Color constants for share components
BG_HOVER = "#F5F5F3"
TEXT_PRIMARY = "#2D2D2D"
TEXT_SECONDARY = "#6B6B6B"
BORDER_LIGHT = "#E8E8E8"


def partner_select_item(partner: dict) -> rx.Component:
    """Individual partner item for selection in share dialog."""
    return rx.el.button(
        rx.hstack(
            rx.box(
                rx.icon("user", size=14, color="white"),
                style={
                    "width": "28px",
                    "height": "28px",
                    "border-radius": "14px",
                    "background": "#4A4A4A",
                    "display": "flex",
                    "align-items": "center",
                    "justify-content": "center",
                },
            ),
            rx.vstack(
                rx.text(partner["name"], style={
                    "font-family": "Georgia, 'Times New Roman', serif",
                    "font-size": "0.875rem",
                    "color": TEXT_PRIMARY,
                    "font-weight": "500",
                }),
                rx.text("Partner", style={
                    "font-family": "Georgia, 'Times New Roman', serif",
                    "font-size": "0.75rem",
                    "color": TEXT_SECONDARY,
                }),
                spacing="0",
                align="start",
            ),
            rx.spacer(),
            rx.cond(
                TaxState.selected_partner_id == partner["user_id"],
                rx.icon("check", size=16, color=TEXT_PRIMARY),
                rx.fragment(),
            ),
            spacing="2",
            align="center",
            width="100%",
        ),
        on_click=lambda: TaxState.set_selected_partner_id(partner["user_id"]),
        style={
            "width": "100%",
            "padding": "0.5rem",
            "background": rx.cond(
                TaxState.selected_partner_id == partner["user_id"],
                BG_HOVER,
                "transparent",
            ),
            "border": "none",
            "border-radius": "6px",
            "cursor": "pointer",
            "text-align": "left",
        },
        _hover={"background": BG_HOVER},
    )


def share_with_partner_button() -> rx.Component:
    """Button to share current session with partner for review.

    Only shows for non-partners with active session and project at step 6.
    """
    return rx.cond(
        (TaxState.current_user_role != "partner") &
        (TaxState.active_session_id != "") &
        (TaxState.active_project_id != "") &
        (TaxState.current_step == 6),
        rx.el.button(
            rx.hstack(
                rx.icon("share-2", size=14),
                rx.text("Share for Review"),
                spacing="2",
                align="center",
            ),
            on_click=TaxState.set_show_share_dialog(True),
            style={
                "padding": "0.5rem 0.75rem",
                "background": "transparent",
                "border": f"1px solid {BORDER_LIGHT}",
                "border-radius": "6px",
                "font-family": "Georgia, 'Times New Roman', serif",
                "font-size": "0.8125rem",
                "color": TEXT_SECONDARY,
                "cursor": "pointer",
            },
            _hover={"background": BG_HOVER, "color": TEXT_PRIMARY},
        ),
        rx.fragment(),
    )


def share_dialog() -> rx.Component:
    """Dialog to select partner for sharing session."""
    return rx.cond(
        TaxState.show_share_dialog,
        rx.fragment(
            # Backdrop
            rx.box(
                style={
                    "position": "fixed",
                    "inset": "0",
                    "background": "rgba(0,0,0,0.3)",
                    "z-index": "1999",
                },
                on_click=TaxState.set_show_share_dialog(False),
            ),
            # Dialog
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.text("Share for Review", style={
                            "font-family": "Georgia, 'Times New Roman', serif",
                            "font-weight": "600",
                            "font-size": "1rem",
                            "color": TEXT_PRIMARY,
                        }),
                        rx.spacer(),
                        rx.icon_button(
                            rx.icon("x", size=16),
                            on_click=TaxState.set_show_share_dialog(False),
                            variant="ghost",
                            size="1",
                        ),
                        width="100%",
                    ),
                    rx.text("Select a partner to review this session:", style={
                        "font-family": "Georgia, 'Times New Roman', serif",
                        "font-size": "0.875rem",
                        "color": TEXT_SECONDARY,
                    }),
                    # Partner list
                    rx.box(
                        rx.foreach(
                            TaxState.project_partners,
                            partner_select_item,
                        ),
                        style={
                            "max-height": "200px",
                            "overflow-y": "auto",
                            "width": "100%",
                        },
                    ),
                    # Empty state if no partners
                    rx.cond(
                        TaxState.project_partners.length() == 0,
                        rx.text("No partners in this project", style={
                            "font-family": "Georgia, 'Times New Roman', serif",
                            "font-size": "0.8125rem",
                            "color": TEXT_SECONDARY,
                            "text-align": "center",
                            "padding": "1rem",
                        }),
                        rx.fragment(),
                    ),
                    rx.hstack(
                        rx.el.button(
                            "Cancel",
                            on_click=TaxState.set_show_share_dialog(False),
                            style={
                                "padding": "0.5rem 1rem",
                                "background": "transparent",
                                "border": f"1px solid {BORDER_LIGHT}",
                                "border-radius": "6px",
                                "cursor": "pointer",
                                "font-family": "Georgia, 'Times New Roman', serif",
                                "font-size": "0.8125rem",
                            },
                        ),
                        rx.el.button(
                            "Share",
                            on_click=lambda: TaxState.share_session_with_partner(
                                TaxState.active_session_id,
                                TaxState.selected_partner_id,
                            ),
                            disabled=TaxState.selected_partner_id == "",
                            style={
                                "padding": "0.5rem 1rem",
                                "background": rx.cond(
                                    TaxState.selected_partner_id == "",
                                    "#9CA3AF",  # Disabled grey
                                    TEXT_PRIMARY,  # Charcoal
                                ),
                                "color": "white",
                                "border": "none",
                                "border-radius": "6px",
                                "cursor": rx.cond(
                                    TaxState.selected_partner_id == "",
                                    "not-allowed",
                                    "pointer",
                                ),
                                "font-family": "Georgia, 'Times New Roman', serif",
                                "font-size": "0.8125rem",
                            },
                        ),
                        spacing="2",
                        justify="end",
                        width="100%",
                    ),
                    spacing="3",
                    width="100%",
                ),
                style={
                    "position": "fixed",
                    "top": "50%",
                    "left": "50%",
                    "transform": "translate(-50%, -50%)",
                    "width": "400px",
                    "padding": "1.5rem",
                    "background": "white",
                    "border-radius": "12px",
                    "box-shadow": "0 4px 24px rgba(0,0,0,0.15)",
                    "z-index": "2000",
                },
            ),
        ),
        rx.fragment(),
    )


# =========================================================================
# CONFIDENTIALITY WARNING BANNER (US-605)
# =========================================================================

# Green color for confidentiality indicators
CONFIDENTIALITY_GREEN = "#4CAF50"


def confidentiality_banner() -> rx.Component:
    """Banner reminding users that cross-project content is anonymized.

    Shows when:
    - context_level is "team" or higher (team, office, country, global)
    - AND no project is selected (active_project_id == "")

    Uses green styling (#4CAF50) to indicate protection is active.
    """
    # Levels that are "team or higher" (not project or individual)
    is_team_or_higher = (
        (TaxState.context_level == "team") |
        (TaxState.context_level == "office") |
        (TaxState.context_level == "country") |
        (TaxState.context_level == "global")
    )

    return rx.cond(
        is_team_or_higher & (TaxState.active_project_id == ""),
        rx.box(
            rx.hstack(
                rx.icon("shield-check", size=18, color=CONFIDENTIALITY_GREEN),
                rx.vstack(
                    rx.text("Confidentiality Protected", style={
                        "font-family": "Georgia, 'Times New Roman', serif",
                        "font-weight": "500",
                        "font-size": "0.875rem",
                        "color": TEXT_PRIMARY,
                    }),
                    rx.text("Cross-project insights use anonymized content", style={
                        "font-family": "Georgia, 'Times New Roman', serif",
                        "font-size": "0.75rem",
                        "color": TEXT_SECONDARY,
                    }),
                    spacing="0",
                    align="start",
                ),
                spacing="3",
                align="center",
            ),
            style={
                "padding": "0.75rem 1rem",
                "background": f"rgba(76, 175, 80, 0.08)",  # Light green tint
                "border": f"1px solid {CONFIDENTIALITY_GREEN}",
                "border-radius": "8px",
                "margin-bottom": "1rem",
            },
        ),
        rx.fragment(),
    )


# =========================================================================
# TELEMETRY UI COMPONENTS (US-701c)
# =========================================================================


def format_latency(latency_ms: float) -> str:
    """Format latency in human-readable form."""
    if latency_ms < 1000:
        return f"{int(latency_ms)}ms"
    else:
        return f"{latency_ms / 1000:.1f}s"


def format_tokens(tokens: int) -> str:
    """Format token count with K suffix for thousands."""
    if tokens < 1000:
        return str(tokens)
    else:
        return f"{tokens / 1000:.1f}K"


def telemetry_step_row(step: dict) -> rx.Component:
    """Individual row showing a step's telemetry data."""
    return rx.hstack(
        rx.text(step["step_name"], style={
            "font-family": "Georgia, 'Times New Roman', serif",
            "font-size": "0.75rem",
            "color": TEXT_SECONDARY,
            "flex": "1",
        }),
        rx.hstack(
            rx.icon("database", size=12, color="#9CA3AF"),
            rx.text(step["tokens"], style={
                "font-family": "Georgia, 'Times New Roman', serif",
                "font-size": "0.75rem",
                "color": TEXT_SECONDARY,
            }),
            spacing="1",
            align="center",
        ),
        rx.hstack(
            rx.icon("clock", size=12, color="#9CA3AF"),
            rx.text(step["latency_ms"], style={
                "font-family": "Georgia, 'Times New Roman', serif",
                "font-size": "0.75rem",
                "color": TEXT_SECONDARY,
            }),
            spacing="1",
            align="center",
        ),
        spacing="3",
        width="100%",
        padding_y="0.25rem",
    )


def telemetry_detail_panel() -> rx.Component:
    """Expandable panel showing step-by-step telemetry breakdown."""
    return rx.cond(
        TaxState.show_telemetry_expanded,
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.text("Step Breakdown", style={
                        "font-family": "Georgia, 'Times New Roman', serif",
                        "font-size": "0.75rem",
                        "font-weight": "500",
                        "color": TEXT_PRIMARY,
                    }),
                    rx.spacer(),
                    rx.el.button(
                        rx.icon("x", size=12, color=TEXT_SECONDARY),
                        on_click=TaxState.toggle_telemetry_expanded,
                        style={
                            "background": "transparent",
                            "border": "none",
                            "cursor": "pointer",
                            "padding": "2px",
                        },
                    ),
                    width="100%",
                ),
                rx.box(
                    rx.cond(
                        TaxState.step_telemetry.length() > 0,
                        rx.foreach(
                            TaxState.step_telemetry,
                            telemetry_step_row,
                        ),
                        rx.text("No telemetry data", style={
                            "font-family": "Georgia, 'Times New Roman', serif",
                            "font-size": "0.75rem",
                            "color": TEXT_SECONDARY,
                            "text-align": "center",
                            "padding": "0.5rem",
                        }),
                    ),
                    width="100%",
                ),
                spacing="2",
                width="100%",
            ),
            style={
                "position": "absolute",
                "top": "100%",
                "right": "0",
                "margin-top": "0.25rem",
                "padding": "0.75rem",
                "background": "white",
                "border": f"1px solid {BORDER_LIGHT}",
                "border-radius": "8px",
                "box-shadow": "0 4px 12px rgba(0,0,0,0.1)",
                "min-width": "240px",
                "z-index": "30",
            },
        ),
        rx.fragment(),
    )


def telemetry_badge() -> rx.Component:
    """Badge showing total tokens and workflow latency.

    Displays in conversation header with:
    - Token count with database icon
    - Latency with clock icon
    - Click to expand step-by-step breakdown

    Uses grey color scheme and Georgia font.
    """
    return rx.box(
        rx.el.button(
            rx.hstack(
                # Token count
                rx.hstack(
                    rx.icon("database", size=14, color=TEXT_SECONDARY),
                    rx.text(
                        TaxState.total_tokens.to(str),
                        style={
                            "font-family": "Georgia, 'Times New Roman', serif",
                            "font-size": "0.75rem",
                            "color": TEXT_SECONDARY,
                        },
                    ),
                    spacing="1",
                    align="center",
                ),
                # Latency
                rx.hstack(
                    rx.icon("clock", size=14, color=TEXT_SECONDARY),
                    rx.text(
                        rx.cond(
                            TaxState.workflow_latency_ms < 1000,
                            TaxState.workflow_latency_ms.to(int).to(str) + "ms",
                            (TaxState.workflow_latency_ms / 1000).to(str)[:3] + "s",
                        ),
                        style={
                            "font-family": "Georgia, 'Times New Roman', serif",
                            "font-size": "0.75rem",
                            "color": TEXT_SECONDARY,
                        },
                    ),
                    spacing="1",
                    align="center",
                ),
                # Expand indicator
                rx.icon(
                    rx.cond(
                        TaxState.show_telemetry_expanded,
                        "chevron-up",
                        "chevron-down",
                    ),
                    size=12,
                    color="#9CA3AF",
                ),
                spacing="3",
                align="center",
            ),
            on_click=TaxState.toggle_telemetry_expanded,
            style={
                "background": BG_HOVER,
                "border": f"1px solid {BORDER_LIGHT}",
                "border-radius": "6px",
                "padding": "0.375rem 0.625rem",
                "cursor": "pointer",
            },
            _hover={"background": "#EEEEEC"},
        ),
        # Expandable detail panel
        telemetry_detail_panel(),
        style={"position": "relative"},
    )


# Static sphere HTML for chat welcome page
CHAT_SPHERE_HTML = """
<div class="chat-sphere-container">
    <div class="chat-sphere-core"></div>
    <div class="chat-sphere-wireframe">
        <div class="chat-sphere-ring"></div>
        <div class="chat-sphere-ring"></div>
        <div class="chat-sphere-ring"></div>
        <div class="chat-sphere-ring"></div>
        <div class="chat-sphere-ring"></div>
        <div class="chat-sphere-ring"></div>
        <div class="chat-sphere-latitude"></div>
        <div class="chat-sphere-latitude"></div>
        <div class="chat-sphere-latitude"></div>
        <div class="chat-sphere-latitude"></div>
        <div class="chat-sphere-latitude"></div>
    </div>
</div>
"""


def chat_page() -> rx.Component:
    """Jupiter v2 chat page - centered flex layout like Claude.

    Structure:
    - History sidebar on the left
    - Welcome state: Logo + greeting + centered input
    - Conversation state: Messages + fixed bottom input
    """
    return rx.box(
        # Universal cursor fix for all textareas
        cursor_fix_script(),

        # Project Bar (replaces history sidebar)
        project_bar(),

        # Main content wrapper (offset by sidebar)
        rx.box(
            rx.cond(
                TaxState.messages.length() == 0,
                # Welcome state - centered page
                welcome_page(),
                # Conversation state - messages + input
                conversation_page(),
            ),
            # Apply sidebar offset class (responds to both sidebar and right panel states)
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
                "min-height": "100vh",
            },
        ),

        # Context Panel (right side)
        context_panel(),

        # Work product promotion success toast (fixed position)
        promotion_success_toast(),

        # Share dialog (US-512)
        share_dialog(),

        # File preview overlay (Issue 1 fix)
        file_preview_overlay(),
    )


def welcome_page() -> rx.Component:
    """Welcome state with centered logo, greeting, and input."""
    return rx.box(
        rx.vstack(
            # Spacer to push content to center
            rx.box(flex="1"),

            # Welcome content
            welcome_section(),

            # Input
            rx.box(
                chat_input_bar(),
                class_name="jupiter-input-wrapper jupiter-input-centered",
            ),

            # Spacer to push content to center
            rx.box(flex="1"),

            spacing="0",
            align="center",
            width="100%",
            height="100%",
        ),
        class_name="jupiter-page jupiter-page-welcome",
    )


def conversation_page() -> rx.Component:
    """Conversation state with messages and fixed bottom input."""
    return rx.box(
        # Progress bar at top
        workflow_progress_bar(),

        # Context indicator below progress bar
        context_indicator_bar(),

        # Confidentiality warning banner (shows at team+ level without project)
        rx.box(
            confidentiality_banner(),
            style={
                "padding": "0 1rem",
                "margin-top": "0.5rem",
            },
        ),

        # Messages area
        rx.scroll_area(
            rx.box(
                rx.foreach(
                    TaxState.messages,
                    render_message,
                ),
                # Work product promotion banner (after final response - for partners)
                work_product_promotion_banner(),
                # Share with partner button (after final response - for non-partners)
                rx.box(
                    share_with_partner_button(),
                    style={
                        "display": "flex",
                        "justify-content": "flex-end",
                        "margin-bottom": "1rem",
                    },
                ),
                class_name="jupiter-messages-container",
            ),
            class_name="jupiter-messages",
        ),

        # Fixed bottom input
        rx.box(
            rx.box(
                chat_input_bar(),
                class_name="jupiter-input-wrapper",
            ),
            class_name="jupiter-input-fixed",
        ),

        class_name="jupiter-page jupiter-page-conversation",
    )


def workflow_progress_bar() -> rx.Component:
    """Contextual progress bar showing workflow steps."""
    return rx.box(
        rx.box(
            # Steps container
            rx.box(
                progress_step(1, "Categories", "AI analyzes your question and identifies relevant tax categories."),
                rx.box(class_name="progress-connector"),
                progress_step(2, "Past Responses", "Search and select from relevant past memoranda."),
                rx.box(class_name="progress-connector"),
                progress_step(3, "Documents", "Search and select from source regulations and documents."),
                rx.box(class_name="progress-connector"),
                progress_step(4, "Draft", "AI synthesizes a draft response based on selected sources."),
                rx.box(class_name="progress-connector"),
                progress_step(5, "Final", "Review and approve the final response with citations."),
                class_name="jupiter-progress-steps",
            ),
            class_name="jupiter-progress-bar-inner",
        ),
        class_name="jupiter-progress-bar",
    )


def progress_step(step_num: int, label: str, description: str) -> rx.Component:
    """Individual progress step with tooltip."""
    # Map UI step numbers to actual TaxState.current_step values
    # UI Step 1 (Suitable Categories) = TaxState steps 1-2
    # UI Step 2 (Past Response Search) = TaxState step 3
    # UI Step 3 (Database Search) = TaxState step 4
    # UI Step 4 (Draft) = TaxState step 5
    # UI Step 5 (Final Response) = TaxState step 6

    current = TaxState.current_step

    # Determine if this step is completed, active, or pending
    is_completed = rx.cond(
        step_num == 1,
        current > 2,
        rx.cond(
            step_num == 2,
            current > 3,
            rx.cond(
                step_num == 3,
                current > 4,
                rx.cond(
                    step_num == 4,
                    current > 5,
                    current > 6,
                ),
            ),
        ),
    )

    is_active = rx.cond(
        step_num == 1,
        (current >= 1) & (current <= 2),
        rx.cond(
            step_num == 2,
            current == 3,
            rx.cond(
                step_num == 3,
                current == 4,
                rx.cond(
                    step_num == 4,
                    current == 5,
                    current == 6,
                ),
            ),
        ),
    )

    return rx.tooltip(
        rx.box(
            rx.hstack(
                # Step indicator
                rx.box(
                    rx.cond(
                        is_completed,
                        rx.icon("check", size=12, color="white"),
                        rx.text(str(step_num), font_size="0.75rem", font_weight="500"),
                    ),
                    class_name=rx.cond(
                        is_completed,
                        "progress-step-indicator completed",
                        rx.cond(
                            is_active,
                            "progress-step-indicator active",
                            "progress-step-indicator",
                        ),
                    ),
                ),
                # Label
                rx.text(
                    label,
                    class_name=rx.cond(
                        is_active | is_completed,
                        "progress-step-label active",
                        "progress-step-label",
                    ),
                ),
                spacing="2",
                align="center",
            ),
            class_name="progress-step",
        ),
        content=description,
    )


def welcome_section() -> rx.Component:
    """Clean centered greeting - Jupiter logo + personalized text."""
    return rx.vstack(
        # Jupiter planet logo - cropped to show just the planet
        rx.box(
            rx.image(
                src="/jupiter-logo.jpg",
                alt="Jupiter",
                style={
                    "width": "180%",
                    "height": "180%",
                    "object-fit": "cover",
                    "object-position": "center center",
                },
            ),
            style={
                "width": "100px",
                "height": "100px",
                "border-radius": "50%",
                "overflow": "hidden",
                "margin-bottom": "1.5rem",
                "box-shadow": "0 4px 20px rgba(0, 0, 0, 0.08)",
                "display": "flex",
                "align-items": "center",
                "justify-content": "center",
            },
        ),

        # Greeting text
        rx.text(
            get_greeting(),
            class_name="jupiter-greeting",
        ),

        spacing="0",
        align="center",
    )


def get_greeting() -> str:
    """Get time-based greeting."""
    return "Good afternoon"
