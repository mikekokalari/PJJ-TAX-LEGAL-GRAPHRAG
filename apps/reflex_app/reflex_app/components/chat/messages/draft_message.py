"""Draft response message component."""

import reflex as rx
from ....state import TaxState
from .jupiter_message import jupiter_avatar


def annotation_popup() -> rx.Component:
    """Popup for adding annotations on text selection.

    Shows when TaxState.show_annotation_popup is True.
    Contains textarea for comment input, Cancel and Add Comment buttons.
    Positioned absolutely near selection.
    """
    return rx.cond(
        TaxState.show_annotation_popup,
        rx.box(
            rx.vstack(
                # Header showing selected text
                rx.text(
                    "Add Comment",
                    font_weight="600",
                    font_size="0.875rem",
                    color="var(--text-primary)",
                    margin_bottom="0.5rem",
                ),
                # Show the selected text (truncated if long)
                rx.box(
                    rx.text(
                        rx.cond(
                            TaxState.current_selection.length() > 50,
                            TaxState.current_selection[:50] + "...",
                            TaxState.current_selection,
                        ),
                        font_style="italic",
                        font_size="0.8rem",
                        color="var(--text-secondary)",
                    ),
                    background="#F5F5F3",
                    padding="0.5rem",
                    border_radius="4px",
                    margin_bottom="0.75rem",
                    width="100%",
                ),
                # Textarea for comment input
                rx.el.textarea(
                    value=TaxState.annotation_input,
                    on_change=TaxState.set_annotation_input,
                    placeholder="Add your comment...",
                    id="annotation-textarea",
                    class_name="annotation-textarea",
                    style={
                        "width": "100%",
                        "min_height": "80px",
                        "padding": "0.75rem",
                        "border": "1px solid #E8E8E8",
                        "border_radius": "6px",
                        "font_family": "Georgia, 'Times New Roman', serif",
                        "font_size": "0.875rem",
                        "resize": "vertical",
                        "outline": "none",
                    },
                ),
                # Action buttons
                rx.hstack(
                    rx.button(
                        "Cancel",
                        on_click=TaxState.cancel_annotation,
                        class_name="harvey-btn harvey-btn-secondary",
                    ),
                    rx.button(
                        "Add Comment",
                        on_click=TaxState.save_annotation,
                        class_name="harvey-btn harvey-btn-primary",
                    ),
                    spacing="2",
                    width="100%",
                    justify="end",
                    margin_top="0.75rem",
                ),
                spacing="1",
                width="100%",
            ),
            # Popup styling - positioned dynamically near selection (Issue 3 fix)
            position="fixed",
            style={
                "left": f"{TaxState.annotation_popup_x}px",
                "top": f"{TaxState.annotation_popup_y}px",
                "transform": "translateX(-50%)",
            },
            background="white",
            border="1px solid #E8E8E8",
            border_radius="8px",
            padding="1rem",
            box_shadow="0 4px 16px rgba(0, 0, 0, 0.12)",
            z_index="100",
            width="320px",
            font_family="Georgia, 'Times New Roman', serif",
        ),
        rx.fragment(),
    )


def draft_header() -> rx.Component:
    """Header with draft title, Edit button, and Add Note button."""
    return rx.hstack(
        rx.text(
            "Draft Response",
            font_weight="600",
            font_size="0.875rem",
            color="var(--text-secondary)",
        ),
        rx.hstack(
            # Add Note button (only in view mode)
            rx.cond(
                ~TaxState.draft_edit_mode,
                rx.button(
                    rx.hstack(
                        rx.icon("message-square-plus", size=14),
                        rx.text("Add Note"),
                        spacing="1",
                        align="center",
                    ),
                    on_click=TaxState.show_manual_annotation,
                    class_name="harvey-btn-ghost",
                    title="Select text below, then click to add a note",
                ),
                rx.fragment(),
            ),
            rx.cond(
                TaxState.draft_edit_mode,
                # Save button when in edit mode
                rx.button(
                    rx.hstack(
                        rx.icon("check", size=14),
                        rx.text("Done Editing"),
                        spacing="1",
                        align="center",
                    ),
                    on_click=TaxState.toggle_draft_edit_mode,
                    class_name="harvey-btn-ghost",
                ),
                # Edit button when in view mode
                rx.button(
                    rx.hstack(
                        rx.icon("pencil", size=14),
                        rx.text("Edit Draft"),
                        spacing="1",
                        align="center",
                    ),
                    on_click=TaxState.toggle_draft_edit_mode,
                    class_name="harvey-btn-ghost",
                ),
            ),
            spacing="2",
        ),
        justify="between",
        align="center",
        width="100%",
        margin_bottom="0.75rem",
    )


