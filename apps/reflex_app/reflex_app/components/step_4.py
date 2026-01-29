"""Step 4: Source Documents Component - Premium Jupiter Styling."""

import reflex as rx
from ..state import TaxState
from .ui import (
    premium_step_header, info_callout, error_callout, step_wrapper,
    JUPITER_ORANGE, JUPITER_TAN, EMERALD,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_TERTIARY, BG_TERTIARY
)


def document_card(doc: dict) -> rx.Component:
    """Document accordion item with premium styling."""
    filename = doc.get("filename", "Unknown")
    content = doc.get("content", doc.get("summary", "No content available"))
    category = doc.get("category", "Unknown")

    return rx.accordion.item(
        header=rx.hstack(
            rx.box(
                rx.icon("file-code", size=14, color=EMERALD),
                class_name="icon-badge icon-badge-emerald",
            ),
            rx.text(filename, style={"font-size": "0.875rem", "font-weight": "500", "color": TEXT_PRIMARY}),
            rx.spacer(),
            rx.el.span(
                category,
                class_name="category-badge-small",
            ),
            width="100%",
            align="center",
            spacing="2",
        ),
        content=rx.box(
            rx.vstack(
                rx.text("Document Content:", style={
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


def step_4() -> rx.Component:
    """Step 4: User selects source documents with premium Jupiter styling."""
    return step_wrapper(
        rx.vstack(
            # Premium step header with gradient title
            premium_step_header(
                icon_name="database",
                title="Source Documents",
                description="Review relevant tax regulations and documents. Select the ones to include in your response.",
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
                                rx.text("Searching tax database...", style={"color": TEXT_PRIMARY, "font-weight": "500"}),
                                spacing="3",
                                align="center",
                            ),
                            class_name="loading-container",
                        ),
                        rx.fragment(
                            # Results section
                            rx.cond(
                                TaxState.recommended_files.length() > 0,
                                rx.vstack(
                                    # Info callout
                                    info_callout(f"Found {TaxState.recommended_files.length()} relevant documents. Select the ones to use."),

                                    # Preview accordion
                                    rx.box(
                                        rx.accordion.root(
                                            rx.foreach(
                                                TaxState.recommended_files,
                                                document_card,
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
                                            rx.text("Select Documents to Use:", style={
                                                "font-size": "0.8rem",
                                                "font-weight": "600",
                                                "color": JUPITER_TAN,
                                                "text-transform": "uppercase",
                                                "letter-spacing": "0.05em",
                                            }),
                                            rx.vstack(
                                                rx.foreach(
                                                    TaxState.document_options,
                                                    lambda name: rx.hstack(
                                                        rx.checkbox(
                                                            checked=TaxState.selected_file_names.contains(name),
                                                            on_change=lambda checked, n=name: TaxState.toggle_file(n),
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
                                        class_name="content-section content-section-emerald",
                                    ),

                                    # Selection count badge
                                    rx.cond(
                                        TaxState.selected_file_names.length() > 0,
                                        rx.box(
                                            rx.hstack(
                                                rx.icon("check", size=14, color=EMERALD),
                                                rx.text(
                                                    f"{TaxState.selected_file_names.length()} documents selected",
                                                    style={"font-size": "0.875rem", "font-weight": "500", "color": EMERALD},
                                                ),
                                                spacing="2",
                                                align="center",
                                            ),
                                            class_name="selection-badge selection-badge-emerald",
                                        ),
                                        rx.fragment(),
                                    ),
                                    spacing="4",
                                    width="100%",
                                ),
                                # No results
                                error_callout("No relevant documents found in the tax database."),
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
                                on_click=TaxState.go_to_step_3,
                                class_name="btn-glow btn-glow-outline",
                            ),
                            rx.el.button(
                                rx.hstack(
                                    rx.text("Synthesize Response"),
                                    rx.icon("sparkles", size=16),
                                    spacing="2",
                                    align="center",
                                ),
                                on_click=TaxState.synthesize_response,
                                disabled=TaxState.selected_file_names.length() == 0,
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
