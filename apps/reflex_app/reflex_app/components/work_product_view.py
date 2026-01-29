"""
Work Product View Component - Displays approved work products with comments.
Connects to Data Architecture Level 5 (Project shared).

This component provides:
- Work product detail view with full content
- Comments section with add/view functionality
- Citations display
- Optional anonymization badge (for Phase 6)
"""
import reflex as rx
from datetime import datetime
from ..state import TaxState

# Color constants - NO ORANGE
BG_CARD = "#FFFFFF"
BG_COMMENT = "#F8F8F6"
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


def anonymization_audit_details(audit: dict) -> rx.Component:
    """Expandable audit details for partners (US-603).

    Shows:
    - Number of replacements made
    - Audit hash for compliance tracking
    """
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text("Replacements:", style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.6875rem",
                    "font-weight": "500",
                    "color": TEXT_SECONDARY,
                }),
                rx.text(
                    str(audit.get("replacements_count", 0)),
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.6875rem",
                        "color": TEXT_PRIMARY,
                    },
                ),
                spacing="1",
            ),
            rx.hstack(
                rx.text("Audit Hash:", style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.6875rem",
                    "font-weight": "500",
                    "color": TEXT_SECONDARY,
                }),
                rx.text(
                    audit.get("audit_hash", "N/A"),
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.6875rem",
                        "color": TEXT_PRIMARY,
                        "font-family": "'Courier New', monospace",
                    },
                ),
                spacing="1",
            ),
            spacing="1",
            align="start",
            width="100%",
        ),
        style={
            "padding": "0.5rem",
            "margin-top": "0.25rem",
            "background": "#F5F5F3",
            "border-radius": "4px",
            "border-left": f"2px solid {TEXT_SECONDARY}",
        },
    )


def anonymization_badge(work_product: dict) -> rx.Component:
    """Badge indicating content has been anonymized for sharing (US-603).

    Used when work product is promoted to higher levels (Team, Office, etc.)
    to indicate that client-sensitive information has been redacted.

    Features:
    - Shield icon with "Anonymized" text
    - Tooltip explaining what anonymization means
    - Partners can click to expand audit details (replacements count, hash)

    Args:
        work_product: The work product dict containing anonymization_audit data
    """
    audit = work_product.get("anonymization_audit", {})

    return rx.vstack(
        rx.tooltip(
            rx.hstack(
                rx.icon("shield-check", size=12, color=TEXT_SECONDARY),
                rx.text("Anonymized", style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.6875rem",
                    "color": TEXT_SECONDARY,
                }),
                # Show chevron for partners to indicate expandability
                rx.cond(
                    TaxState.current_user_role == "partner",
                    rx.icon(
                        rx.cond(TaxState.show_audit_details, "chevron-up", "chevron-down"),
                        size=10,
                        color=TEXT_TERTIARY,
                    ),
                    rx.fragment(),
                ),
                spacing="1",
                # Partners can click to toggle audit details
                # Non-partners can click but it won't show anything (audit section is also guarded)
                on_click=TaxState.toggle_audit_details,
                style={
                    "padding": "0.25rem 0.5rem",
                    "background": BG_COMMENT,
                    "border-radius": "4px",
                    "cursor": rx.cond(
                        TaxState.current_user_role == "partner",
                        "pointer",
                        "default",
                    ),
                },
            ),
            content="Client-identifying info has been de-identified",
        ),
        # Show audit details for partners when expanded
        rx.cond(
            (TaxState.current_user_role == "partner") & TaxState.show_audit_details,
            anonymization_audit_details(audit),
            rx.fragment(),
        ),
        spacing="1",
        align="end",
    )


def get_quality_color(score: float) -> str:
    """Get color based on quality score (US-703d).

    Color coding:
    - Green (#4CAF50): score > 4.0
    - Yellow (#9CA3AF - using grey as per design system, no yellow/orange): score 3.0-4.0
    - Red (#DC2626): score < 3.0

    Note: We use grey instead of yellow to avoid confusion with orange.
    The "yellow" band uses TEXT_TERTIARY grey for consistency with design system.

    Args:
        score: Quality score from 0.0 to 5.0

    Returns:
        Hex color code
    """
    if score >= 4.0:
        return "#4CAF50"  # Green
    elif score >= 3.0:
        return TEXT_TERTIARY  # Grey (instead of yellow)
    else:
        return "#DC2626"  # Red


