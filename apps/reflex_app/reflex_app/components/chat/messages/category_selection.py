"""Category selection message component."""

import reflex as rx
from ....state import TaxState
from .jupiter_message import jupiter_avatar


def category_selection_message(msg) -> rx.Component:
    """Jupiter message with inline category selection pills."""
    # Access data using bracket notation for Reflex Vars
    # Check if categories are confirmed based on current_step (step > 2 means confirmed)
    is_confirmed = TaxState.current_step > 2

    return rx.box(
        rx.hstack(
            # Jupiter avatar
            jupiter_avatar(),

            # Message content with selection UI
            rx.vstack(
                # Text content
                rx.text(
                    msg["content"],
                    class_name="harvey-message-text",
                ),

                # Category selection container
                rx.box(
                    rx.hstack(
                        rx.foreach(
                            TaxState.suggested_categories,
                            category_pill,
                        ),
                        wrap="wrap",
                        spacing="2",
                    ),
                    class_name="harvey-selection-container",
                ),

                # Confirm button or confirmed badge
                rx.cond(
                    is_confirmed,
                    # Confirmed badge
                    rx.box(
                        rx.hstack(
                            rx.icon("check", size=14),
                            rx.text("Categories confirmed"),
                            spacing="1",
                            align="center",
                        ),
                        class_name="harvey-confirmed-badge",
                    ),
                    # Confirm button
                    rx.button(
                        "Confirm Categories",
                        on_click=TaxState.confirm_categories,
                        disabled=TaxState.is_loading | (TaxState.confirmed_categories.length() == 0),
                        class_name="harvey-btn harvey-btn-primary",
                        margin_top="0.75rem",
                    ),
                ),

                spacing="3",
                align="start",
                width="100%",
                max_width="600px",
            ),

            spacing="3",
            align="start",
        ),
        class_name="harvey-message harvey-message-jupiter",
    )


def category_pill(category: str) -> rx.Component:
    """Selectable category pill."""
    is_selected = TaxState.confirmed_categories.contains(category)
    is_confirmed = TaxState.current_step > 2

    return rx.cond(
        is_confirmed,
        # Confirmed - static pill
        rx.box(
            rx.hstack(
                rx.cond(
                    is_selected,
                    rx.icon("check", size=14),
                    rx.fragment(),
                ),
                rx.text(category),
                spacing="1",
                align="center",
            ),
            class_name=rx.cond(
                is_selected,
                "harvey-category-pill selected",
                "harvey-category-pill"
            ),
            opacity=rx.cond(is_selected, "1", "0.5"),
        ),
        # Not confirmed - clickable pill
        rx.box(
            rx.hstack(
                rx.cond(
                    is_selected,
                    rx.icon("check", size=14),
                    rx.fragment(),
                ),
                rx.text(category),
                spacing="1",
                align="center",
            ),
            class_name=rx.cond(
                is_selected,
                "harvey-category-pill selected",
                "harvey-category-pill"
            ),
            on_click=TaxState.toggle_category(category),
            cursor="pointer",
        ),
    )
