"""
History Sidebar Component for Jupiter Tax Platform.

A collapsible left sidebar showing conversation history with:
- New Chat button at top
- List of past conversations with timestamps and previews
- Light theme styling matching the Harvey chat UI
- Hover effects and selection states
- Mobile-responsive collapsible behavior
"""

import reflex as rx
from ..state import TaxState

# Light Theme Colors (matching harvey-theme.css)
BG_PAGE = "#FCFCF9"
BG_SIDEBAR = "#F8F8F6"
BG_HOVER = "#F0F0EE"
BG_CARD = "#FFFFFF"

# Text Colors
TEXT_PRIMARY = "#2D2D2D"
TEXT_SECONDARY = "#6B6B6B"
TEXT_TERTIARY = "#9CA3AF"

# Borders
BORDER_LIGHT = "#E8E8E8"
BORDER_MEDIUM = "#D1D5DB"

# Accent (neutral grey for Harvey design system)
ACCENT_PRIMARY = "#2D2D2D"  # Charcoal (--text-primary)
ACCENT_LIGHT = "#F5F5F3"    # Neutral grey (--bg-hover)

# Font Family (Georgia serif for professional look)
FONT_FAMILY = "Georgia, 'Times New Roman', serif"


def sidebar_toggle_button() -> rx.Component:
    """Toggle button for sidebar collapse/expand."""
    return rx.el.button(
        rx.cond(
            TaxState.sidebar_open,
            rx.icon("panel-left-close", size=16, color=TEXT_SECONDARY),
            rx.icon("panel-left-open", size=16, color=TEXT_SECONDARY),
        ),
        on_click=TaxState.toggle_sidebar,
        class_name="sidebar-toggle-btn",
        style={
            "position": "absolute",
            "top": "1rem",
            "right": "0.75rem",
            "z-index": "100",
            "width": "28px",
            "height": "28px",
            "min-width": "28px",
            "min-height": "28px",
            "border-radius": "6px",
            "background": BG_CARD,
            "border": f"1px solid {BORDER_LIGHT}",
            "cursor": "pointer",
            "display": "flex",
            "align-items": "center",
            "justify-content": "center",
            "transition": "all 0.2s ease",
            "box-shadow": "0 1px 3px rgba(0, 0, 0, 0.04)",
        },
    )


def project_selector() -> rx.Component:
    """Dropdown to filter conversations by project.

    Design follows Master_Frontend.md button and input patterns.
    See: /docs/planning/Master_Frontend.md - Component Patterns section
    """
    return rx.box(
        rx.hstack(
            # Project dropdown
            rx.select.root(
                rx.select.trigger(
                    placeholder="All Projects",
                    style={
                        "flex": "1",
                        "font-family": FONT_FAMILY,
                        "font-size": "0.8125rem",
                        "border-radius": "6px",
                        "border": f"1px solid {BORDER_LIGHT}",
                        "background": BG_CARD,
                    },
                ),
                rx.select.content(
                    rx.select.item("All Projects", value="all"),
                    rx.select.item("Ungrouped", value="ungrouped"),
                    rx.foreach(
                        TaxState.projects,
                        lambda p: rx.select.item(p["name"], value=p["id"]),
                    ),
                    style={"font-family": FONT_FAMILY},
                ),
                value=TaxState.project_filter,
                on_change=TaxState.set_project_filter,
            ),
            # New Project button
            rx.el.button(
                rx.icon("folder-plus", size=14, color=TEXT_SECONDARY),
                title="New Project",
                style={
                    "width": "32px",
                    "height": "32px",
                    "min-width": "32px",
                    "border-radius": "6px",
                    "background": BG_CARD,
                    "border": f"1px solid {BORDER_LIGHT}",
                    "cursor": "pointer",
                    "display": "flex",
                    "align-items": "center",
                    "justify-content": "center",
                    "transition": "all 0.15s ease",
                },
                _hover={"background": BG_HOVER, "border-color": BORDER_MEDIUM},
            ),
            spacing="2",
            width="100%",
        ),
        padding_bottom="0.75rem",
        border_bottom=f"1px solid {BORDER_LIGHT}",
        margin_bottom="0.5rem",
    )


