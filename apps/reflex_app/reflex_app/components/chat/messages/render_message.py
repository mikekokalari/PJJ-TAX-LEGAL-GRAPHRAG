"""Message router - renders appropriate component based on message type."""

import reflex as rx
from .user_message import user_message
from .jupiter_message import jupiter_message, welcome_message
from .loading_message import loading_message
from .category_selection import category_selection_message
from .document_selection import document_selection_message, past_responses_message
from .draft_message import draft_message
from .final_message import final_message


def render_message(msg) -> rx.Component:
    """Route message to appropriate component based on type.

    Uses nested rx.cond because rx.match doesn't work well with Var types.
    """
    return rx.cond(
        msg["type"] == "question",
        user_message(msg),
        rx.cond(
            msg["type"] == "welcome",
            welcome_message(msg),
            rx.cond(
                msg["type"] == "loading",
                loading_message(msg),
                rx.cond(
                    msg["type"] == "error",
                    error_message(msg),
                    rx.cond(
                        msg["type"] == "category_selection",
                        category_selection_message(msg),
                        rx.cond(
                            msg["type"] == "past_responses",
                            past_responses_message(msg),
                            rx.cond(
                                msg["type"] == "document_selection",
                                document_selection_message(msg),
                                rx.cond(
                                    msg["type"] == "draft_response",
                                    draft_message(msg),
                                    rx.cond(
                                        msg["type"] == "final_response",
                                        final_message(msg),
                                        # Default: simple jupiter text message
                                        jupiter_message(msg),
                                    ),
                                ),
                            ),
                        ),
                    ),
                ),
            ),
        ),
    )


def error_message(msg) -> rx.Component:
    """Error message component."""
    from .jupiter_message import jupiter_avatar

    return rx.box(
        rx.hstack(
            # Jupiter avatar
            jupiter_avatar(),

            # Error content
            rx.box(
                rx.hstack(
                    rx.icon("triangle-alert", size=16, color="var(--color-error)"),
                    rx.text(
                        msg["content"],
                        color="var(--color-error)",
                    ),
                    spacing="2",
                    align="center",
                ),
                padding="1rem",
                background="var(--color-error-light)",
                border_radius="var(--radius-md)",
                border="1px solid var(--color-error)",
            ),

            spacing="3",
            align="start",
        ),
        class_name="harvey-message harvey-message-jupiter",
    )
