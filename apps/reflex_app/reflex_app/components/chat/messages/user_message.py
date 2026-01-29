"""User message component."""

import reflex as rx


def user_message(msg) -> rx.Component:
    """User message bubble - right aligned with subtle khaki background."""
    return rx.box(
        rx.hstack(
            # Message content
            rx.box(
                rx.text(
                    msg["content"],
                    class_name="harvey-message-text",
                ),
                class_name="harvey-message-content",
            ),

            # User avatar - serif font to match
            rx.box(
                rx.text(
                    "U",
                    font_family="Georgia, 'Times New Roman', serif",
                    font_weight="400",
                    font_size="0.875rem",
                ),
                class_name="harvey-avatar harvey-avatar-user",
            ),

            spacing="3",
            align="start",
        ),
        class_name="harvey-message harvey-message-user",
    )
