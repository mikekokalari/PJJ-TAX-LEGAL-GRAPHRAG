"""
Project Bar Component - Replaces conversation history with enterprise project management.
Connects to Data Architecture Levels 5-6 (Project + Individual).

This component implements:
- Project list with member avatars
- Private sessions (Level 6 - Individual ephemeral)
- Work products (Level 5 - Shared within project)
- Activity feed for team collaboration

Design follows Master_Frontend.md for Harvey-style look and feel.
NO ORANGE COLORS - strictly grey/white only.
"""

import reflex as rx
from datetime import datetime
from ..state import TaxState

# Color constants - NO ORANGE (per Master_Frontend.md)
BG_SIDEBAR = "#F8F8F6"
BG_HOVER = "#F5F5F3"
BG_ACTIVE = "#EEEEEC"
BG_CARD = "#FFFFFF"
TEXT_PRIMARY = "#2D2D2D"
TEXT_SECONDARY = "#6B6B6B"
TEXT_TERTIARY = "#9CA3AF"
BORDER_LIGHT = "#E8E8E8"
FONT_FAMILY = "Georgia, 'Times New Roman', serif"


def format_relative_time(iso_timestamp: str) -> str:
    """Format timestamp as relative time (e.g., '5 minutes ago').

    Args:
        iso_timestamp: ISO 8601 formatted timestamp string

    Returns:
        Human-readable relative time string
    """
    try:
        # Parse ISO timestamp
        timestamp = datetime.fromisoformat(iso_timestamp.replace("Z", "+00:00"))
        now = datetime.now()

        # Calculate time delta
        delta = now - timestamp.replace(tzinfo=None)
        seconds = delta.total_seconds()

        if seconds < 60:
            return "Just now"
        elif seconds < 3600:  # Less than 1 hour
            minutes = int(seconds / 60)
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        elif seconds < 86400:  # Less than 24 hours
            hours = int(seconds / 3600)
            return f"{hours} hour{'s' if hours != 1 else ''} ago"
        else:
            # Return date for older activities
            return timestamp.strftime("%b %d, %Y")
    except (ValueError, AttributeError):
        return iso_timestamp  # Return original if parsing fails


def project_bar_header() -> rx.Component:
    """Header with Jupiter branding and collapse/expand toggle."""
    return rx.box(
        rx.hstack(
            rx.cond(
                TaxState.sidebar_open,
                rx.text(
                    "JUPITER",
                    style={
                        "font-family": FONT_FAMILY,
                        "font-weight": "600",
                        "font-size": "0.875rem",
                        "letter-spacing": "0.05em",
                        "color": TEXT_PRIMARY,
                    },
                ),
                rx.icon("scale", size=20, color=TEXT_PRIMARY),  # Collapsed icon
            ),
            rx.spacer(),
            rx.el.button(
                rx.cond(
                    TaxState.sidebar_open,
                    rx.icon("panel-left-close", size=16, color=TEXT_SECONDARY),
                    rx.icon("panel-left-open", size=16, color=TEXT_SECONDARY),
                ),
                on_click=TaxState.toggle_sidebar,
                title=rx.cond(TaxState.sidebar_open, "Collapse", "Expand"),
                style={
                    "background": "transparent",
                    "border": "none",
                    "cursor": "pointer",
                    "padding": "4px",
                    "border-radius": "4px",
                    "display": "flex",
                    "align-items": "center",
                    "justify-content": "center",
                },
                _hover={"background": BG_HOVER},
            ),
            width="100%",
            align="center",
        ),
        padding="1rem",
        border_bottom=f"1px solid {BORDER_LIGHT}",
    )


def section_tab(label: str, section: str) -> rx.Component:
    """Individual tab button."""
    return rx.el.button(
        label,
        on_click=lambda: TaxState.toggle_project_bar_section(section),
        style={
            "font-family": FONT_FAMILY,
            "font-size": "0.6875rem",
            "font-weight": "500",
            "letter-spacing": "0.05em",
            "padding": "0.375rem 0.625rem",
            "border-radius": "4px",
            "border": "none",
            "cursor": "pointer",
            "background": rx.cond(
                TaxState.project_bar_section == section,
                BG_ACTIVE,
                "transparent",
            ),
            "color": rx.cond(
                TaxState.project_bar_section == section,
                TEXT_PRIMARY,
                TEXT_SECONDARY,
            ),
            "transition": "all 0.15s ease",
        },
        _hover={"background": BG_HOVER},
    )