def draft_content() -> rx.Component:
    """Draft content area - toggles between view and edit mode.

    Both the editor and the view are always rendered to preserve container height.
    Visibility is toggled so switching modes doesn't cause layout shift.

    Note: Cursor preservation is handled by the universal cursor_fix.py script
    which is included in chat_page.py. The textarea ID 'draft-editor-textarea'
    is automatically recognized by that script.
    """
    return rx.box(
        # Edit mode: textarea wrapped in box for explicit width (Issue 2 fix)
        rx.box(
            rx.el.textarea(
                value=TaxState.draft_response,
                on_change=TaxState.update_draft_content,
                class_name="draft-editor",
                id="draft-editor-textarea",
                placeholder="Edit your draft response...",
                style={
                    "width": "100%",
                    "min_width": "100%",
                    "box_sizing": "border-box",
                },
            ),
            width="100%",
            min_width="100%",
            display=rx.cond(TaxState.draft_edit_mode, "block", "none"),
        ),
        # View mode: markdown with text selection handler and helper tip
        rx.vstack(
            rx.box(
                rx.markdown(
                    TaxState.draft_response,
                    class_name="harvey-draft-content",
                ),
                on_mouse_up=TaxState.handle_text_selection,
                cursor="text",  # Indicate text is selectable
                width="100%",
            ),
            # Helper tip for annotations
            rx.text(
                "Tip: Select text above to add an annotation, or click 'Add Note' to comment on the draft",
                font_size="0.75rem",
                color="var(--text-tertiary)",
                font_style="italic",
                margin_top="0.5rem",
            ),
            spacing="1",
            width="100%",
            display=rx.cond(TaxState.draft_edit_mode, "none", "flex"),
        ),
        width="100%",
    )


def annotation_item(annotation: dict) -> rx.Component:
    """Single annotation item for the sidebar.

    Shows selected text (quoted) and comment with delete button.
    Uses CSS truncation instead of .length() due to Reflex list[dict] typing limitations.
    """
    return rx.box(
        rx.vstack(
            # Header with delete button
            rx.hstack(
                rx.text(
                    "Annotation",
                    font_size="0.75rem",
                    font_weight="600",
                    color="var(--text-secondary)",
                ),
                rx.button(
                    rx.icon("x", size=12),
                    on_click=lambda: TaxState.delete_annotation(annotation["id"]),
                    class_name="harvey-btn-ghost",
                    padding="0.25rem",
                    min_width="auto",
                    height="auto",
                ),
                justify="between",
                align="center",
                width="100%",
            ),
            # Quoted selected text (CSS truncation - avoid .length() and string concat on dict values)
            rx.box(
                rx.hstack(
                    rx.text('"', font_style="italic", font_size="0.8rem", color="var(--text-secondary)"),
                    rx.text(
                        annotation["selected_text"],
                        font_style="italic",
                        font_size="0.8rem",
                        color="var(--text-secondary)",
                        style={
                            "display": "-webkit-box",
                            "-webkit-line-clamp": "2",
                            "-webkit-box-orient": "vertical",
                            "overflow": "hidden",
                            "text-overflow": "ellipsis",
                            "word-break": "break-word",
                            "flex": "1",
                        },
                    ),
                    rx.text('"', font_style="italic", font_size="0.8rem", color="var(--text-secondary)"),
                    spacing="0",
                    align="start",
                    width="100%",
                ),
                background="#F5F5F3",
                padding="0.5rem",
                border_radius="4px",
                width="100%",
            ),
            # Comment
            rx.text(
                annotation["comment"],
                font_size="0.875rem",
                color="var(--text-primary)",
            ),
            spacing="2",
            width="100%",
        ),
        class_name="annotation-item",
        padding="0.75rem",
        border="1px solid #E8E8E8",
        border_radius="6px",
        background="white",
        margin_bottom="0.5rem",
    )


