"""Document selection message component."""

import reflex as rx
from ....state import TaxState
from .jupiter_message import jupiter_avatar


def document_selection_message(msg) -> rx.Component:
    """Jupiter message with document cards for selection."""
    # Use current_step to determine if documents are confirmed (step > 4)
    is_confirmed = TaxState.current_step > 4

    return rx.box(
        rx.hstack(
            # Jupiter avatar
            jupiter_avatar(),

            # Message content with document cards
            rx.vstack(
                # Text content
                rx.text(
                    msg["content"],
                    class_name="harvey-message-text",
                ),

                # Document cards container - only show if documents exist
                rx.cond(
                    TaxState.recommended_files.length() > 0,
                    rx.box(
                        rx.vstack(
                            rx.foreach(
                                TaxState.recommended_files,
                                document_card,
                            ),
                            spacing="2",
                            width="100%",
                        ),
                        class_name="harvey-selection-container",
                        max_height="400px",
                        overflow_y="auto",
                    ),
                    # Empty state - clean, no bordered container
                    rx.fragment(),
                ),

                # Show warning when no sources available
                rx.cond(
                    (TaxState.recommended_files.length() == 0) & (TaxState.selected_past_response_names.length() == 0),
                    rx.box(
                        rx.hstack(
                            rx.icon("circle-alert", size=14, color="var(--color-warning)"),
                            rx.text(
                                "No documents or past responses found. Consider adjusting your question or categories.",
                                font_size="0.8125rem",
                                color="var(--text-secondary)",
                                font_family="Georgia, 'Times New Roman', serif",
                            ),
                            spacing="2",
                            align="center",
                        ),
                        padding="0.75rem",
                        background="rgba(245, 158, 11, 0.1)",
                        border_radius="var(--radius-md)",
                        margin_top="0.5rem",
                    ),
                    rx.fragment(),
                ),

                # Selection count and generate button
                rx.cond(
                    is_confirmed,
                    # Confirmed badge
                    rx.box(
                        rx.hstack(
                            rx.icon("check", size=14),
                            rx.text(
                                f"{TaxState.selected_file_names.length()} documents selected"
                            ),
                            spacing="1",
                            align="center",
                        ),
                        class_name="harvey-confirmed-badge",
                    ),
                    # Generate button
                    rx.hstack(
                        rx.text(
                            rx.cond(
                                TaxState.selected_file_names.length() > 0,
                                TaxState.selected_file_names.length().to_string() + " selected",
                                rx.cond(
                                    TaxState.selected_past_response_names.length() > 0,
                                    "Using past response",
                                    "Select documents"
                                )
                            ),
                            font_size="0.875rem",
                            color="var(--text-secondary)",
                        ),
                        rx.button(
                            "Select All",
                            on_click=TaxState.select_all_files,
                            disabled=TaxState.is_loading,
                            class_name="harvey-btn harvey-btn-secondary",
                        ),
                        rx.button(
                            rx.cond(
                                (TaxState.selected_file_names.length() == 0) & (TaxState.selected_past_response_names.length() > 0),
                                "Continue with Past Response",
                                "Generate Response"
                            ),
                            on_click=TaxState.synthesize_response,
                            # Allow if documents OR past responses selected
                            disabled=TaxState.is_loading | ((TaxState.selected_file_names.length() == 0) & (TaxState.selected_past_response_names.length() == 0)),
                            class_name="harvey-btn harvey-btn-primary",
                        ),
                        spacing="4",
                        align="center",
                        margin_top="0.75rem",
                    ),
                ),

                spacing="3",
                align="start",
                width="100%",
                max_width="640px",
            ),

            spacing="3",
            align="start",
        ),
        class_name="harvey-message harvey-message-jupiter",
    )


def document_card(doc) -> rx.Component:
    """Selectable document card with expandable content preview."""
    filename = doc["filename"]
    is_selected = TaxState.selected_file_names.contains(filename)
    is_confirmed = TaxState.current_step > 4
    is_expanded = TaxState.expanded_files.contains(filename)

    # Content preview component - shows content when expanded
    # Note: CSS handles truncation via max-height and overflow-y: auto
    # Reflex dict item Vars don't support slicing operations
    content_preview = rx.cond(
        is_expanded,
        rx.box(
            rx.markdown(
                doc["content"],
                class_name="file-preview-markdown",
            ),
            class_name="file-content-preview",
        ),
        rx.fragment(),
    )

    # Preview button - opens full-page overlay (Issue 1 fix)
    preview_button = rx.button(
        rx.hstack(
            rx.icon("eye", size=14),
            rx.text("Preview", font_size="0.75rem"),
            spacing="1",
            align="center",
        ),
        on_click=TaxState.open_file_preview(filename),
        class_name="harvey-btn-ghost",
        size="1",
        variant="ghost",
    )

    return rx.cond(
        is_confirmed,
        # Confirmed - only show selected documents
        rx.cond(
            is_selected,
            rx.box(
                rx.vstack(
                    rx.hstack(
                        # Checkbox (checked)
                        rx.box(
                            rx.icon("check", size=12, color="white"),
                            class_name="harvey-document-checkbox",
                            display="flex",
                            align_items="center",
                            justify_content="center",
                        ),

                        # Document info
                        rx.vstack(
                            rx.text(filename, class_name="harvey-document-title"),
                            spacing="1",
                            align="start",
                            flex="1",
                        ),

                        # Preview toggle
                        preview_button,

                        spacing="3",
                        align="start",
                        width="100%",
                    ),
                    # Content preview (expandable)
                    content_preview,
                    spacing="2",
                    width="100%",
                ),
                class_name="harvey-document-card selected",
            ),
            rx.fragment(),
        ),
        # Not confirmed - clickable card with preview option
        rx.box(
            rx.vstack(
                rx.hstack(
                    # Checkbox - clickable to toggle selection
                    rx.box(
                        rx.cond(
                            is_selected,
                            rx.icon("check", size=12, color="white"),
                            rx.fragment(),
                        ),
                        class_name="harvey-document-checkbox",
                        display="flex",
                        align_items="center",
                        justify_content="center",
                        on_click=TaxState.toggle_file(filename),
                        cursor="pointer",
                    ),

                    # Document info - clickable to select
                    rx.box(
                        rx.vstack(
                            rx.text(filename, class_name="harvey-document-title"),
                            spacing="1",
                            align="start",
                        ),
                        flex="1",
                        on_click=TaxState.toggle_file(filename),
                        cursor="pointer",
                    ),

                    # Preview toggle button (separate from card selection)
                    preview_button,

                    spacing="3",
                    align="start",
                    width="100%",
                ),
                # Content preview (expandable)
                content_preview,
                spacing="2",
                width="100%",
            ),
            class_name=rx.cond(
                is_selected,
                "harvey-document-card selected",
                "harvey-document-card"
            ),
        ),
    )