def pending_reviews_badge() -> rx.Component:
    """Badge showing count of pending reviews (for partners).

    US-512: Only shows for partners when there are pending reviews.
    Uses charcoal background (NOT orange/red).
    """
    return rx.cond(
        (TaxState.current_user_role == "partner") &
        (TaxState.pending_review_count > 0),
        rx.box(
            rx.text(TaxState.pending_review_count, style={
                "font-size": "0.625rem",
                "color": "white",
                "font-weight": "600",
            }),
            style={
                "min-width": "16px",
                "height": "16px",
                "border-radius": "8px",
                "background": "#2D2D2D",  # Charcoal, NOT red/orange
                "display": "flex",
                "align-items": "center",
                "justify-content": "center",
                "padding": "0 4px",
            },
        ),
        rx.fragment(),
    )


def section_tab_with_badge(label: str, section: str, show_badge: bool = False) -> rx.Component:
    """Tab button for section with optional badge.

    Args:
        label: Display text for the tab
        section: Section identifier (projects/team/private)
        show_badge: Whether to show pending reviews badge (for TEAM tab)
    """
    is_active = TaxState.project_bar_section == section

    return rx.el.button(
        rx.hstack(
            rx.text(
                label,
                style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.6875rem",
                    "color": rx.cond(is_active, TEXT_PRIMARY, TEXT_SECONDARY),
                    "font-weight": rx.cond(is_active, "600", "400"),
                    "text-transform": "uppercase",
                    "letter-spacing": "0.05em",
                },
            ),
            rx.cond(
                show_badge,
                pending_reviews_badge(),
                rx.fragment(),
            ),
            spacing="1",
            align="center",
        ),
        on_click=lambda: TaxState.toggle_project_bar_section(section),
        style={
            "flex": "1",
            "padding": "0.5rem",
            "background": rx.cond(is_active, BG_ACTIVE, "transparent"),
            "border": "none",
            "border-radius": "6px",
            "cursor": "pointer",
        },
        _hover={"background": BG_HOVER},
    )


def section_tabs() -> rx.Component:
    """Tabs for Projects/Team/Private sections.

    TEAM tab shows pending reviews badge for partners.
    """
    return rx.cond(
        TaxState.sidebar_open,
        rx.hstack(
            section_tab("PROJECTS", "projects"),
            section_tab_with_badge("TEAM", "team", True),  # Show badge on TEAM tab
            section_tab("PRIVATE", "private"),
            width="100%",
            padding="0.5rem 1rem",
            justify="between",
        ),
        rx.fragment(),  # Hidden when collapsed
    )


def active_project_banner() -> rx.Component:
    """Shows current project with context breadcrumb."""
    return rx.cond(
        (TaxState.active_project_id != "") & TaxState.sidebar_open,
        rx.box(
            rx.vstack(
                # Find and display active project info
                rx.foreach(
                    TaxState.projects,
                    lambda proj: rx.cond(
                        proj["id"] == TaxState.active_project_id,
                        rx.vstack(
                            rx.text(
                                proj["name"],
                                style={
                                    "font-family": FONT_FAMILY,
                                    "font-weight": "600",
                                    "font-size": "0.8125rem",
                                    "color": TEXT_PRIMARY,
                                },
                            ),
                            rx.text(
                                proj["client"],
                                style={
                                    "font-family": FONT_FAMILY,
                                    "font-size": "0.75rem",
                                    "color": TEXT_SECONDARY,
                                },
                            ),
                            spacing="0",
                            align="start",
                            width="100%",
                        ),
                        rx.fragment(),
                    ),
                ),
                # Context breadcrumb (last 2 levels)
                rx.hstack(
                    rx.foreach(
                        TaxState.context_breadcrumb,
                        lambda level, idx: rx.cond(
                            idx >= TaxState.context_breadcrumb.length() - 2,
                            rx.hstack(
                                rx.cond(
                                    idx > TaxState.context_breadcrumb.length() - 2,
                                    rx.icon("chevron-right", size=10, color=TEXT_TERTIARY),
                                    rx.fragment(),
                                ),
                                rx.text(
                                    level,
                                    style={
                                        "font-size": "0.625rem",
                                        "color": TEXT_TERTIARY,
                                    },
                                ),
                                spacing="1",
                            ),
                            rx.fragment(),
                        ),
                    ),
                    spacing="1",
                ),
                spacing="1",
                align="start",
                width="100%",
            ),
            padding="0.75rem 1rem",
            background=BG_HOVER,
            border_bottom=f"1px solid {BORDER_LIGHT}",
        ),
        rx.fragment(),
    )