def annotations_sidebar() -> rx.Component:
    """Sidebar showing list of annotations user has added.

    Shows when TaxState.draft_annotations has items.
    Each annotation shows: selected text (quoted) + comment.
    Each has delete button.
    Uses rx.foreach(TaxState.draft_annotations, ...).
    """
    return rx.cond(
        TaxState.draft_annotations.length() > 0,
        rx.box(
            rx.vstack(
                # Header
                rx.hstack(
                    rx.icon("message-square-text", size=16, color="var(--text-secondary)"),
                    rx.text(
                        "Your Annotations",
                        font_weight="600",
                        font_size="0.875rem",
                        color="var(--text-primary)",
                    ),
                    rx.text(
                        "(" + TaxState.draft_annotations.length().to(str) + ")",
                        font_size="0.875rem",
                        color="var(--text-secondary)",
                    ),
                    spacing="2",
                    align="center",
                ),
                # Annotations list
                rx.foreach(
                    TaxState.draft_annotations,
                    annotation_item,
                ),
                spacing="3",
                width="100%",
            ),
            class_name="annotations-sidebar",
            background="#FAFAF8",
            border="1px solid #E8E8E8",
            border_radius="8px",
            padding="1rem",
            margin_top="1rem",
            font_family="Georgia, 'Times New Roman', serif",
        ),
        rx.fragment(),
    )


def draft_message(msg) -> rx.Component:
    """Jupiter message with draft response for approval."""
    # Use current_step to determine if approved (step == 6)
    is_approved = TaxState.current_step == 6

    return rx.box(
        rx.hstack(
            # Jupiter avatar
            jupiter_avatar(),

            # Message content with draft
            rx.vstack(
                # Text content
                rx.text(
                    msg["content"],
                    class_name="harvey-message-text",
                ),

                # Draft container (position: relative for popup positioning)
                rx.box(
                    # Header with Edit button (only show if not approved)
                    rx.cond(
                        is_approved,
                        rx.fragment(),
                        draft_header(),
                    ),

                    # Draft content (view or edit mode)
                    draft_content(),

                    # Annotation popup (appears when show_annotation_popup is True)
                    annotation_popup(),

                    # Actions (if not approved)
                    rx.cond(
                        is_approved,
                        # Approved badge
                        rx.box(
                            rx.hstack(
                                rx.icon("check", size=14),
                                rx.text("Response approved"),
                                spacing="1",
                                align="center",
                            ),
                            class_name="harvey-confirmed-badge",
                            margin_top="1rem",
                        ),
                        # Action buttons
                        rx.hstack(
                            rx.button(
                                "Regenerate",
                                on_click=TaxState.regenerate_draft,
                                disabled=TaxState.is_loading,
                                class_name="harvey-btn harvey-btn-secondary",
                            ),
                            rx.button(
                                "Approve Response",
                                on_click=TaxState.approve_draft,
                                disabled=TaxState.is_loading,
                                class_name="harvey-btn harvey-btn-primary",
                            ),
                            spacing="3",
                            class_name="harvey-draft-actions",
                        ),
                    ),

                    # Annotations sidebar (shows when annotations exist)
                    annotations_sidebar(),

                    class_name="harvey-draft-container",
                    position="relative",  # For annotation popup positioning
                    width="100%",
                ),

                spacing="3",
                align="start",
                width="100%",
            ),

            spacing="3",
            align="start",
        ),
        class_name="harvey-message harvey-message-jupiter",
    )
