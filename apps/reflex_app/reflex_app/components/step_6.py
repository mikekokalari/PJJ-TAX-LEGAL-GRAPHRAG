"""Step 6: Complete Component - Premium Jupiter Styling with Two-Panel Layout."""

import reflex as rx
from ..state import TaxState
from .ui import (
    success_callout, step_wrapper,
    JUPITER_ORANGE, JUPITER_TAN, EMERALD,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_TERTIARY
)


def source_doc_reference(doc: dict) -> rx.Component:
    """Compact source document reference."""
    filename = doc.get("filename", "Unknown")
    content = doc.get("content", "No content")

    return rx.accordion.item(
        header=rx.hstack(
            rx.box(
                rx.icon("file-text", size=12, color=TEXT_TERTIARY),
                class_name="icon-badge-small",
            ),
            rx.text(filename, style={"font-size": "0.75rem", "font-weight": "500", "color": TEXT_TERTIARY}),
            width="100%",
            align="center",
            spacing="2",
        ),
        content=rx.scroll_area(
            rx.text(
                content,
                style={"font-size": "0.75rem", "color": TEXT_SECONDARY, "white-space": "pre-wrap"},
            ),
            max_height="100px",
            style={"padding-right": "0.5rem"},
        ),
        value=filename,
    )


def step_6() -> rx.Component:
    """Step 6: Final response display with premium Jupiter styling."""
    return step_wrapper(
        rx.vstack(
            # Success header with gradient styling
            rx.vstack(
                rx.box(
                    rx.icon("circle-check", size=32, color="white"),
                    class_name="success-icon-large",
                ),
                rx.el.h1(
                    "Tax Analysis Complete",
                    class_name="gradient-title gradient-title-success",
                ),
                rx.text(
                    "Your tax memorandum has been generated successfully.",
                    style={"color": TEXT_SECONDARY, "text-align": "center"},
                ),
                spacing="3",
                align="center",
            ),

            # Main content card with glow effect
            rx.box(
                rx.vstack(
                    # Two-panel layout
                    rx.box(
                        # Main panel - Final response
                        rx.box(
                            rx.vstack(
                                # Success callout
                                success_callout("The response has been finalized. You can copy or export it below."),

                                # Final response display
                                rx.box(
                                    rx.vstack(
                                        rx.hstack(
                                            rx.box(
                                                rx.icon("file-check", size=16, color=EMERALD),
                                                class_name="icon-badge icon-badge-emerald",
                                            ),
                                            rx.text("Final Memorandum", style={
                                                "font-size": "1rem",
                                                "font-weight": "600",
                                                "color": JUPITER_TAN,
                                            }),
                                            rx.spacer(),
                                            rx.el.button(
                                                rx.hstack(
                                                    rx.icon("copy", size=14),
                                                    rx.text("Copy", style={"font-size": "0.875rem"}),
                                                    spacing="1",
                                                ),
                                                on_click=rx.set_clipboard(TaxState.final_response),
                                                class_name="copy-btn",
                                            ),
                                            spacing="3",
                                            align="center",
                                            width="100%",
                                        ),
                                        rx.divider(style={"border-color": "rgba(16, 185, 129, 0.3)"}),
                                        rx.scroll_area(
                                            rx.box(
                                                rx.markdown(TaxState.final_response),
                                                class_name="workflow-markdown",
                                            ),
                                            max_height="500px",
                                            style={"padding-right": "0.5rem"},
                                        ),
                                        spacing="3",
                                        align="start",
                                        width="100%",
                                    ),
                                    class_name="final-response-box",
                                ),
                                spacing="4",
                                width="100%",
                            ),
                            class_name="response-main",
                        ),

                        # Sidebar - Sources, Stats & Actions
                        rx.box(
                            # Source documents card
                            rx.box(
                                rx.vstack(
                                    rx.text("Sources", class_name="response-sidebar-title"),
                                    rx.accordion.root(
                                        rx.foreach(
                                            TaxState.selected_files,
                                            source_doc_reference,
                                        ),
                                        type="multiple",
                                        collapsible=True,
                                        width="100%",
                                    ),
                                    spacing="2",
                                    align="start",
                                    width="100%",
                                ),
                                class_name="response-sidebar-card",
                            ),

                            # Summary stats card
                            rx.box(
                                rx.vstack(
                                    rx.text("Summary", class_name="response-sidebar-title"),
                                    rx.vstack(
                                        rx.hstack(
                                            rx.icon("tags", size=12, color=JUPITER_TAN),
                                            rx.text(
                                                f"{TaxState.confirmed_categories.length()} categories",
                                                style={"font-size": "0.75rem", "color": TEXT_SECONDARY},
                                            ),
                                            spacing="2",
                                            align="center",
                                        ),
                                        rx.hstack(
                                            rx.icon("file-text", size=12, color=EMERALD),
                                            rx.text(
                                                f"{TaxState.selected_file_names.length()} documents",
                                                style={"font-size": "0.75rem", "color": TEXT_SECONDARY},
                                            ),
                                            spacing="2",
                                            align="center",
                                        ),
                                        rx.hstack(
                                            rx.icon("hash", size=12, color=TEXT_TERTIARY),
                                            rx.text(
                                                f"Session: {TaxState.short_session_id}",
                                                style={"font-size": "0.75rem", "color": TEXT_TERTIARY},
                                            ),
                                            spacing="2",
                                            align="center",
                                        ),
                                        spacing="2",
                                        align="start",
                                        width="100%",
                                    ),
                                    spacing="2",
                                    align="start",
                                    width="100%",
                                ),
                                class_name="response-sidebar-card",
                            ),

                            # Action buttons
                            rx.vstack(
                                rx.el.button(
                                    rx.hstack(
                                        rx.icon("rotate-ccw", size=14),
                                        rx.text("Start New Analysis"),
                                        spacing="2",
                                        align="center",
                                        justify="center",
                                    ),
                                    on_click=TaxState.reset_workflow,
                                    class_name="btn-glow btn-glow-secondary",
                                    style={"width": "100%"},
                                ),
                                spacing="2",
                                width="100%",
                            ),

                            class_name="response-sidebar",
                        ),

                        class_name="response-layout",
                    ),

                    spacing="5",
                    width="100%",
                ),
                class_name="glow-card glow-card-success",
            ),

            spacing="6",
            align="center",
            width="100%",
        ),
        step_type="response",
    )