def quality_score_criterion(name: str, score: float, weight: float) -> rx.Component:
    """Single criterion row in the quality breakdown (US-703d).

    Args:
        name: Criterion name (e.g., "Citation Accuracy")
        score: Score value from 0.0 to 5.0
        weight: Weight as percentage (e.g., 0.3 = 30%)
    """
    color = get_quality_color(score)
    return rx.hstack(
        rx.text(name, style={
            "font-family": FONT_FAMILY,
            "font-size": "0.6875rem",
            "color": TEXT_SECONDARY,
            "width": "120px",
        }),
        rx.box(
            rx.box(
                style={
                    "width": f"{(score / 5.0) * 100}%",
                    "height": "4px",
                    "background": color,
                    "border-radius": "2px",
                },
            ),
            style={
                "flex": "1",
                "height": "4px",
                "background": BORDER_LIGHT,
                "border-radius": "2px",
            },
        ),
        rx.text(f"{score:.1f}", style={
            "font-family": FONT_FAMILY,
            "font-size": "0.6875rem",
            "font-weight": "500",
            "color": color,
            "width": "32px",
            "text-align": "right",
        }),
        spacing="2",
        width="100%",
        align="center",
    )


def quality_breakdown_panel(quality_eval: dict) -> rx.Component:
    """Expandable panel showing quality criteria breakdown (US-703d).

    Shows individual scores for each criterion:
    - Citation Accuracy (weight: 30%)
    - Completeness (weight: 30%)
    - Clarity (weight: 20%)
    - Legal Precision (weight: 20%, partner-rated)

    Args:
        quality_eval: Dict with scores for each criterion
    """
    scores = quality_eval.get("scores", {})
    return rx.box(
        rx.vstack(
            quality_score_criterion("Citation Accuracy", scores.get("citation_accuracy", 0), 0.3),
            quality_score_criterion("Completeness", scores.get("completeness", 0), 0.3),
            quality_score_criterion("Clarity", scores.get("clarity", 0), 0.2),
            rx.cond(
                scores.get("legal_precision") != None,
                quality_score_criterion("Legal Precision", scores.get("legal_precision", 0), 0.2),
                rx.hstack(
                    rx.text("Legal Precision", style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.6875rem",
                        "color": TEXT_TERTIARY,
                        "width": "120px",
                    }),
                    rx.text("Awaiting partner review", style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.6875rem",
                        "font-style": "italic",
                        "color": TEXT_TERTIARY,
                    }),
                    spacing="2",
                    width="100%",
                    align="center",
                ),
            ),
            spacing="2",
            width="100%",
        ),
        style={
            "padding": "0.5rem 0.75rem",
            "margin-top": "0.25rem",
            "background": BG_COMMENT,
            "border-radius": "4px",
        },
    )