def project_status_badge(project: dict) -> rx.Component:
    """Status badge showing project status."""
    return rx.box(
        rx.icon(
            "users",
            size=12,
            color=TEXT_TERTIARY,
        ),
        style={
            "padding": "2px 6px",
            "border-radius": "4px",
            "background": BG_HOVER,
        },
    )


def project_list_item(project: dict) -> rx.Component:
    """Single project in the list."""
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.text(
                    project["name"],
                    style={
                        "font-family": FONT_FAMILY,
                        "font-weight": "500",
                        "font-size": "0.8125rem",
                        "color": TEXT_PRIMARY,
                        "white-space": "nowrap",
                        "overflow": "hidden",
                        "text-overflow": "ellipsis",
                        "max-width": "160px",
                    },
                ),
                rx.text(
                    project["client"],
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.6875rem",
                        "color": TEXT_SECONDARY,
                        "white-space": "nowrap",
                        "overflow": "hidden",
                        "text-overflow": "ellipsis",
                        "max-width": "160px",
                    },
                ),
                spacing="0",
                align="start",
            ),
            rx.spacer(),
            # Status badge (simplified to avoid nested foreach issues)
            project_status_badge(project),
            width="100%",
            align="center",
        ),
        on_click=lambda: TaxState.select_project(project["id"]),
        style={
            "padding": "0.75rem 1rem",
            "cursor": "pointer",
            "border-bottom": f"1px solid {BORDER_LIGHT}",
            "background": rx.cond(
                TaxState.active_project_id == project["id"],
                BG_ACTIVE,
                "transparent",
            ),
            "transition": "background 0.15s ease",
        },
        _hover={"background": BG_HOVER},
    )


def empty_state(title: str, description: str) -> rx.Component:
    """Empty state placeholder."""
    return rx.center(
        rx.vstack(
            rx.icon("inbox", size=32, color=TEXT_TERTIARY),
            rx.text(
                title,
                style={
                    "font-family": FONT_FAMILY,
                    "font-weight": "500",
                    "font-size": "0.875rem",
                    "color": TEXT_SECONDARY,
                },
            ),
            rx.text(
                description,
                style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.75rem",
                    "color": TEXT_TERTIARY,
                    "text-align": "center",
                },
            ),
            spacing="2",
            align="center",
        ),
        padding="2rem",
        width="100%",
    )


def projects_section() -> rx.Component:
    """Projects list section with activity feed when project is active."""
    return rx.cond(
        TaxState.project_bar_section == "projects",
        rx.vstack(
            rx.cond(
                TaxState.projects.length() > 0,
                rx.fragment(
                    rx.foreach(TaxState.projects, project_list_item),
                    # Show activity feed when a project is selected
                    project_activity_feed(),
                ),
                empty_state("No projects yet", "Create your first project to get started"),
            ),
            width="100%",
            spacing="0",
        ),
        rx.fragment(),
    )


def session_list_item(session: dict) -> rx.Component:
    """Single session in the list."""
    return rx.box(
        rx.vstack(
            rx.text(
                session["title"],
                style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.8125rem",
                    "color": TEXT_PRIMARY,
                    "white-space": "nowrap",
                    "overflow": "hidden",
                    "text-overflow": "ellipsis",
                    "max-width": "200px",
                },
            ),
            rx.text(
                session["created_at"],
                style={
                    "font-size": "0.625rem",
                    "color": TEXT_TERTIARY,
                },
            ),
            spacing="0",
            align="start",
        ),
        on_click=lambda: TaxState.set_active_session_id(session["id"]),
        style={
            "padding": "0.75rem 1rem",
            "cursor": "pointer",
            "border-bottom": f"1px solid {BORDER_LIGHT}",
            "background": rx.cond(
                TaxState.active_session_id == session["id"],
                BG_ACTIVE,
                "transparent",
            ),
            "transition": "background 0.15s ease",
        },
        _hover={"background": BG_HOVER},
    )


def private_sessions_section() -> rx.Component:
    """Private sessions list (Level 6 - Individual)."""
    return rx.cond(
        TaxState.project_bar_section == "private",
        rx.vstack(
            rx.text(
                "Your private sessions",
                style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.6875rem",
                    "color": TEXT_TERTIARY,
                    "padding": "0.75rem 1rem 0.5rem",
                    "letter-spacing": "0.02em",
                },
            ),
            rx.cond(
                TaxState.private_sessions.length() > 0,
                rx.foreach(TaxState.private_sessions, session_list_item),
                empty_state("No sessions", "Start a new session to begin working"),
            ),
            width="100%",
            spacing="0",
        ),
        rx.fragment(),
    )


