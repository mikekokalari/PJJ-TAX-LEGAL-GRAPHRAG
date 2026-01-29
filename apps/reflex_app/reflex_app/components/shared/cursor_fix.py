"""Universal cursor preservation for all textareas in Reflex.

This module provides a JavaScript solution to fix cursor jumping in controlled
textareas when using Reflex's async state management.

Usage:
    1. Import and include cursor_fix_script() once in your main layout
    2. Add data-cursor-fix="true" attribute to any textarea that needs the fix

Example:
    rx.el.textarea(
        value=SomeState.text,
        on_change=SomeState.set_text,
        custom_attrs={"data-cursor-fix": "true"},
    )
"""

import reflex as rx


# Universal cursor preservation script - handles ALL textareas with data-cursor-fix attribute
CURSOR_FIX_SCRIPT = """
(function() {
    // Track cursor state per textarea (by element reference)
    const cursorStates = new WeakMap();

    function getCursorState(el) {
        if (!cursorStates.has(el)) {
            cursorStates.set(el, {
                targetCursor: { start: 0, end: 0 },
                lastInputTime: 0
            });
        }
        return cursorStates.get(el);
    }

    function setupCursorPreservation(textarea) {
        if (!textarea || textarea._cursorFixSetup) return;
        textarea._cursorFixSetup = true;

        const state = getCursorState(textarea);

        // Intercept value setter
        const proto = HTMLTextAreaElement.prototype;
        const nativeDescriptor = Object.getOwnPropertyDescriptor(proto, 'value');
        const nativeGet = nativeDescriptor.get;
        const nativeSet = nativeDescriptor.set;

        Object.defineProperty(textarea, 'value', {
            get: function() {
                return nativeGet.call(this);
            },
            set: function(newValue) {
                const hasFocus = document.activeElement === this;
                const st = getCursorState(this);

                nativeSet.call(this, newValue);

                // Restore cursor when focused and user recently interacted
                // 500ms window accounts for Reflex async roundtrip
                const timeSinceInput = Date.now() - st.lastInputTime;
                if (hasFocus && timeSinceInput < 500) {
                    const len = newValue.length;
                    const newStart = Math.min(st.targetCursor.start, len);
                    const newEnd = Math.min(st.targetCursor.end, len);
                    this.setSelectionRange(newStart, newEnd);
                }
            },
            configurable: true,
            enumerable: true
        });

        // Track input events
        textarea.addEventListener('input', function(e) {
            const st = getCursorState(this);
            st.lastInputTime = Date.now();
            st.targetCursor = {
                start: this.selectionStart,
                end: this.selectionEnd
            };
        });

        // Track mouse clicks
        textarea.addEventListener('mouseup', function() {
            const st = getCursorState(this);
            st.lastInputTime = Date.now();
            st.targetCursor = {
                start: this.selectionStart,
                end: this.selectionEnd
            };
        });

        // Track keyboard navigation
        textarea.addEventListener('keyup', function(e) {
            if (['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Home', 'End'].includes(e.key)) {
                const st = getCursorState(this);
                st.lastInputTime = Date.now();
                st.targetCursor = {
                    start: this.selectionStart,
                    end: this.selectionEnd
                };
            }
        });

        // Initialize cursor position on focus
        textarea.addEventListener('focus', function() {
            const st = getCursorState(this);
            st.targetCursor = {
                start: this.selectionStart,
                end: this.selectionEnd
            };
        });
    }

    function setupAllTextareas() {
        // Find all textareas with data-cursor-fix attribute
        const textareas = document.querySelectorAll('textarea[data-cursor-fix="true"]');
        textareas.forEach(setupCursorPreservation);

        // Also setup by specific IDs for backwards compatibility
        const knownIds = [
            'jupiter-chat-textarea',
            'draft-editor-textarea',
            'annotation-textarea',
            'work-product-comment-textarea',
            'step1-question-textarea'
        ];
        knownIds.forEach(id => {
            const el = document.getElementById(id);
            if (el) setupCursorPreservation(el);
        });
    }

    // Watch for new textareas being added to DOM
    const observer = new MutationObserver(function(mutations) {
        setupAllTextareas();
    });

    observer.observe(document.body, { childList: true, subtree: true });

    // Initial setup
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', setupAllTextareas);
    } else {
        setupAllTextareas();
    }
})();
"""


def cursor_fix_script() -> rx.Component:
    """Returns the cursor fix script component.

    Include this once in your main layout or page to enable cursor
    preservation for all textareas with data-cursor-fix="true" attribute.
    """
    return rx.script(CURSOR_FIX_SCRIPT)
