"""Step 2: Confirm Categories Component - Premium Jupiter Styling."""

import reflex as rx
from ..state import TaxState
from .ui import (
    premium_step_header, info_callout, error_callout, warning_callout, step_wrapper,
    JUPITER_ORANGE, JUPITER_TAN, TEXT_PRIMARY, TEXT_SECONDARY, BG_TERTIARY
)


def category_badge(category: str) -> rx.Component:
    """Category badge with hover glow effect."""
    return rx.box(
        rx.text(category, style={"font-size": "0.875rem", "font-weight": "500"}),
        class_name="category-badge",
    )


def step_2() -> rx.Component:
    """Step 2: User confirms suggested categories with premium Jupiter styling."""
    return step_wrapper(
        rx.vstack(
            # Premium step header with gradient title
            premium_step_header(
                icon_name="tags",
                title="Confirm Categories",
                description="Review the suggested tax categories. Adjust the selection if needed before searching.",
            ),

            # Main content card with glow effect
            rx.box(
                rx.vstack(
                    # User review callout
                    warning_callout("User Review Required: Confirm the categories to use for searching."),

                    # Show the question being analyzed
                    rx.box(
                        rx.vstack(
                            rx.text("Your Question:", style={
                                "font-size": "0.8rem",
                                "font-weight": "600",
                                "color": JUPITER_TAN,
                                "text-transform": "uppercase",
                                "letter-spacing": "0.05em",
                            }),
                            rx.text(
                                TaxState.request_text,
                                style={"color": TEXT_SECONDARY, "white-space": "pre-wrap", "font-size": "0.95rem"},
                            ),
                            spacing="2",
                            align="start",
                            width="100%",
                        ),
                        class_name="content-section",
                    ),

                    # Suggested categories display
                    rx.box(
                        rx.vstack(
                            rx.hstack(
                                rx.box(
                                    rx.icon("sparkles", size=14, color=JUPITER_TAN),
                                    class_name="icon-badge icon-badge-tan",
                                ),
                                rx.text("AI Suggested Categories", style={
                                    "font-size": "0.8rem",
                                    "font-weight": "600",
                                    "color": JUPITER_TAN,
                                    "text-transform": "uppercase",
                                    "letter-spacing": "0.05em",
                                }),
                                spacing="2",
                                align="center",
                            ),
                            rx.hstack(
                                rx.foreach(
                                    TaxState.suggested_categories,
                                    category_badge,
                                ),
                                wrap="wrap",
                                spacing="2",
                                style={"gap": "0.5rem"},
                            ),
                            spacing="3",
                            align="start",
                            width="100%",
                        ),
                        class_name="content-section content-section-highlight",
                    ),

                    # Category selection checkboxes
                    rx.box(
                        rx.vstack(
                            rx.text("Select Categories to Use:", style={
                                "font-size": "0.8rem",
                                "font-weight": "600",
                                "color": JUPITER_TAN,
                                "text-transform": "uppercase",
                                "letter-spacing": "0.05em",
                            }),
                            rx.vstack(
                                rx.foreach(
                                    TaxState.suggested_categories,
                                    lambda cat: rx.hstack(
                                        rx.checkbox(
                                            checked=TaxState.confirmed_categories.contains(cat),
                                            on_change=lambda checked, c=cat: TaxState.toggle_category(c),
                                        ),
                                        rx.text(cat, style={"font-size": "0.9rem", "color": TEXT_PRIMARY}),
                                        spacing="2",
                                        align="center",
                                        class_name="checkbox-row",
                                    ),
                                ),
                                spacing="3",
                                align="start",
                            ),
                            spacing="3",
                            align="start",
                            width="100%",
                        ),
                        class_name="content-section",
                    ),

                    # Error message
                    rx.cond(
                        TaxState.error_message != "",
                        error_callout(TaxState.error_message),
                        rx.fragment(),
                    ),

                    # Navigation buttons
                    rx.hstack(
                        rx.el.button(
                            rx.hstack(
                                rx.icon("arrow-left", size=16),
                                rx.text("Back"),
                                spacing="2",
                                align="center",
                            ),
                            on_click=TaxState.go_to_step_1,
                            class_name="btn-glow btn-glow-outline",
                        ),
                        rx.el.button(
                            rx.cond(
                                TaxState.is_loading,
                                rx.hstack(
                                    rx.spinner(size="1"),
                                    rx.text("Searching..."),
                                    spacing="2",
                                    align="center",
                                ),
                                rx.hstack(
                                    rx.text("Confirm & Search"),
                                    rx.icon("search", size=16),
                                    spacing="2",
                                    align="center",
                                ),
                            ),
                            on_click=TaxState.confirm_categories,
                            disabled=TaxState.is_loading,
                            class_name="btn-glow",
                        ),
                        justify="between",
                        width="100%",
                    ),

                    spacing="5",
                    width="100%",
                    padding="1.5rem",
                ),
                class_name="glow-card",
            ),

            spacing="6",
            align="center",
            width="100%",
        ),
        step_type="input",
    )