def get_action_label(action: str) -> str:
    """Get human-readable label for an activity action."""
    action_labels = {
        "created_session": "started a session",
        "approved_work_product": "approved a work product",
        "added_comment": "added a comment",
        "shared_session": "shared a session for review",
        "joined_project": "joined the project",
        "archived_project": "archived the project",
        "created_project": "created the project",
    }
    return action_labels.get(action, action)


def activity_feed_item(activity: dict) -> rx.Component:
    """Single activity in the feed.

    Shows user avatar with icon, user name + action description,
    and relative timestamp. Uses grey color scheme (no orange).
    """
    return rx.hstack(
        # User avatar with icon (simplified - Reflex doesn't support nested string indexing)
        rx.box(
            rx.icon("user", size=12, color="white"),
            style={
                "width": "24px",
                "height": "24px",
                "min-width": "24px",
                "border-radius": "50%",
                "background": "#4A4A4A",
                "display": "flex",
                "align-items": "center",
                "justify-content": "center",
            },
        ),
        rx.vstack(
            # User name + action description
            rx.hstack(
                rx.text(
                    activity["user_name"],
                    style={
                        "font-family": FONT_FAMILY,
                        "font-weight": "500",
                        "font-size": "0.8125rem",
                        "color": TEXT_PRIMARY,
                    },
                ),
                rx.text(
                    get_action_label(activity.get("action", "")),
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.8125rem",
                        "color": TEXT_SECONDARY,
                    },
                ),
                spacing="1",
                wrap="wrap",
            ),
            # Relative timestamp
            rx.text(
                format_relative_time(activity.get("timestamp", "")),
                style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.6875rem",
                    "color": TEXT_TERTIARY,
                },
            ),
            spacing="0",
            align="start",
        ),
        spacing="3",
        align="start",
        style={"padding": "0.75rem 0"},
        class_name="activity-feed-item",
    )


def project_activity_feed() -> rx.Component:
    """Activity feed showing recent team actions.

    Shows in project detail view when a project is active.
    Displays last 5 activities by default with "See all" toggle.
    """
    return rx.cond(
        TaxState.active_project_id != "",
        rx.box(
            rx.vstack(
                # Header with "Recent Activity" and "See all" toggle
                rx.hstack(
                    rx.text(
                        "Recent Activity",
                        style={
                            "font-family": FONT_FAMILY,
                            "font-weight": "600",
                            "font-size": "0.8125rem",
                            "color": TEXT_PRIMARY,
                        },
                    ),
                    rx.spacer(),
                    rx.cond(
                        TaxState.project_activities.length() > 5,
                        rx.el.button(
                            rx.cond(
                                TaxState.show_all_activities,
                                "Show less",
                                "See all",
                            ),
                            on_click=TaxState.toggle_show_all_activities,
                            style={
                                "font-family": FONT_FAMILY,
                                "font-size": "0.6875rem",
                                "color": TEXT_SECONDARY,
                                "background": "transparent",
                                "border": "none",
                                "cursor": "pointer",
                                "padding": "0",
                            },
                            _hover={"color": TEXT_PRIMARY},
                        ),
                        rx.fragment(),
                    ),
                    width="100%",
                    align="center",
                ),
                # Divider
                rx.divider(style={"margin": "0.5rem 0", "border-color": BORDER_LIGHT}),
                # Activity items
                rx.cond(
                    TaxState.project_activities.length() > 0,
                    rx.cond(
                        TaxState.show_all_activities,
                        rx.foreach(TaxState.project_activities, activity_feed_item),
                        rx.foreach(TaxState.project_activities[:5], activity_feed_item),
                    ),
                    rx.text(
                        "No activity yet",
                        style={
                            "font-family": FONT_FAMILY,
                            "font-size": "0.8125rem",
                            "color": TEXT_TERTIARY,
                            "padding": "1rem 0",
                        },
                    ),
                ),
                width="100%",
                spacing="0",
            ),
            style={"padding": "1rem"},
        ),
        rx.fragment(),
    )