def quality_badge(work_product: dict) -> rx.Component:
    """Quality score badge with expandable breakdown (US-703d).

    Displays:
    - Overall score (e.g., 4.2/5) with star icon
    - Color-coded: green (>4), grey (3-4), red (<3)
    - Click to expand criteria breakdown

    Args:
        work_product: Work product dict containing quality_eval data:
            - overall_score: float (0-5)
            - scores: dict with criterion scores
            - passed: bool
    """
    quality_eval = work_product.get("quality_eval", {})
    overall_score = quality_eval.get("overall_score", 0)

    # Determine color based on score
    # Use rx.cond for reactive color selection
    return rx.vstack(
        rx.tooltip(
            rx.hstack(
                rx.icon("star", size=12, color=rx.cond(
                    overall_score >= 4.0,
                    "#4CAF50",  # Green
                    rx.cond(
                        overall_score >= 3.0,
                        TEXT_TERTIARY,  # Grey
                        "#DC2626",  # Red
                    ),
                )),
                rx.text(
                    f"{overall_score:.1f}/5",
                    style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.6875rem",
                        "font-weight": "500",
                        "color": rx.cond(
                            overall_score >= 4.0,
                            "#4CAF50",
                            rx.cond(
                                overall_score >= 3.0,
                                TEXT_TERTIARY,
                                "#DC2626",
                            ),
                        ),
                    },
                ),
                rx.icon(
                    rx.cond(TaxState.show_quality_breakdown, "chevron-up", "chevron-down"),
                    size=10,
                    color=TEXT_TERTIARY,
                ),
                spacing="1",
                on_click=TaxState.toggle_quality_breakdown,
                style={
                    "padding": "0.25rem 0.5rem",
                    "background": rx.cond(
                        overall_score >= 4.0,
                        "rgba(76, 175, 80, 0.1)",  # Light green
                        rx.cond(
                            overall_score >= 3.0,
                            BG_COMMENT,  # Light grey
                            "rgba(220, 38, 38, 0.1)",  # Light red
                        ),
                    ),
                    "border-radius": "4px",
                    "cursor": "pointer",
                },
            ),
            content="Quality evaluation score - click to expand",
        ),
        # Show breakdown when expanded
        rx.cond(
            TaxState.show_quality_breakdown,
            quality_breakdown_panel(quality_eval),
            rx.fragment(),
        ),
        spacing="1",
        align="end",
    )


def citation_item(citation: dict) -> rx.Component:
    """Single citation reference in the citations list."""
    return rx.hstack(
        rx.icon("file-text", size=14, color=TEXT_SECONDARY),
        rx.text(citation.get("filename", citation) if isinstance(citation, dict) else citation, style={
            "font-family": FONT_FAMILY,
            "font-size": "0.8125rem",
            "color": TEXT_SECONDARY,
        }),
        spacing="2",
        align="center",
        style={
            "padding": "0.375rem 0.5rem",
            "background": BG_COMMENT,
            "border-radius": "4px",
        },
    )


def citations_section(citations: list) -> rx.Component:
    """Section displaying source citations for the work product."""
    return rx.vstack(
        rx.text("Sources", style={
            "font-family": FONT_FAMILY,
            "font-weight": "600",
            "font-size": "0.8125rem",
            "color": TEXT_PRIMARY,
        }),
        rx.hstack(
            rx.foreach(citations, citation_item),
            spacing="2",
            wrap="wrap",
        ),
        spacing="2",
        align="start",
        width="100%",
        style={"padding": "0.75rem 0"},
    )


def version_list_item(version: dict) -> rx.Component:
    """Single version entry in the version history list (US-702c).

    Shows:
    - Version timestamp
    - Who made the change
    - Change summary
    - Restore button (partners only)

    Args:
        version: Version dict with version_id, created_at, created_by, change_summary
    """
    return rx.hstack(
        # Left side: version info
        rx.vstack(
            rx.hstack(
                rx.icon("history", size=14, color=TEXT_SECONDARY),
                rx.text(format_relative_time(version["created_at"]), style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.8125rem",
                    "font-weight": "500",
                    "color": TEXT_PRIMARY,
                }),
                spacing="2",
                align="center",
            ),
            rx.hstack(
                rx.text(f"by {version['created_by']}", style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.6875rem",
                    "color": TEXT_TERTIARY,
                }),
                rx.text("·", style={"color": TEXT_TERTIARY, "font-size": "0.6875rem"}),
                rx.text(version["change_summary"], style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.6875rem",
                    "color": TEXT_SECONDARY,
                }),
                spacing="1",
                align="center",
            ),
            spacing="1",
            align="start",
        ),
        rx.spacer(),
        # Right side: restore button (partners only)
        rx.cond(
            TaxState.current_user_role == "partner",
            rx.el.button(
                rx.hstack(
                    rx.icon("rotate-ccw", size=12, color="white"),
                    rx.text("Restore", style={
                        "font-family": FONT_FAMILY,
                        "font-size": "0.6875rem",
                        "color": "white",
                    }),
                    spacing="1",
                    align="center",
                ),
                on_click=lambda: TaxState.restore_version(version["version_id"]),
                style={
                    "padding": "0.25rem 0.5rem",
                    "background": TEXT_PRIMARY,  # Charcoal, NOT orange
                    "border": "none",
                    "border-radius": "4px",
                    "cursor": "pointer",
                },
                _hover={"background": "#1A1A1A"},
            ),
            rx.fragment(),
        ),
        width="100%",
        align="center",
        style={
            "padding": "0.625rem 0.75rem",
            "background": BG_COMMENT,
            "border-radius": "6px",
        },
    )