def conversation_search() -> rx.Component:
    """Search input for filtering conversations.

    Design follows Master_Frontend.md input field patterns.
    See: /docs/planning/Master_Frontend.md - Issue #6: Loading State
    """
    return rx.box(
        rx.hstack(
            rx.icon("search", size=14, color=TEXT_TERTIARY),
            rx.el.input(
                placeholder="Search conversations...",
                value=TaxState.search_query,
                on_change=TaxState.set_search_query,
                style={
                    "flex": "1",
                    "border": "none",
                    "background": "transparent",
                    "font-family": FONT_FAMILY,
                    "font-size": "0.8125rem",
                    "color": TEXT_PRIMARY,
                    "outline": "none",
                },
                _placeholder={"color": TEXT_TERTIARY},
            ),
            rx.cond(
                TaxState.search_query != "",
                rx.el.button(
                    rx.icon("x", size=12, color=TEXT_TERTIARY),
                    on_click=lambda: TaxState.set_search_query(""),
                    style={
                        "background": "transparent",
                        "border": "none",
                        "cursor": "pointer",
                        "padding": "4px",
                        "border-radius": "4px",
                    },
                    _hover={"background": BG_HOVER},
                ),
                rx.fragment(),
            ),
            spacing="2",
            align="center",
            padding="0.5rem 0.75rem",
        ),
        background=BG_HOVER,
        border_radius="6px",
        margin_bottom="0.5rem",
    )


def time_group_header(label) -> rx.Component:
    """Time period section header (Today, Yesterday, etc).

    Design follows Master_Frontend.md typography scale.
    See: /docs/planning/Master_Frontend.md - Typography section (font-size-xs)
    """
    return rx.text(
        label,
        style={
            "font-family": FONT_FAMILY,
            "font-size": "0.625rem",  # --font-size-xs equivalent
            "font-weight": "600",
            "color": TEXT_TERTIARY,
            "letter-spacing": "0.08em",
            "padding": "0.75rem 0 0.25rem",
            "text-transform": "uppercase",  # CSS handles uppercase
        },
    )


def conversation_actions(conv_id: str) -> rx.Component:
    """Quick action menu for conversation (appears on hover).

    Design follows Master_Frontend.md dropdown patterns.
    See: /docs/planning/Master_Frontend.md - Issue #4: Z-Index Chaos
    """
    return rx.menu.root(
        rx.menu.trigger(
            rx.el.button(
                rx.icon("more-horizontal", size=14, color=TEXT_TERTIARY),
                class_name="conv-action-btn",
                style={
                    "background": "transparent",
                    "border": "none",
                    "cursor": "pointer",
                    "padding": "4px",
                    "border-radius": "4px",
                    "opacity": "0",  # Hidden by default, shown on parent hover via CSS
                    "transition": "opacity 0.15s ease",
                },
            ),
        ),
        rx.menu.content(
            rx.menu.item(
                rx.hstack(
                    rx.icon("pin", size=12),
                    rx.text("Pin", style={"font-family": FONT_FAMILY, "font-size": "0.8125rem"}),
                    spacing="2",
                ),
                on_click=lambda: TaxState.toggle_pin_conversation(conv_id),
            ),
            rx.menu.item(
                rx.hstack(
                    rx.icon("folder", size=12),
                    rx.text("Move to Project", style={"font-family": FONT_FAMILY, "font-size": "0.8125rem"}),
                    spacing="2",
                ),
            ),
            rx.menu.item(
                rx.hstack(
                    rx.icon("pencil", size=12),
                    rx.text("Rename", style={"font-family": FONT_FAMILY, "font-size": "0.8125rem"}),
                    spacing="2",
                ),
            ),
            rx.menu.separator(),
            rx.menu.item(
                rx.hstack(
                    rx.icon("trash-2", size=12, color="#EF4444"),
                    rx.text("Delete", style={"font-family": FONT_FAMILY, "font-size": "0.8125rem", "color": "#EF4444"}),
                    spacing="2",
                ),
                on_click=lambda: TaxState.delete_conversation(conv_id),
            ),
            style={
                "font-family": FONT_FAMILY,
                "z-index": "50",  # Per Master_Frontend.md z-index scale
            },
        ),
    )


def new_chat_button() -> rx.Component:
    """New Chat button at top of sidebar."""
    return rx.el.button(
        rx.hstack(
            rx.icon("plus", size=14, color=TEXT_PRIMARY),
            rx.text(
                "New Chat",
                style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.875rem",
                    "font-weight": "500",
                    "color": TEXT_PRIMARY,
                },
            ),
            spacing="2",
            align="center",
        ),
        on_click=TaxState.start_new_chat,
        class_name="new-chat-btn",
        style={
            "width": "100%",
            "padding": "0.625rem 0.875rem",
            "background": BG_CARD,
            "border": f"1px solid {BORDER_MEDIUM}",
            "border-radius": "8px",
            "cursor": "pointer",
            "transition": "all 0.15s ease",
            "text-align": "left",
        },
    )