def team_presence_indicator() -> rx.Component:
    """Shows which team members are currently online."""
    return rx.hstack(
        rx.hstack(
            rx.foreach(
                TaxState.online_team_members[:3],
                lambda member, idx: rx.box(
                    rx.icon("user", size=10, color="white"),
                    rx.box(
                        style={
                            "position": "absolute",
                            "bottom": "0",
                            "right": "0",
                            "width": "6px",
                            "height": "6px",
                            "border-radius": "50%",
                            "background": rx.cond(
                                member["status"] == "online",
                                "#4CAF50",  # Green for online
                                "#9CA3AF",  # Grey for away/offline
                            ),
                            "border": "1px solid #F8F8F6",
                        },
                    ),
                    style={
                        "width": "20px",
                        "height": "20px",
                        "border-radius": "50%",
                        "background": "#4A4A4A",
                        "display": "flex",
                        "align-items": "center",
                        "justify-content": "center",
                        "margin-left": rx.cond(idx > 0, "-6px", "0px"),
                        "border": "2px solid #F8F8F6",
                        "position": "relative",
                    },
                ),
            ),
            spacing="0",
        ),
        rx.text(
            rx.cond(
                TaxState.online_team_members.length() > 0,
                TaxState.online_team_members.length().to(str) + " online",
                "No one online",
            ),
            style={
                "font-family": FONT_FAMILY,
                "font-size": "0.75rem",
                "color": TEXT_SECONDARY,
                "margin-left": "0.5rem",
            },
        ),
        style={"padding": "0.75rem 1rem"},
        align="center",
    )


def member_list_item(member: dict) -> rx.Component:
    """Single member in the team list."""
    return rx.hstack(
        # Avatar with user icon (Reflex doesn't support nested string indexing)
        rx.box(
            rx.icon("user", size=14, color="white"),
            style={
                "width": "28px",
                "height": "28px",
                "border-radius": "50%",
                "background": "#4A4A4A",
                "display": "flex",
                "align-items": "center",
                "justify-content": "center",
                "flex-shrink": "0",
            },
        ),
        # Name and role
        rx.vstack(
            rx.text(
                member["name"],
                style={
                    "font-family": FONT_FAMILY,
                    "font-weight": "500",
                    "font-size": "0.8125rem",
                    "color": TEXT_PRIMARY,
                },
            ),
            rx.text(
                member["role"],
                style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.6875rem",
                    "color": TEXT_SECONDARY,
                    "text-transform": "capitalize",
                },
            ),
            spacing="0",
            align="start",
        ),
        rx.spacer(),
        # Status dot - green for online, yellow for away, grey for offline
        rx.box(
            style={
                "width": "8px",
                "height": "8px",
                "border-radius": "50%",
                "background": rx.cond(
                    member["status"] == "online",
                    "#4CAF50",  # Green for online
                    rx.cond(
                        member["status"] == "away",
                        "#FFC107",  # Yellow for away
                        "#9CA3AF",  # Grey for offline
                    ),
                ),
                "flex-shrink": "0",
            },
        ),
        style={
            "padding": "0.75rem 1rem",
            "cursor": "default",
        },
        align="center",
        width="100%",
        _hover={"background": BG_HOVER},
    )


def team_section() -> rx.Component:
    """Team tab showing project members and presence."""
    return rx.cond(
        TaxState.project_bar_section == "team",
        rx.vstack(
            # Online presence indicator
            team_presence_indicator(),
            rx.divider(style={"border-color": BORDER_LIGHT, "margin": "0"}),
            # Project Members header
            rx.text(
                "Project Members",
                style={
                    "font-family": FONT_FAMILY,
                    "font-weight": "600",
                    "font-size": "0.75rem",
                    "color": TEXT_TERTIARY,
                    "padding": "0.75rem 1rem 0.5rem",
                    "text-transform": "uppercase",
                    "letter-spacing": "0.05em",
                },
            ),
            # Member list or empty state
            rx.cond(
                TaxState.active_project_id != "",
                rx.cond(
                    TaxState.active_project_members.length() > 0,
                    rx.foreach(
                        TaxState.active_project_members,
                        member_list_item,
                    ),
                    empty_state("No members", "Add team members to the project"),
                ),
                empty_state("No project selected", "Select a project to see team members"),
            ),
            # Activity feed section
            rx.divider(style={"border-color": BORDER_LIGHT, "margin": "0.5rem 0 0 0"}),
            rx.text(
                "Recent Activity",
                style={
                    "font-family": FONT_FAMILY,
                    "font-weight": "600",
                    "font-size": "0.75rem",
                    "color": TEXT_TERTIARY,
                    "padding": "0.75rem 1rem 0.5rem",
                    "text-transform": "uppercase",
                    "letter-spacing": "0.05em",
                },
            ),
            rx.cond(
                TaxState.project_activities.length() > 0,
                rx.cond(
                    TaxState.show_all_activities,
                    rx.foreach(TaxState.project_activities, activity_feed_item),
                    rx.foreach(TaxState.project_activities[:5], activity_feed_item),
                ),
                empty_state("No activity yet", "Team actions will appear here"),
            ),
            # Show "See all" / "Show less" toggle
            rx.cond(
                TaxState.project_activities.length() > 5,
                rx.el.button(
                    rx.cond(
                        TaxState.show_all_activities,
                        "Show less",
                        "See all",
                    ),
                    on_click=TaxState.toggle_show_all_activities,
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.6875rem",
                        "color": TEXT_SECONDARY,
                        "background": "transparent",
                        "border": "none",
                        "cursor": "pointer",
                        "padding": "0.5rem 1rem",
                        "width": "100%",
                        "text-align": "center",
                    },
                    _hover={"color": TEXT_PRIMARY},
                ),
                rx.fragment(),
            ),
            width="100%",
            spacing="0",
        ),
        rx.fragment(),
    )


