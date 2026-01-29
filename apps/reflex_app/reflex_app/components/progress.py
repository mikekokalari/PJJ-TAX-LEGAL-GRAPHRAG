"""Combined Header + Progress Bar - Premium Glassmorphic Design.

This component merges the header and progress bar into a single unified
glassmorphic bar for a cleaner, more professional look.
"""

import reflex as rx
from ..state import TaxState

# Grey/Neutral Colors
ACCENT_GREY = "#6B6B6B"
ACCENT_GREY_LIGHT = "#9CA3AF"
EMERALD = "#10B981"
BG_PRIMARY = "#0a0a0a"


def progress_step_indicator(step_num: int) -> rx.Component:
    """Compact step indicator with glow effect for current step."""
    return rx.cond(
        TaxState.current_step > step_num,
        # Completed step - Emerald with checkmark
        rx.box(
            rx.icon("check", size=12, color="white"),
            class_name="progress-step-completed",
        ),
        rx.cond(
            TaxState.current_step == step_num,
            # Current step - Jupiter gradient with glow ring
            rx.box(
                rx.text(
                    str(step_num),
                    style={
                        "font-size": "0.7rem",
                        "font-weight": "700",
                        "color": BG_PRIMARY,
                    },
                ),
                class_name="progress-step-current",
            ),
            # Future step - Subtle outline
            rx.box(
                rx.text(
                    str(step_num),
                    style={
                        "font-size": "0.7rem",
                        "font-weight": "500",
                        "color": "rgba(255, 255, 255, 0.4)",
                    },
                ),
                class_name="progress-step-future",
            ),
        ),
    )


def progress_connector(step_num: int) -> rx.Component:
    """Animated connecting line between steps."""
    return rx.box(
        class_name=rx.cond(
            TaxState.current_step > step_num,
            "progress-connector progress-connector-completed",
            "progress-connector",
        ),
    )


def combined_header_bar() -> rx.Component:
    """Premium combined header + progress bar.

    Single unified glassmorphic bar with:
    - Logo and title on the left
    - Progress steps in the center
    - Step badge and reset button on the right
    """
    steps = [1, 2, 3, 4, 5, 6]

    return rx.box(
        rx.hstack(
            # LEFT: Logo and title
            rx.hstack(
                # Jupiter Logo
                rx.box(
                    rx.text(
                        "J",
                        style={
                            "font-size": "1.25rem",
                            "font-weight": "800",
                            "color": BG_PRIMARY,
                        },
                    ),
                    class_name="header-logo",
                ),
                # Title
                rx.vstack(
                    rx.text(
                        "Tax Workflow",
                        style={
                            "font-weight": "700",
                            "font-size": "0.95rem",
                            "color": "white",
                            "letter-spacing": "-0.025em",
                            "line-height": "1.2",
                        },
                    ),
                    rx.text(
                        "System",
                        style={
                            "font-size": "0.75rem",
                            "color": ACCENT_GREY_LIGHT,
                            "font-weight": "500",
                            "line-height": "1",
                        },
                    ),
                    spacing="0",
                    align="start",
                ),
                spacing="3",
                align="center",
            ),

            # CENTER: Progress steps
            rx.hstack(
                *[
                    rx.fragment(
                        progress_step_indicator(num),
                        rx.cond(
                            num < 6,
                            progress_connector(num),
                            rx.fragment(),
                        ),
                    )
                    for num in steps
                ],
                spacing="0",
                align="center",
                class_name="progress-steps-container",
            ),

            # RIGHT: Step badge and reset
            rx.hstack(
                # Current step badge
                rx.box(
                    rx.hstack(
                        rx.text(
                            f"Step {TaxState.current_step}",
                            style={
                                "font-size": "0.8rem",
                                "font-weight": "700",
                                "color": BG_PRIMARY,
                            },
                        ),
                        rx.text(
                            "·",
                            style={
                                "font-size": "0.8rem",
                                "color": "rgba(10, 10, 10, 0.5)",
                            },
                        ),
                        rx.text(
                            TaxState.current_step_name,
                            style={
                                "font-size": "0.8rem",
                                "color": "rgba(10, 10, 10, 0.8)",
                            },
                        ),
                        spacing="1",
                        align="center",
                    ),
                    class_name="step-badge",
                ),
                # Reset button
                rx.el.button(
                    rx.hstack(
                        rx.icon("rotate-ccw", size=14),
                        spacing="1",
                        align="center",
                    ),
                    on_click=TaxState.reset_workflow,
                    class_name="header-reset-btn",
                    title="Reset Workflow",
                ),
                spacing="3",
                align="center",
            ),

            justify="between",
            align="center",
            width="100%",
            style={
                "max-width": "90rem",
                "margin": "0 auto",
                "padding": "0 1.5rem",
            },
        ),
        class_name="workflow-header-bar",
    )


# Keep the old progress_bar function for backward compatibility during transition
def progress_bar() -> rx.Component:
    """Legacy progress bar - now part of combined_header_bar()."""
    return rx.fragment()  # Empty - functionality moved to combined_header_bar


# Keep the old header import working
def header() -> rx.Component:
    """Legacy header - now part of combined_header_bar()."""
    return rx.fragment()  # Empty - functionality moved to combined_header_bar
