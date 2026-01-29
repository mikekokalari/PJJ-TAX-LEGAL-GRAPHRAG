"""Final response message component."""

import reflex as rx
from ....state import TaxState
from .jupiter_message import jupiter_avatar


def final_message(msg) -> rx.Component:
    """Jupiter message with final response and actions."""
    return rx.box(
        rx.hstack(
            # Jupiter avatar
            jupiter_avatar(),

            # Message content with final response
            rx.vstack(
                # Success badge
                rx.box(
                    rx.hstack(
                        rx.icon("circle-check", size=16),
                        rx.text("Response Complete"),
                        spacing="2",
                        align="center",
                    ),
                    background="var(--color-success-light)",
                    color="var(--color-success)",
                    padding="0.5rem 1rem",
                    border_radius="var(--radius-full)",
                    font_size="0.875rem",
                    font_weight="500",
                ),

                # Text content
                rx.text(
                    msg["content"],
                    class_name="harvey-message-text",
                    margin_top="0.5rem",
                ),

                # Final response container
                rx.box(
                    rx.markdown(
                        TaxState.final_response,
                        class_name="harvey-draft-content",
                    ),
                    class_name="harvey-draft-container",
                ),

                # Sources list
                rx.cond(
                    TaxState.selected_file_names.length() > 0,
                    rx.box(
                        rx.text(
                            "Sources:",
                            font_weight="600",
                            font_size="0.875rem",
                            margin_bottom="0.5rem",
                        ),
                        rx.vstack(
                            rx.foreach(
                                TaxState.selected_file_names,
                                lambda src: rx.hstack(
                                    rx.icon("file-text", size=14, color="var(--text-tertiary)"),
                                    rx.text(src, font_size="0.875rem", color="var(--text-secondary)"),
                                    spacing="2",
                                ),
                            ),
                            spacing="1",
                            align="start",
                        ),
                        margin_top="1rem",
                        padding="1rem",
                        background="var(--bg-sidebar)",
                        border_radius="var(--radius-md)",
                    ),
                    rx.fragment(),
                ),

                # Actions
                rx.hstack(
                    rx.button(
                        rx.hstack(
                            rx.icon("copy", size=16),
                            rx.text("Copy Response"),
                            spacing="2",
                        ),
                        on_click=rx.set_clipboard(TaxState.final_response),
                        class_name="harvey-btn harvey-btn-secondary",
                    ),
                    rx.button(
                        rx.hstack(
                            rx.icon("plus", size=16),
                            rx.text("New Query"),
                            spacing="2",
                        ),
                        on_click=TaxState.start_new_chat,
                        class_name="harvey-btn harvey-btn-primary",
                    ),
                    spacing="3",
                    margin_top="1rem",
                ),

                spacing="3",
                align="start",
                width="100%",
                max_width="700px",
            ),

            spacing="3",
            align="start",
        ),
        class_name="harvey-message harvey-message-jupiter",
    )