def new_project_button() -> rx.Component:
    """Button to create new project or session."""
    return rx.cond(
        TaxState.sidebar_open,
        rx.box(
            rx.el.button(
                rx.hstack(
                    rx.icon("plus", size=14, color="white"),
                    rx.cond(
                        TaxState.project_bar_section == "private",
                        rx.text("New Session"),
                        rx.text("New Project"),
                    ),
                    spacing="2",
                    align="center",
                ),
                on_click=rx.cond(
                    TaxState.project_bar_section == "private",
                    TaxState.start_new_session(""),
                    TaxState.create_project("New Project"),
                ),
                style={
                    "width": "100%",
                    "padding": "0.625rem 1rem",
                    "background": TEXT_PRIMARY,  # Charcoal button
                    "color": "white",
                    "border": "none",
                    "border-radius": "6px",
                    "font-family": FONT_FAMILY,
                    "font-size": "0.8125rem",
                    "font-weight": "500",
                    "cursor": "pointer",
                    "display": "flex",
                    "align-items": "center",
                    "justify-content": "center",
                    "transition": "background 0.15s ease",
                },
                _hover={"background": "#1A1A1A"},  # Darker on hover
            ),
            padding="1rem",
            border_top=f"1px solid {BORDER_LIGHT}",
        ),
        rx.fragment(),
    )


# =============================================================================
# PERMISSION INDICATORS (US-604)
# Shows user's permission level and data access scope in project bar footer.
# =============================================================================

# Color constants for access levels (NO ORANGE)
ACCESS_GREEN = "#4CAF50"  # Accessible levels
ACCESS_GREY = "#9CA3AF"  # Restricted levels


def user_role_badge() -> rx.Component:
    """Badge showing current user's role with dropdown to switch roles.

    US-604: Displays user role in the project bar footer.
    US-102: Added dropdown menu to switch between Partner/Senior/Junior/Guest.
    Uses grey color scheme (no orange).
    """
    return rx.menu.root(
        rx.menu.trigger(
            rx.box(
                rx.hstack(
                    rx.icon("user", size=14, color=TEXT_PRIMARY),
                    rx.text(
                        TaxState.current_user_role.to(str).upper(),
                        style={
                            "font-family": FONT_FAMILY,
                            "font-size": "0.625rem",
                            "font-weight": "600",
                            "letter-spacing": "0.05em",
                            "color": TEXT_PRIMARY,
                        },
                    ),
                    rx.icon("chevron-down", size=12, color=TEXT_SECONDARY),
                    spacing="1",
                    align="center",
                ),
                style={
                    "background": BG_HOVER,
                    "padding": "0.375rem 0.625rem",
                    "border-radius": "4px",
                    "cursor": "pointer",
                    "transition": "background 0.15s ease",
                },
                _hover={"background": BG_ACTIVE},
            ),
        ),
        rx.menu.content(
            rx.menu.item(
                rx.hstack(
                    rx.icon("crown", size=12, color=TEXT_PRIMARY),
                    rx.text(
                        "Partner",
                        style={
                            "font-family": FONT_FAMILY,
                            "font-size": "0.8125rem",
                            "color": TEXT_PRIMARY,
                        },
                    ),
                    spacing="2",
                ),
                on_click=lambda: TaxState.set_user_role("partner"),
            ),
            rx.menu.item(
                rx.hstack(
                    rx.icon("briefcase", size=12, color=TEXT_PRIMARY),
                    rx.text(
                        "Senior",
                        style={
                            "font-family": FONT_FAMILY,
                            "font-size": "0.8125rem",
                            "color": TEXT_PRIMARY,
                        },
                    ),
                    spacing="2",
                ),
                on_click=lambda: TaxState.set_user_role("senior"),
            ),
            rx.menu.item(
                rx.hstack(
                    rx.icon("user", size=12, color=TEXT_PRIMARY),
                    rx.text(
                        "Junior",
                        style={
                            "font-family": FONT_FAMILY,
                            "font-size": "0.8125rem",
                            "color": TEXT_PRIMARY,
                        },
                    ),
                    spacing="2",
                ),
                on_click=lambda: TaxState.set_user_role("junior"),
            ),
            rx.menu.item(
                rx.hstack(
                    rx.icon("eye", size=12, color=TEXT_PRIMARY),
                    rx.text(
                        "Guest",
                        style={
                            "font-family": FONT_FAMILY,
                            "font-size": "0.8125rem",
                            "color": TEXT_PRIMARY,
                        },
                    ),
                    spacing="2",
                ),
                on_click=lambda: TaxState.set_user_role("guest"),
            ),
            style={
                "background": BG_CARD,
                "border": f"1px solid {BORDER_LIGHT}",
                "border-radius": "6px",
                "box-shadow": "0 4px 12px rgba(0, 0, 0, 0.1)",
                "padding": "0.25rem",
                "min-width": "140px",
                "z-index": "10",
            },
        ),
    )