def conversation_item(conv: dict) -> rx.Component:
    """Individual conversation history item."""
    return rx.el.button(
        rx.vstack(
            rx.hstack(
                rx.icon(
                    "message-square",
                    size=12,
                    color=TEXT_TERTIARY,
                ),
                rx.text(
                    conv["title"],
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.8125rem",
                        "font-weight": "400",
                        "color": TEXT_PRIMARY,
                        "white-space": "nowrap",
                        "overflow": "hidden",
                        "text-overflow": "ellipsis",
                        "max-width": "180px",
                    },
                ),
                spacing="2",
                align="center",
                width="100%",
            ),
            rx.text(
                conv["preview"],
                style={
                    "font-family": "Georgia, 'Times New Roman', serif",
                    "font-size": "0.75rem",
                    "color": TEXT_SECONDARY,
                    "white-space": "nowrap",
                    "overflow": "hidden",
                    "text-overflow": "ellipsis",
                    "width": "100%",
                },
            ),
            rx.text(
                conv["timestamp"],
                style={
                    "font-family": "Georgia, 'Times New Roman', serif",
                    "font-size": "0.625rem",
                    "color": TEXT_TERTIARY,
                },
            ),
            spacing="1",
            align="start",
            width="100%",
        ),
        on_click=lambda: TaxState.select_conversation(conv["id"]),
        class_name="conversation-item",
        style={
            "width": "100%",
            "padding": "0.625rem 0.75rem",
            "background": "transparent",
            "border": "none",
            "border-radius": "6px",
            "cursor": "pointer",
            "text-align": "left",
            "transition": "all 0.15s ease",
        },
    )


def empty_state_message() -> rx.Component:
    """Empty state message when no conversations exist."""
    return rx.box(
        rx.vstack(
            rx.icon("inbox", size=28, color=TEXT_TERTIARY),
            rx.text(
                "No conversations yet",
                style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.75rem",
                    "color": TEXT_TERTIARY,
                },
            ),
            rx.text(
                "Start a new chat to begin",
                style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.6875rem",
                    "color": TEXT_TERTIARY,
                    "opacity": "0.7",
                },
            ),
            spacing="2",
            align="center",
        ),
        style={
            "flex": "1",
            "display": "flex",
            "align-items": "center",
            "justify-content": "center",
        },
    )


def collapsed_sidebar_icons() -> rx.Component:
    """Collapsed state - show just icons."""
    return rx.vstack(
        rx.el.button(
            rx.icon("plus", size=16, color=TEXT_SECONDARY),
            on_click=TaxState.start_new_chat,
            title="New Chat",
            style={
                "width": "36px",
                "height": "36px",
                "border-radius": "6px",
                "background": BG_CARD,
                "border": f"1px solid {BORDER_LIGHT}",
                "cursor": "pointer",
                "display": "flex",
                "align-items": "center",
                "justify-content": "center",
                "transition": "all 0.15s ease",
            },
        ),
        spacing="2",
        padding="0.75rem",
        padding_top="3.5rem",
        align="center",
    )


def history_sidebar() -> rx.Component:
    """Main history sidebar component with project filtering.

    Structure follows Master_Frontend.md layout patterns.
    See: /docs/planning/Master_Frontend.md - Layout Patterns section
    """
    return rx.box(
        # Toggle button (always visible)
        sidebar_toggle_button(),

        # Sidebar content (conditional on sidebar_open)
        rx.cond(
            TaxState.sidebar_open,
            rx.box(
                # Project selector (NEW)
                project_selector(),

                # Search input (NEW)
                conversation_search(),

                # New Chat Button (MOVED below search)
                rx.box(
                    new_chat_button(),
                    style={"margin-bottom": "0.75rem"},
                ),

                # Conversations List (flat list for Reflex compatibility)
                rx.box(
                    rx.foreach(
                        TaxState.searched_conversations,
                        conversation_item,
                    ),
                    style={
                        "flex": "1",
                        "overflow-y": "auto",
                    },
                ),

                # Empty state (only if no conversations)
                rx.cond(
                    TaxState.searched_conversations.length() == 0,
                    empty_state_message(),
                    rx.fragment(),
                ),

                style={
                    "display": "flex",
                    "flex-direction": "column",
                    "width": "100%",
                    "height": "100%",
                    "padding": "1rem",
                },
            ),
            # Collapsed state (existing)
            collapsed_sidebar_icons(),
        ),

        class_name="history-sidebar",
        style={
            "position": "fixed",
            "left": "0",
            "top": "0",
            "bottom": "0",
            "width": rx.cond(TaxState.sidebar_open, "260px", "56px"),
            "background": BG_SIDEBAR,
            "border-right": f"1px solid {BORDER_LIGHT}",
            "z-index": "50",
            "transition": "width 0.2s ease",
            "display": "flex",
            "flex-direction": "column",
        },
    )
