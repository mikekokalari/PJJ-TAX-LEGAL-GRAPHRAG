"""Full-page file preview overlay component.

Issue 1 fix: Document preview should fill page like draft/final response.
"""

import reflex as rx
from ....state import TaxState


def file_preview_overlay() -> rx.Component:
    """Full-page overlay for previewing file/document content.

    Shows when TaxState.previewing_file is not empty.
    Features:
    - Semi-transparent backdrop (click to close)
    - Fixed position modal (90vw, max-width 800px, 80vh height)
    - Header with filename and close button
    - Scrollable content area using rx.markdown
    """
    return rx.cond(
        TaxState.previewing_file != "",
        rx.fragment(
            # Semi-transparent backdrop - click to close
            rx.box(
                on_click=TaxState.close_file_preview,
                style={
                    "position": "fixed",
                    "inset": "0",
                    "background": "rgba(0, 0, 0, 0.5)",
                    "z-index": "1999",
                    "cursor": "pointer",
                },
            ),
            # Modal content
            rx.box(
                rx.vstack(
                    # Header with filename and close button
                    rx.hstack(
                        rx.hstack(
                            rx.icon("file-text", size=18, color="var(--text-secondary)"),
                            rx.text(
                                TaxState.previewing_file,
                                font_weight="600",
                                font_size="1rem",
                                color="var(--text-primary)",
                            ),
                            spacing="2",
                            align="center",
                        ),
                        rx.icon_button(
                            rx.icon("x", size=18),
                            on_click=TaxState.close_file_preview,
                            variant="ghost",
                            size="2",
                            cursor="pointer",
                        ),
                        justify="between",
                        align="center",
                        width="100%",
                        padding_bottom="1rem",
                        border_bottom="1px solid var(--border-light)",
                    ),
                    # Scrollable content area
                    rx.scroll_area(
                        rx.box(
                            rx.markdown(
                                TaxState.previewing_file_content,
                                class_name="harvey-draft-content",
                            ),
                            padding="1rem",
                        ),
                        style={
                            "flex": "1",
                            "width": "100%",
                            "overflow_y": "auto",
                        },
                    ),
                    spacing="0",
                    width="100%",
                    height="100%",
                ),
                style={
                    "position": "fixed",
                    "top": "50%",
                    "left": "50%",
                    "transform": "translate(-50%, -50%)",
                    "width": "90vw",
                    "max-width": "800px",
                    "height": "80vh",
                    "background": "white",
                    "border-radius": "12px",
                    "box-shadow": "0 8px 32px rgba(0, 0, 0, 0.2)",
                    "z-index": "2000",
                    "padding": "1.5rem",
                    "display": "flex",
                    "flex-direction": "column",
                    "font-family": "Georgia, 'Times New Roman', serif",
                },
            ),
        ),
        rx.fragment(),
    )