def past_responses_message(msg) -> rx.Component:
    """Jupiter message with past response cards for selection."""
    return rx.box(
        rx.hstack(
            # Jupiter avatar
            jupiter_avatar(),

            # Message content with past response cards
            rx.vstack(
                # Text content
                rx.text(
                    msg["content"],
                    class_name="harvey-message-text",
                ),

                # Past response cards container
                rx.box(
                    rx.vstack(
                        rx.foreach(
                            TaxState.past_responses,
                            past_response_card,
                        ),
                        spacing="2",
                        width="100%",
                    ),
                    class_name="harvey-selection-container",
                    max_height="300px",
                    overflow_y="auto",
                ),

                # Continue buttons
                rx.hstack(
                    rx.text(
                        TaxState.selected_past_response_names.length().to_string() + " selected",
                        font_size="0.875rem",
                        color="var(--text-secondary)",
                    ),
                    rx.button(
                        "Select All",
                        on_click=TaxState.select_all_past_responses,
                        disabled=TaxState.is_loading,
                        class_name="harvey-btn harvey-btn-secondary",
                    ),
                    rx.button(
                        "Search Documents",
                        on_click=TaxState.proceed_to_documents,
                        disabled=TaxState.is_loading,
                        class_name="harvey-btn harvey-btn-secondary",
                    ),
                    # Skip DB search and go straight to response generation
                    rx.cond(
                        TaxState.selected_past_response_names.length() > 0,
                        rx.button(
                            "Skip to Response",
                            on_click=TaxState.skip_to_synthesis,
                            disabled=TaxState.is_loading,
                            class_name="harvey-btn harvey-btn-primary",
                        ),
                        rx.fragment(),
                    ),
                    spacing="4",
                    align="center",
                    margin_top="0.75rem",
                ),

                spacing="3",
                align="start",
                width="100%",
                max_width="640px",
            ),

            spacing="3",
            align="start",
        ),
        class_name="harvey-message harvey-message-jupiter",
    )


def past_response_card(resp) -> rx.Component:
    """Selectable past response card with expandable content preview."""
    filename = resp["filename"]
    is_selected = TaxState.selected_past_response_names.contains(filename)
    is_expanded = TaxState.expanded_files.contains(filename)

    # Content preview component - shows content when expanded
    # Note: CSS handles truncation via max-height and overflow-y: auto
    # Reflex dict item Vars don't support slicing operations
    content_preview = rx.cond(
        is_expanded,
        rx.box(
            rx.markdown(
                resp["content"],
                class_name="file-preview-markdown",
            ),
            class_name="file-content-preview",
        ),
        rx.fragment(),
    )

    # Preview button - opens full-page overlay (Issue 1 fix)
    preview_button = rx.button(
        rx.hstack(
            rx.icon("eye", size=14),
            rx.text("Preview", font_size="0.75rem"),
            spacing="1",
            align="center",
        ),
        on_click=TaxState.open_file_preview(filename),
        class_name="harvey-btn-ghost",
        size="1",
        variant="ghost",
    )

    return rx.box(
        rx.vstack(
            rx.hstack(
                # Checkbox - clickable to toggle selection
                rx.box(
                    rx.cond(
                        is_selected,
                        rx.icon("check", size=12, color="white"),
                        rx.fragment(),
                    ),
                    class_name="harvey-document-checkbox",
                    display="flex",
                    align_items="center",
                    justify_content="center",
                    on_click=TaxState.toggle_past_response(filename),
                    cursor="pointer",
                ),

                # Response info - clickable to select
                rx.box(
                    rx.vstack(
                        rx.text(filename, class_name="harvey-document-title"),
                        spacing="1",
                        align="start",
                    ),
                    flex="1",
                    on_click=TaxState.toggle_past_response(filename),
                    cursor="pointer",
                ),

                # Preview toggle button (separate from card selection)
                preview_button,

                spacing="3",
                align="start",
                width="100%",
            ),
            # Content preview (expandable)
            content_preview,
            spacing="2",
            width="100%",
        ),
        class_name=rx.cond(
            is_selected,
            "harvey-document-card selected",
            "harvey-document-card"
        ),
    )