def version_history_section() -> rx.Component:
    """Version history section showing all versions with restore capability (US-702c).

    Shows:
    - Collapsible section header with toggle
    - List of versions with timestamps, authors, summaries
    - Restore button for partners
    - Empty state if no versions

    This component reads from TaxState.version_history and TaxState.show_version_history.
    """
    return rx.vstack(
        # Header with toggle
        rx.hstack(
            rx.hstack(
                rx.icon("git-branch", size=16, color=TEXT_PRIMARY),
                rx.text("Version History", style={
                    "font-family": FONT_FAMILY,
                    "font-weight": "600",
                    "font-size": "0.875rem",
                    "color": TEXT_PRIMARY,
                }),
                spacing="2",
                align="center",
            ),
            rx.spacer(),
            rx.el.button(
                rx.icon(
                    rx.cond(TaxState.show_version_history, "chevron-up", "chevron-down"),
                    size=16,
                    color=TEXT_SECONDARY,
                ),
                on_click=TaxState.toggle_version_history,
                style={
                    "background": "transparent",
                    "border": "none",
                    "cursor": "pointer",
                    "padding": "0.25rem",
                },
            ),
            width="100%",
            align="center",
            style={"cursor": "pointer"},
            on_click=TaxState.toggle_version_history,
        ),

        # Version list (shown when expanded)
        rx.cond(
            TaxState.show_version_history,
            rx.cond(
                TaxState.version_history.length() > 0,
                rx.vstack(
                    rx.foreach(
                        TaxState.version_history,
                        version_list_item,
                    ),
                    spacing="2",
                    width="100%",
                ),
                rx.text("No version history available", style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.8125rem",
                    "color": TEXT_TERTIARY,
                    "padding": "0.75rem 0",
                }),
            ),
            rx.fragment(),
        ),

        spacing="2",
        width="100%",
        style={"padding": "0.75rem 0"},
    )


def work_product_comment(comment: dict) -> rx.Component:
    """Single comment in the list.

    Displays user avatar with initial, name, timestamp, and comment content.
    Uses grey background card with Georgia serif font.
    """
    return rx.hstack(
        # Avatar with initial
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
        rx.vstack(
            rx.hstack(
                rx.text(comment["user_name"], style={
                    "font-family": FONT_FAMILY,
                    "font-weight": "500",
                    "font-size": "0.8125rem",
                    "color": TEXT_PRIMARY,
                }),
                rx.text("·", style={"color": TEXT_TERTIARY}),
                rx.text(format_relative_time(comment["timestamp"]), style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.6875rem",
                    "color": TEXT_TERTIARY,
                }),
                spacing="2",
                align="center",
            ),
            rx.text(comment["content"], style={
                "font-family": FONT_FAMILY,
                "font-size": "0.875rem",
                "color": TEXT_SECONDARY,
                "line-height": "1.5",
            }),
            spacing="1",
            align="start",
            width="100%",
        ),
        spacing="3",
        align="start",
        style={
            "padding": "0.75rem",
            "background": BG_COMMENT,
            "border-radius": "6px",
            "width": "100%",
        },
    )


