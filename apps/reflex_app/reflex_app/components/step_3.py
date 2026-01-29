"""Step 3: Past Responses Component - Premium Jupiter Styling."""

import reflex as rx
from ..state import TaxState
from .ui import (
    premium_step_header, info_callout, step_wrapper,
    JUPITER_ORANGE, JUPITER_TAN, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_TERTIARY, BG_TERTIARY
)


def past_response_card(response: dict) -> rx.Component:
    """Past response accordion item with premium styling."""
    filename = response.get("filename", "Unknown")
    content = response.get("content", response.get("summary", "No content available"))

    return rx.accordion.item(
        header=rx.hstack(
            rx.box(
                rx.icon("file-text", size=14, color=JUPITER_TAN),
                class_name="icon-badge icon-badge-tan",
            ),
            rx.text(filename, style={"font-size": "0.875rem", "font-weight": "500", "color": TEXT_PRIMARY}),
            width="100%",
            align="center",
            spacing="2",
        ),
        content=rx.box(
            rx.vstack(
                rx.text("Relevant Content:", style={
                    "font-size": "0.75rem",
                    "font-weight": "600",
                    "color": TEXT_TERTIARY,
                    "text-transform": "uppercase",
                    "letter-spacing": "0.05em",
                }),
                rx.scroll_area(
                    rx.text(
                        content,
                        style={"font-size": "0.875rem", "color": TEXT_SECONDARY, "white-space": "pre-wrap"},
                    ),
                    max_height="200px",
                    style={"padding-right": "0.5rem"},
                ),
                spacing="2",
                align="start",
                width="100%",
            ),
            class_name="accordion-content-box",
        ),
        value=filename,
        class_name="accordion-item-premium",
    )


def step_3() -> rx.Component:
    """Step 3: User selects relevant past responses with premium Jupiter styling."""
    return step_wrapper(
        rx.vstack(
            # Premium step header with gradient title
            premium_step_header(
                icon_name="history",
                title="Past Responses",
                description="Review similar past tax memoranda. Select any that are relevant to your question.",
            ),

            # Main content card with glow effect
            rx.box(
                rx.vstack(
                    # Loading state
                    rx.cond(
                        TaxState.is_loading,
                        rx.box(
                            rx.vstack(
                                rx.box(
                                    rx.spinner(size="3"),
                                    style={"color": JUPITER_ORANGE},
                                ),
                                rx.text("Searching past responses...", style={"color": TEXT_PRIMARY, "font-weight": "500"}),
                                spacing="3",
                                align="center",
                            ),
                            class_name="loading-container",
                        ),
                        rx.fragment(
                            # Results section
                            rx.cond(
                                TaxState.past_responses.length() > 0,
                                rx.vstack(
                                    # Info callout
                                    info_callout(f"Found {TaxState.past_responses.length()} past responses. Preview and select relevant ones."),

                                    # Preview accordion
                                    rx.box(
                                        rx.accordion.root(
                                            rx.foreach(
                                                TaxState.past_responses,
                                                past_response_card,
                                            ),
                                            type="multiple",
                                            collapsible=True,
                                            width="100%",
                                        ),
                                        class_name="accordion-container",
                                    ),

                                    # Selection checkboxes
                                    rx.box(
                                        rx.vstack(
                                            rx.text("Select Responses to Use:", style={
                                                "font-size": "0.8rem",
                                                "font-weight": "600",
                                                "color": JUPITER_TAN,
                                                "text-transform": "uppercase",
                                                "letter-spacing": "0.05em",
                                            }),
                                            rx.vstack(
                                                rx.foreach(
                                                    TaxState.past_response_options,
                                                    lambda name: rx.hstack(
                                                        rx.checkbox(
                                                            checked=TaxState.selected_past_response_names.contains(name),
                                                            on_change=lambda checked, n=name: TaxState.toggle_past_response(n),
                                                        ),
                                                        rx.text(name, style={"font-size": "0.9rem", "color": TEXT_PRIMARY}),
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
                                    spacing="4",
                                    width="100%",
                                ),
                                # No results
                                info_callout("No similar past responses found. You can continue to search the tax database."),
                            ),
                        ),
                    ),

                    # Navigation buttons (only show when not loading)
                    rx.cond(
                        ~TaxState.is_loading,
                        rx.hstack(
                            rx.el.button(
                                rx.hstack(
                                    rx.icon("arrow-left", size=16),
                                    rx.text("Back"),
                                    spacing="2",
                                    align="center",
                                ),
                                on_click=TaxState.go_to_step_2,
                                class_name="btn-glow btn-glow-outline",
                            ),
                            rx.el.button(
                                rx.hstack(
                                    rx.text("Search Documents"),
                                    rx.icon("database", size=16),
                                    spacing="2",
                                    align="center",
                                ),
                                on_click=TaxState.proceed_to_documents,
                                class_name="btn-glow",
                            ),
                            justify="between",
                            width="100%",
                        ),
                        rx.fragment(),
                    ),

                    spacing="5",
                    width="100%",
                ),
                class_name="glow-card",
            ),

            spacing="6",
            align="center",
            width="100%",
        ),
        step_type="selection",
    )