def level_access_indicator(level_name: str, level_num: int, is_accessible: bool) -> rx.Component:
    """Single level indicator in the data scope display.

    Args:
        level_name: Human-readable level name (e.g., "Global", "Project")
        level_num: Level number (1-6)
        is_accessible: Whether user can access this level
    """
    return rx.hstack(
        # Access icon - green check for accessible, grey lock for restricted
        rx.cond(
            is_accessible,
            rx.icon("check", size=10, color=ACCESS_GREEN),
            rx.icon("lock", size=10, color=ACCESS_GREY),
        ),
        # Level name
        rx.text(
            level_name,
            style={
                "font-family": FONT_FAMILY,
                "font-size": "0.5625rem",
                "color": rx.cond(is_accessible, TEXT_SECONDARY, TEXT_TERTIARY),
                "white-space": "nowrap",
            },
        ),
        spacing="1",
        align="center",
        style={
            "padding": "0.125rem 0.25rem",
            "border-radius": "2px",
            "background": rx.cond(is_accessible, "rgba(76, 175, 80, 0.08)", "transparent"),
        },
    )


def data_scope_indicator() -> rx.Component:
    """Shows 6-level hierarchy with access indicators.

    US-604: Displays data scope with green checkmarks for accessible levels.

    Access rules by role:
    - Partner: Full access (L1-L6)
    - Senior: Team and below (L4-L6)
    - Junior: Project and Individual (L5-L6)
    - Guest: Individual only (L6)
    """
    # Access rules based on role:
    # - Partner: Full access to all levels (1-6)
    # - Senior: Team level and below (4-6)
    # - Junior: Project level and below (5-6)
    # - Guest: Individual level only (6)

    return rx.vstack(
        # Section header
        rx.text(
            "Data Access Scope",
            style={
                "font-family": FONT_FAMILY,
                "font-size": "0.5625rem",
                "font-weight": "600",
                "color": TEXT_TERTIARY,
                "text-transform": "uppercase",
                "letter-spacing": "0.05em",
            },
        ),
        # 6-level hierarchy grid (2 columns)
        rx.box(
            rx.hstack(
                # Left column: L1-L3
                rx.vstack(
                    level_access_indicator(
                        "L1 Global",
                        1,
                        TaxState.current_user_role == "partner",
                    ),
                    level_access_indicator(
                        "L2 Country",
                        2,
                        TaxState.current_user_role == "partner",
                    ),
                    level_access_indicator(
                        "L3 Office",
                        3,
                        TaxState.current_user_role == "partner",
                    ),
                    spacing="1",
                    align="start",
                ),
                # Right column: L4-L6
                rx.vstack(
                    level_access_indicator(
                        "L4 Team",
                        4,
                        (TaxState.current_user_role == "partner") | (TaxState.current_user_role == "senior"),
                    ),
                    level_access_indicator(
                        "L5 Project",
                        5,
                        (TaxState.current_user_role == "partner") | (TaxState.current_user_role == "senior") | (TaxState.current_user_role == "junior"),
                    ),
                    level_access_indicator(
                        "L6 Individual",
                        6,
                        True,  # Everyone has access to individual level
                    ),
                    spacing="1",
                    align="start",
                ),
                spacing="3",
                width="100%",
            ),
            width="100%",
        ),
        spacing="2",
        align="start",
        width="100%",
    )


