"""Step 1: Enter Question Component - Premium Jupiter Styling."""

import reflex as rx
from ..state import TaxState
from .ui import (
    premium_step_header, info_callout, error_callout, step_wrapper,
    JUPITER_ORANGE, TEXT_PRIMARY, TEXT_TERTIARY, BG_SECONDARY
)


def step_1() -> rx.Component:
    """Step 1: User enters their tax question with premium Jupiter styling."""
    return step_wrapper(
        rx.vstack(
            # Premium step header with gradient title
            premium_step_header(
                icon_name="message-square",
                title="Enter Tax Question",
                description="Submit your tax question for analysis. Our AI will categorize it and search for relevant information.",
            ),

            # Main content card with glow effect
            rx.box(
                rx.vstack(
                    # Info callout
                    info_callout("Enter your question below to get started with the analysis."),

                    # Text area with glow-on-focus effect
                    rx.el.textarea(
                        placeholder="E.g., We have a Vietnam subsidiary that imports pharmaceutical products. What are the key transfer pricing considerations for intra-group transactions?",
                        value=TaxState.request_text,
                        on_change=TaxState.set_request_text,
                        id="step1-question-textarea",
                        class_name="input-glow",
                        style={
                            "min-height": "180px",
                            "width": "100%",
                            "resize": "vertical",
                        },
                    ),

                    # Error message
                    rx.cond(
                        TaxState.error_message != "",
                        error_callout(TaxState.error_message),
                        rx.fragment(),
                    ),

                    # Submit button with glow effect
                    rx.el.button(
                        rx.cond(
                            TaxState.is_loading,
                            rx.hstack(
                                rx.spinner(size="1"),
                                rx.text("Analyzing..."),
                                spacing="2",
                                align="center",
                            ),
                            rx.hstack(
                                rx.text("Submit & Analyze"),
                                rx.icon("send", size=16),
                                spacing="2",
                                align="center",
                            ),
                        ),
                        on_click=TaxState.submit_question,
                        disabled=TaxState.is_loading,
                        class_name="btn-glow btn-glow-full",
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
