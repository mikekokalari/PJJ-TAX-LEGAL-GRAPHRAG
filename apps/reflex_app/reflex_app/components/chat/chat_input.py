"""Clean chat input component."""

import reflex as rx
from ...state import TaxState


# JavaScript for auto-resizing textarea only
# Cursor preservation is handled by the universal cursor_fix.py script
AUTO_RESIZE_SCRIPT = """
(function() {
    function autoResize(textarea) {
        textarea.style.height = 'auto';
        textarea.style.height = Math.min(textarea.scrollHeight, 200) + 'px';
    }

    function setupTextarea() {
        const textarea = document.getElementById('jupiter-chat-textarea');
        if (textarea && !textarea._autoResizeSetup) {
            textarea._autoResizeSetup = true;
            textarea.addEventListener('input', function(e) {
                autoResize(this);
            });
            autoResize(textarea);
        }
    }

    // Use MutationObserver to detect when textarea is added to DOM
    const observer = new MutationObserver(function(mutations) {
        setupTextarea();
    });

    observer.observe(document.body, { childList: true, subtree: true });

    // Initial setup
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', setupTextarea);
    } else {
        setupTextarea();
    }
})();
"""


# JavaScript for keyboard shortcuts (per Master_Frontend.md speed principle)
KEYBOARD_SHORTCUTS_SCRIPT = """
(function() {
    // Jupiter keyboard shortcuts per Master_Frontend.md speed principle
    document.addEventListener('keydown', function(e) {
        const isMac = navigator.platform.toUpperCase().indexOf('MAC') >= 0;
        const modifier = isMac ? e.metaKey : e.ctrlKey;

        // Cmd/Ctrl + K: Focus search
        if (modifier && e.key === 'k') {
            e.preventDefault();
            const searchInput = document.querySelector('[data-search-input]');
            if (searchInput) searchInput.focus();
        }

        // Cmd/Ctrl + N: New conversation
        if (modifier && e.key === 'n') {
            e.preventDefault();
            window.dispatchEvent(new CustomEvent('jupiter:new-chat'));
        }

        // Cmd/Ctrl + [: Toggle left sidebar
        if (modifier && e.key === '[') {
            e.preventDefault();
            window.dispatchEvent(new CustomEvent('jupiter:toggle-sidebar'));
        }

        // Cmd/Ctrl + ]: Toggle right panel
        if (modifier && e.key === ']') {
            e.preventDefault();
            window.dispatchEvent(new CustomEvent('jupiter:toggle-context'));
        }
    });

    // Listen for custom events and trigger Reflex events
    window.addEventListener('jupiter:new-chat', function() {
        // This will be connected to Reflex event in chat_page
    });
})();
"""


def chat_input_bar() -> rx.Component:
    """Simple centered input box with send button."""
    return rx.fragment(
        # Auto-resize script (event-driven, no polling)
        rx.script(AUTO_RESIZE_SCRIPT),
        # Keyboard shortcuts script
        rx.script(KEYBOARD_SHORTCUTS_SCRIPT),

        rx.box(
            rx.hstack(
                # Textarea with cursor position preservation
                rx.el.textarea(
                    placeholder="Ask Jupiter anything...",
                    value=TaxState.input_text,
                    on_change=TaxState.set_input_text,
                    class_name="jupiter-input-textarea",
                    rows=2,
                    id="jupiter-chat-textarea",
                    autocomplete="off",
                    spellcheck=False,
                ),

                # Send button
                rx.button(
                    rx.cond(
                        TaxState.is_loading,
                        rx.spinner(size="1"),
                        rx.text("Ask Jupiter"),
                    ),
                    on_click=TaxState.submit_chat_message,
                    disabled=TaxState.is_loading | (TaxState.input_text == ""),
                    class_name="jupiter-send-btn",
                ),

                spacing="3",
                align="end",
                width="100%",
            ),
            class_name="jupiter-input-box",
        ),
    )