def project_bar_footer() -> rx.Component:
    """Footer showing user role badge and data access scope.

    US-604: Permission indicators for project bar.
    Shows user's permission level and data access scope.
    """
    return rx.cond(
        TaxState.sidebar_open,
        rx.box(
            rx.vstack(
                # User role badge
                rx.hstack(
                    user_role_badge(),
                    rx.spacer(),
                    width="100%",
                    align="center",
                ),
                # Data scope indicator
                data_scope_indicator(),
                spacing="3",
                width="100%",
            ),
            style={
                "padding": "0.75rem 1rem",
                "border-top": f"1px solid {BORDER_LIGHT}",
                "background": BG_SIDEBAR,
            },
        ),
        rx.fragment(),
    )


def collapsed_sidebar_icons() -> rx.Component:
    """Collapsed state - show just icons for quick actions."""
    return rx.vstack(
        # New button
        rx.el.button(
            rx.icon("plus", size=16, color=TEXT_SECONDARY),
            on_click=lambda: TaxState.start_new_session(""),
            title="New Session",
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
            _hover={"background": BG_HOVER, "border-color": TEXT_TERTIARY},
        ),
        # Projects icon
        rx.el.button(
            rx.icon("folder", size=16, color=TEXT_SECONDARY),
            on_click=lambda: TaxState.toggle_project_bar_section("projects"),
            title="Projects",
            style={
                "width": "36px",
                "height": "36px",
                "border-radius": "6px",
                "background": rx.cond(
                    TaxState.project_bar_section == "projects",
                    BG_ACTIVE,
                    "transparent",
                ),
                "border": "none",
                "cursor": "pointer",
                "display": "flex",
                "align-items": "center",
                "justify-content": "center",
                "transition": "all 0.15s ease",
            },
            _hover={"background": BG_HOVER},
        ),
        # Team icon
        rx.el.button(
            rx.icon("users", size=16, color=TEXT_SECONDARY),
            on_click=lambda: TaxState.toggle_project_bar_section("team"),
            title="Team",
            style={
                "width": "36px",
                "height": "36px",
                "border-radius": "6px",
                "background": rx.cond(
                    TaxState.project_bar_section == "team",
                    BG_ACTIVE,
                    "transparent",
                ),
                "border": "none",
                "cursor": "pointer",
                "display": "flex",
                "align-items": "center",
                "justify-content": "center",
                "transition": "all 0.15s ease",
            },
            _hover={"background": BG_HOVER},
        ),
        # Private icon
        rx.el.button(
            rx.icon("lock", size=16, color=TEXT_SECONDARY),
            on_click=lambda: TaxState.toggle_project_bar_section("private"),
            title="Private",
            style={
                "width": "36px",
                "height": "36px",
                "border-radius": "6px",
                "background": rx.cond(
                    TaxState.project_bar_section == "private",
                    BG_ACTIVE,
                    "transparent",
                ),
                "border": "none",
                "cursor": "pointer",
                "display": "flex",
                "align-items": "center",
                "justify-content": "center",
                "transition": "all 0.15s ease",
            },
            _hover={"background": BG_HOVER},
        ),
        spacing="2",
        padding="0.75rem",
        padding_top="0.5rem",
        align="center",
    )


def project_bar() -> rx.Component:
    """Main project bar component - replaces history_sidebar.

    Implements enterprise project management with:
    - Projects tab: Shared project spaces (Level 5)
    - Team tab: Activity feed showing team collaboration
    - Private tab: Individual sessions (Level 6 - ephemeral)
    - Footer: Permission indicators (US-604)
    """
    return rx.box(
        rx.vstack(
            project_bar_header(),
            rx.cond(
                TaxState.sidebar_open,
                # Expanded view
                rx.fragment(
                    section_tabs(),
                    active_project_banner(),
                    rx.box(
                        projects_section(),
                        private_sessions_section(),
                        team_section(),
                        flex="1",
                        overflow_y="auto",
                        width="100%",
                    ),
                    new_project_button(),
                    project_bar_footer(),  # US-604: Permission indicators
                ),
                # Collapsed view
                collapsed_sidebar_icons(),
            ),
            height="100%",
            width="100%",
            spacing="0",
        ),
        class_name="project-bar",
        style={
            "position": "fixed",
            "top": "0",
            "left": "0",
            "width": rx.cond(TaxState.sidebar_open, "280px", "56px"),
            "height": "100vh",
            "background": BG_SIDEBAR,
            "border-right": f"1px solid {BORDER_LIGHT}",
            "transition": "width 0.2s ease",
            "z-index": "50",
            "display": "flex",
            "flex-direction": "column",
        },
    )
