"""Step 5: Review Draft Component - Premium Jupiter Styling with Two-Panel Layout."""

import reflex as rx
from ..state import TaxState
from .ui import (
    premium_step_header, warning_callout, error_callout, step_wrapper,
    JUPITER_ORANGE, JUPITER_TAN, EMERALD,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_TERTIARY
)


def source_doc_preview(doc: dict) -> rx.Component:
    """Source document preview accordion item."""
    filename = doc.get("filename", "Unknown")
    content = doc.get("content", "No content")

    return rx.accordion.item(
        header=rx.hstack(
            rx.box(
                rx.icon("file-text", size=12, color=TEXT_TERTIARY),
                class_name="icon-badge-small",
            ),
            rx.text(filename, style={"font-size": "0.75rem", "font-weight": "500", "color": TEXT_SECONDARY}),
            width="100%",
            align="center",
            spacing="2",
        ),
        content=rx.scroll_area(
            rx.text(
                content,
                style={"font-size": "0.75rem", "color": TEXT_SECONDARY, "white-space": "pre-wrap"},
            ),
            max_height="150px",
            style={"padding-right": "0.5rem"},
        ),
        value=filename,
    )


def step_5() -> rx.Component:
    """Step 5: User reviews and approves the synthesized draft with premium Jupiter styling."""
    return step_wrapper(
        rx.vstack(
            # Premium step header with gradient title
            premium_step_header(
                icon_name="file-check",
                title="Review Draft",
                description="Review the synthesized memorandum. Make sure all claims are accurate and properly sourced.",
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
                                rx.text("Synthesizing professional response...", style={"color": TEXT_PRIMARY, "font-weight": "500"}),
                                rx.text("This may take a moment.", style={"font-size": "0.875rem", "color": TEXT_TERTIARY}),
                                spacing="3",
                                align="center",
                            ),
                            class_name="loading-container",
                        ),
                        # Two-panel layout when not loading
                        rx.box(
                            # Main panel - Draft response
                            rx.box(
                                rx.vstack(
                                    # Review warning callout
                                    warning_callout("Human Review Required: Verify accuracy and completeness before approving."),

                                    # Draft response display
                                    rx.box(
                                        rx.vstack(
                                            rx.hstack(
                                                rx.box(
                                                    rx.icon("file-text", size=16, color=JUPITER_TAN),
                                                    class_name="icon-badge icon-badge-tan",
                                                ),
                                                rx.text("Draft Memorandum", style={
                                                    "font-size": "1rem",
                                                    "font-weight": "600",
                                                    "color": JUPITER_TAN,
                                                }),
                                                spacing="3",
                                                align="center",
                                            ),
                                            rx.divider(style={"border-color": "rgba(255, 255, 255, 0.08)"}),
                                            rx.scroll_area(
                                                rx.box(
                                                    rx.markdown(TaxState.draft_response),
                                                    class_name="workflow-markdown",
                                                ),
                                                max_height="500px",
                                                style={"padding-right": "0.5rem"},
                                            ),
                                            spacing="3",
                                            align="start",
                                            width="100%",
                                        ),
                                        class_name="draft-preview-box",
                                    ),
                                    spacing="4",
                                    width="100%",
                                ),
                                class_name="response-main",
                            ),

                            # Sidebar - Sources & Actions
                            rx.box(
                                # Source documents card
                                rx.box(
                                    rx.vstack(
                                        rx.text("Sources", class_name="response-sidebar-title"),
                                        rx.accordion.root(
                                            rx.foreach(
                                                TaxState.selected_files,
                                                source_doc_preview,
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

                                # Stats card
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

                                # Navigation buttons in sidebar
                                rx.vstack(
                                    rx.el.button(
                                        rx.hstack(
                                            rx.text("Approve & Finalize"),
                                            rx.icon("check", size=16),
                                            spacing="2",
                                            align="center",
                                            justify="center",
                                        ),
                                        on_click=TaxState.approve_draft,
                                        disabled=(TaxState.draft_response == "") | (TaxState.error_message != ""),
                                        class_name=rx.cond(
                                            (TaxState.draft_response == "") | (TaxState.error_message != ""),
                                            "btn-glow btn-glow-disabled",
                                            "btn-glow btn-glow-success",
                                        ),
                                        style={"width": "100%"},
                                    ),
                                    rx.el.button(
                                        rx.hstack(
                                            rx.icon("refresh-cw", size=14),
                                            rx.text("Regenerate"),
                                            spacing="2",
                                            align="center",
                                            justify="center",
                                        ),
                                        on_click=TaxState.regenerate_draft,
                                        class_name="btn-glow btn-glow-outline",
                                        style={"width": "100%"},
                                    ),
                                    rx.el.button(
                                        rx.hstack(
                                            rx.icon("arrow-left", size=14),
                                            rx.text("Back"),
                                            spacing="2",
                                            align="center",
                                            justify="center",
                                        ),
                                        on_click=TaxState.go_to_step_4,
                                        class_name="btn-glow btn-glow-outline",
                                        style={"width": "100%"},
                                    ),
                                    spacing="2",
                                    width="100%",
                                ),

                                class_name="response-sidebar",
                            ),

                            class_name="response-layout",
                        ),
                    ),

                    # Error message
                    rx.cond(
                        TaxState.error_message != "",
                        error_callout(TaxState.error_message),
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
        step_type="response",
    )
