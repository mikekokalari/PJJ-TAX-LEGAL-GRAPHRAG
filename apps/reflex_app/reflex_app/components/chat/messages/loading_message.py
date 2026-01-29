"""Loading/thinking message component."""

import reflex as rx
from .jupiter_message import jupiter_avatar


def loading_message(msg) -> rx.Component:
    """Jupiter loading/thinking indicator."""
    return rx.box(
        rx.hstack(
            # Jupiter avatar
            jupiter_avatar(),

            # Loading content
            rx.vstack(
                rx.text(
                    msg["content"],
                    font_size="0.875rem",
                    font_family="Georgia, 'Times New Roman', serif",
                    color="var(--text-secondary)",
                ),
                rx.hstack(
                    rx.box(class_name="harvey-loading-dot"),
                    rx.box(class_name="harvey-loading-dot"),
                    rx.box(class_name="harvey-loading-dot"),
                    class_name="harvey-loading-dots",
                ),
                spacing="2",
                align="start",
            ),

            spacing="3",
            align="start",
        ),
        class_name="harvey-message harvey-message-jupiter",
    )
