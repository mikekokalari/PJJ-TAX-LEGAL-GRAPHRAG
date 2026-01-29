"""Jupiter AI message component."""

import reflex as rx


def jupiter_avatar() -> rx.Component:
    """Jupiter AI avatar - Jupiter planet logo."""
    return rx.box(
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
            "width": "36px",
            "height": "36px",
            "min-width": "36px",
            "border-radius": "50%",
            "overflow": "hidden",
            "box-shadow": "0 2px 8px rgba(0, 0, 0, 0.06)",
            "display": "flex",
            "align-items": "center",
            "justify-content": "center",
        },
        class_name="harvey-avatar harvey-avatar-jupiter",
    )


def jupiter_message(msg) -> rx.Component:
    """Jupiter AI text message - left aligned with avatar."""
    return rx.box(
        rx.hstack(
            # Jupiter avatar
            jupiter_avatar(),

            # Message content
            rx.box(
                rx.text(
                    msg["content"],
                    class_name="harvey-message-text",
                ),
                class_name="harvey-message-content",
            ),

            spacing="3",
            align="start",
        ),
        class_name="harvey-message harvey-message-jupiter",
    )


def welcome_message(msg) -> rx.Component:
    """Welcome message with centered styling."""
    return rx.box(
        rx.vstack(
            rx.text(
                "Jupiter",
                class_name="harvey-welcome-title",
            ),
            rx.text(
                msg["content"],
                class_name="harvey-welcome-subtitle",
            ),
            spacing="2",
            align="center",
        ),
        class_name="harvey-welcome",
    )