def work_product_comments_section(work_product_id: str) -> rx.Component:
    """Comments section with input.

    Displays existing comments and allows adding new ones.
    Posts are only allowed for non-guest users.
    """
    return rx.vstack(
        rx.text("Comments", style={
            "font-family": FONT_FAMILY,
            "font-weight": "600",
            "font-size": "0.875rem",
            "color": TEXT_PRIMARY,
        }),
        rx.divider(),

        # Comments list
        rx.cond(
            TaxState.work_product_comments.length() > 0,
            rx.vstack(
                rx.foreach(
                    TaxState.work_product_comments,
                    work_product_comment,
                ),
                spacing="2",
                width="100%",
            ),
            rx.text("No comments yet", style={
                "font-family": FONT_FAMILY,
                "font-size": "0.8125rem",
                "color": TEXT_TERTIARY,
                "padding": "1rem 0",
            }),
        ),

        # Comment input (only for non-guest users)
        rx.cond(
            TaxState.current_user_role != "guest",
            rx.hstack(
                rx.el.textarea(
                    value=TaxState.new_comment_text,
                    on_change=TaxState.set_new_comment_text,
                    placeholder="Add a comment...",
                    id="work-product-comment-textarea",
                    style={
                        "flex": "1",
                        "padding": "0.625rem",
                        "border": f"1px solid {BORDER_LIGHT}",
                        "border-radius": "6px",
                        "font-family": FONT_FAMILY,
                        "font-size": "0.875rem",
                        "resize": "none",
                        "min-height": "60px",
                    },
                ),
                rx.el.button(
                    "Post",
                    on_click=lambda: TaxState.add_comment(work_product_id),
                    style={
                        "padding": "0.5rem 1rem",
                        "background": TEXT_PRIMARY,  # Charcoal, NOT orange
                        "color": "white",
                        "border": "none",
                        "border-radius": "6px",
                        "font-family": FONT_FAMILY,
                        "font-size": "0.8125rem",
                        "cursor": "pointer",
                        "align-self": "flex-end",
                    },
                    _hover={"background": "#1A1A1A"},
                ),
                spacing="2",
                width="100%",
                align="end",
            ),
            rx.fragment(),
        ),

        spacing="3",
        width="100%",
        style={"padding": "1rem 0"},
    )


def work_product_detail_view(work_product: dict) -> rx.Component:
    """Full view of a work product with content, citations, version history, and comments.

    Displays:
    - Title with optional anonymization badge and quality badge (US-703d)
    - Approval metadata (who and when)
    - Full content with proper formatting
    - Citations section if present
    - Version history section with restore capability (US-702c)
    - Comments section with add functionality
    """
    return rx.box(
        rx.vstack(
            # Header
            rx.hstack(
                rx.text(work_product["title"], style={
                    "font-family": FONT_FAMILY,
                    "font-weight": "600",
                    "font-size": "1.125rem",
                    "color": TEXT_PRIMARY,
                }),
                rx.spacer(),
                # Badges container for anonymization and quality (US-603, US-703d)
                rx.hstack(
                    # Show quality badge when work_product has quality_eval data (US-703d)
                    rx.cond(
                        work_product.get("quality_eval") != None,
                        quality_badge(work_product),
                        rx.fragment(),
                    ),
                    # Show anonymization badge when work_product has anonymization_audit data (US-603)
                    rx.cond(
                        work_product.get("anonymization_audit") != None,
                        anonymization_badge(work_product),
                        rx.fragment(),
                    ),
                    spacing="2",
                    align="start",
                ),
                width="100%",
                align="start",  # Changed from center to start for proper badge alignment
            ),

            # Metadata
            rx.hstack(
                rx.text(f"Approved by {work_product['approved_by']}", style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.75rem",
                    "color": TEXT_SECONDARY,
                }),
                rx.text("·", style={"color": TEXT_TERTIARY}),
                rx.text(format_relative_time(work_product["approved_at"]), style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.75rem",
                    "color": TEXT_TERTIARY,
                }),
                spacing="2",
            ),

            rx.divider(),

            # Content
            rx.box(
                rx.text(work_product["content"], style={
                    "font-family": FONT_FAMILY,
                    "font-size": "0.9375rem",
                    "color": TEXT_PRIMARY,
                    "line-height": "1.7",
                    "white-space": "pre-wrap",
                }),
                style={"padding": "1rem 0"},
            ),

            # Citations
            rx.cond(
                len(work_product.get("citations", [])) > 0,
                citations_section(work_product["citations"]),
                rx.fragment(),
            ),

            rx.divider(),

            # Version History (US-702c)
            version_history_section(),

            rx.divider(),

            # Comments
            work_product_comments_section(work_product["id"]),

            spacing="3",
            width="100%",
        ),
        style={
            "padding": "1.5rem",
            "background": BG_CARD,
            "border": f"1px solid {BORDER_LIGHT}",
            "border-radius": "8px",
        },
    )
