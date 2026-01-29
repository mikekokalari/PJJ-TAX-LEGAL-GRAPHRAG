"""
TaxState - Centralized state management for the Tax Workflow System.

Workflow:
    Step 0: Landing Page        - Jupiter landing page
    Step 1: Enter Question      - User submits tax question, AI categorizes
    Step 2: Confirm Categories  - User confirms/adjusts categories
    Step 3: Past Responses      - System searches, user selects past memoranda
    Step 4: Source Documents    - System searches, user selects regulations
    Step 5: Review Draft        - System synthesizes, user reviews/approves
    Step 6: Complete            - Final response displayed

Chat UI Integration:
    The chat-based UI wraps the same 6-step workflow. Each step transition
    appends messages to the chat thread. The underlying orchestrator calls
    remain unchanged.
"""

import reflex as rx
import uuid
from pathlib import Path
from datetime import datetime
from typing import TypedDict, List, Optional, Literal


# =============================================================================
# DATA STRUCTURES - TypedDict definitions for Project Bar (US-502)
# =============================================================================
# These TypedDict classes document the exact structure of data used in the
# project management system. They connect to the 6-level knowledge hierarchy:
# - Level 5 (Project): Shared work products within project team
# - Level 6 (Individual): Private sessions, ephemeral, 30-day retention
#
# ID Format Conventions:
# - Projects: "proj_{uuid}"
# - Sessions: "session_{uuid}"
# - Work Products: "wp_{uuid}"
# - Activities: "activity_{uuid}"
#
# Timestamps: All use ISO 8601 format (e.g., "2025-01-22T10:00:00")
# =============================================================================


class ProjectMember(TypedDict):
    """A member of a project with role-based permissions.

    Roles determine what actions a member can perform:
    - partner: Full control (create, approve, share, delete)
    - senior: Can create sessions but not approve
    - junior: Can view and work in sessions only
    - guest: Read-only access
    """
    user_id: str
    name: str
    role: Literal["partner", "senior", "junior", "guest"]
    permissions: Literal["full", "edit", "view"]


class Project(TypedDict):
    """A project represents Level 5 in the knowledge hierarchy.

    Projects are shared spaces for a specific client engagement.
    Work products created within projects are visible to all team members.

    The context_chain connects the project to the 6-level hierarchy:
    ["global", "vietnam", "hanoi", "tax_advisory", "nam_long"]
    This enables proper inheritance of house views and knowledge.
    """
    id: str  # Format: "proj_{uuid}"
    name: str
    client: str
    status: Literal["active", "archived", "completed"]
    created_at: str  # ISO 8601 format
    created_by: str  # user_id
    context_chain: List[str]  # ["global", "vietnam", "hanoi", "tax_advisory", "nam_long"]
    members: List[ProjectMember]
    work_products_count: int
    last_activity: str  # ISO 8601 format


class PrivateSession(TypedDict):
    """A private session represents Level 6 (Individual) in the hierarchy.

    Sessions are ephemeral and private to the individual user.
    They have a TTL (time-to-live) of 30 days by default and are
    automatically cleared after this period.

    Sessions can optionally belong to a project (project_id).
    Unassigned sessions appear in the "Private" tab of the project bar.

    Key distinction from WorkProduct:
    - Sessions: Private, ephemeral, Level 6
    - Work Products: Shared, permanent, Level 5
    """
    id: str  # Format: "session_{uuid}"
    title: str
    project_id: Optional[str]  # Can be unassigned (None)
    created_at: str  # ISO 8601 format
    messages: List[dict]  # Chat history
    is_private: Literal[True]  # Always true for sessions
    ttl_days: int  # Default 30 - auto-cleared after


class WorkProduct(TypedDict):
    """A work product represents partner-approved content at Level 5.

    Work products are the permanent record of approved tax advice.
    They always belong to a project (Level 5 ownership enforced).

    When a work product is promoted to higher levels (Team, Office, etc.),
    it is anonymized to protect client confidentiality. The is_anonymized
    flag and anonymization_audit track this process.

    Key distinction from PrivateSession:
    - Work Products: Shared, permanent, Level 5
    - Sessions: Private, ephemeral, Level 6
    """
    id: str  # Format: "wp_{uuid}"
    title: str
    content: str
    citations: List[dict]
    created_by: str  # user_id
    created_at: str  # ISO 8601 format
    approved_by: str  # partner user_id (required for work products)
    approved_at: str  # ISO 8601 format
    project_id: str  # Required - always belongs to project (Level 5)
    tags: List[str]
    is_anonymized: bool  # True if promoted beyond project
    anonymization_audit: Optional[dict]  # What was redacted (for Phase 6)


class ProjectActivity(TypedDict):
    """An activity event in the project activity feed.

    Tracks team collaboration events within a project.
    The action field captures the type of event that occurred.

    Activity types:
    - created_session: User started a new session
    - approved_work_product: Partner approved a response
    - added_comment: User commented on a work product
    - shared_session: User shared session for review
    - joined_project: User was added to project team
    """
    id: str  # Format: "activity_{uuid}"
    user_id: str
    user_name: str
    action: Literal["created_session", "approved_work_product", "added_comment", "shared_session", "joined_project"]
    timestamp: str  # ISO 8601 format
    project_id: str
    metadata: Optional[dict]  # Action-specific data


# Module-level orchestrator cache for performance
# Initialized lazily on first use, reused across all sessions
_ORCHESTRATOR_CACHE: dict = {
    "instance": None,
    "initialized": False,
}


def _prewarm_orchestrator():
    """Pre-warm orchestrator cache on app startup.

    Eliminates 2-3 second lag on first user request.
    """
    global _ORCHESTRATOR_CACHE

    if _ORCHESTRATOR_CACHE["initialized"]:
        return

    try:
        from pjj_tax_legal.agent import Agent
        from pjj_tax_legal.orchestrator import TaxOrchestrator

        project_root = Path(__file__).resolve().parent.parent.parent.parent
        data_path = project_root / "data" / "tax_legal"

        print("[TaxState] Pre-warming orchestrator cache...")
        agent = Agent(memory_path=str(data_path))
        orchestrator = TaxOrchestrator(agent, data_path)

        _ORCHESTRATOR_CACHE["instance"] = orchestrator
        _ORCHESTRATOR_CACHE["initialized"] = True
        print("[TaxState] Orchestrator pre-warmed successfully")
    except Exception as e:
        print(f"[TaxState] Pre-warming failed (will retry on first request): {e}")


def _reset_orchestrator_cache():
    """Reset the orchestrator cache (for testing or error recovery).

    Forces re-initialization on next request.
    """
    global _ORCHESTRATOR_CACHE
    _ORCHESTRATOR_CACHE["instance"] = None
    _ORCHESTRATOR_CACHE["initialized"] = False
    print("[TaxState] Orchestrator cache reset")


class TaxState(rx.State):
    """Centralized state for the tax workflow."""

    # =========================================================================
    # WORKFLOW STATE
    # =========================================================================
    current_step: int = 0  # 0 = Landing, 1-6 = Workflow
    is_loading: bool = False
    error_message: str = ""
    session_id: str = ""

    # =========================================================================
    # STEP 1: ENTER QUESTION
    # =========================================================================
    request_text: str = ""

    @rx.event
    def set_request_text(self, value: str):
        """Set the request text."""
        self.request_text = value

    # =========================================================================
    # STEP 2: CONFIRM CATEGORIES
    # =========================================================================
    suggested_categories: list[str] = []
    confirmed_categories: list[str] = []

    # =========================================================================
    # STEP 3: PAST RESPONSES
    # =========================================================================
    past_responses: list[dict] = []
    selected_past_response_names: list[str] = []

    # =========================================================================
    # STEP 4: SOURCE DOCUMENTS
    # =========================================================================
    recommended_files: list[dict] = []
    selected_file_names: list[str] = []
    expanded_files: list[str] = []  # Files with content preview expanded

    # =========================================================================
    # STEP 5: REVIEW DRAFT
    # =========================================================================
    draft_response: str = ""

    # Draft editing state (US-401)
    draft_edit_mode: bool = False  # Whether user is editing the draft
    draft_annotations: list[dict] = []  # [{id, selected_text, comment}]
    original_draft: str = ""  # Saved copy of draft before editing
    show_annotation_popup: bool = False  # Show popup for adding annotation
    annotation_input: str = ""  # Current annotation comment input
    current_selection: str = ""  # Currently selected text for annotation
    annotation_popup_x: int = 0  # X coordinate for popup positioning
    annotation_popup_y: int = 0  # Y coordinate for popup positioning

    # File preview overlay state (Issue 1 fix)
    previewing_file: str = ""  # Filename of file being previewed
    previewing_file_content: str = ""  # Content to display in overlay

    # =========================================================================
    # STEP 6: COMPLETE
    # =========================================================================
    final_response: str = ""

    # =========================================================================
    # CHAT UI STATE
    # =========================================================================
    messages: list[dict] = []
    input_text: str = ""
    use_chat_ui: bool = True  # Toggle between chat and step UI

    # =========================================================================
    # HISTORY SIDEBAR STATE
    # =========================================================================
    conversation_history: list[dict] = []  # List of past conversations
    current_conversation_id: str = ""  # ID of currently active conversation
    sidebar_open: bool = True  # Whether sidebar is expanded

    # =========================================================================
    # PROJECT MANAGEMENT STATE
    # =========================================================================
    # Basic project info (legacy)
    projects: list[dict] = []  # [{id, name, created_at}]
    current_project_id: str = ""  # Active project for new conversations
    project_filter: str = "all"  # "all" | project_id | "ungrouped"

    # =========================================================================
    # PROJECT BAR STATE (Enhanced) - US-501
    # Replaces simple conversation history with enterprise project management.
    #
    # Data Architecture Connection:
    # - Level 5 (Project): Shared work products within project team
    # - Level 6 (Individual): Private sessions, ephemeral, 30-day retention
    # =========================================================================

    # Project structure - Level 5 shared space
    # Each project: {id, name, client, status, created_at, created_by, context_chain, members, work_products_count, last_activity}
    active_project_id: str = ""  # Currently selected project (different from current_project_id for backwards compat)
    project_view_mode: str = "list"  # "list" | "detail" | "settings"

    # Session management - Level 6 individual ephemeral
    # Each session: {id, title, project_id (optional), created_at, messages, is_private, ttl_days}
    private_sessions: list[dict] = []
    active_session_id: str = ""

    # Work products - Level 5 shared within project (partner-approved responses)
    # Each work product: {id, title, content, citations, created_by, created_at, approved_by, approved_at, project_id, tags, is_anonymized}
    project_work_products: list[dict] = []

    # Activity feed - team collaboration events
    # Each activity: {id, user_id, user_name, action, timestamp, project_id, metadata}
    project_activities: list[dict] = []

    # UI State for project bar
    project_bar_expanded: bool = True  # Whether project bar section is expanded
    project_bar_section: str = "projects"  # "projects" | "team" | "private"
    show_project_members: bool = False  # Show members popover
    show_project_settings: bool = False  # Show settings modal
    show_promotion_success: bool = False  # Show work product promotion success toast
    show_all_activities: bool = False  # Show all activities in feed (vs last 5)

    # Work product comments state (US-511)
    work_product_comments: list[dict] = []  # {id, user_id, user_name, content, timestamp, work_product_id}
    new_comment_text: str = ""
    selected_work_product_id: str = ""

    # Audit details expansion state (US-603)
    show_audit_details: bool = False  # Partners can expand to see anonymization audit

    # Telemetry state (US-701c)
    # Tracks workflow performance metrics for display
    total_tokens: int = 0  # Total tokens used across all steps
    workflow_latency_ms: float = 0.0  # Total workflow latency in milliseconds
    step_telemetry: list[dict] = []  # Per-step breakdown: {step_name, tokens, latency_ms}
    show_telemetry_expanded: bool = False  # Whether telemetry detail panel is expanded

    # Version history state (US-702c)
    # For House View version history display and rollback
    version_history: list[dict] = []  # List of HouseViewVersion dicts: {version_id, level_id, content_hash, created_at, created_by, change_summary}
    show_version_history: bool = False  # Whether version history section is expanded
    selected_version_id: str = ""  # Currently selected version for preview/restore

    # Quality evaluation state (US-703d)
    # For displaying quality scores on work products
    show_quality_breakdown: bool = False  # Whether quality breakdown is expanded

    # Shared sessions state (US-512)
    # For sharing sessions with partners for review
    shared_sessions: list[dict] = []  # {id, session_id, shared_by, shared_by_name, shared_with, timestamp, status, project_id, session_title, session_messages}
    pending_review_count: int = 0
    show_share_dialog: bool = False
    selected_partner_id: str = ""
    review_session_messages: list[dict] = []  # Messages being reviewed
    review_session_title: str = ""  # Title of session being reviewed
    reviewing_share_id: str = ""  # ID of share being reviewed

    # User role for permission checks (default for demo)
    current_user_role: str = "junior"  # "partner" | "senior" | "junior" | "guest"
    current_user_id: str = "user_demo"  # For activity logging
    current_user_name: str = "Demo User"  # For display

    # Team presence state (US-510)
    online_team_members: list[dict] = []  # {user_id, name, last_seen, status}
    last_presence_ping: str = ""  # ISO timestamp of last presence update

    # Permission levels constant - defines what each role can do
    # This is a class-level constant, not instance state
    PERMISSION_LEVELS: dict = {
        "partner": {"can_create": True, "can_approve": True, "can_share": True, "can_delete": True},
        "senior": {"can_create": True, "can_approve": False, "can_share": False, "can_delete": False},
        "junior": {"can_create": False, "can_approve": False, "can_share": False, "can_delete": False},
        "guest": {"can_create": False, "can_approve": False, "can_share": False, "can_delete": False},
    }

    # =========================================================================
    # CONTEXT LEVEL STATE
    # =========================================================================
    context_level: str = "global"  # Current hierarchy level
    context_breadcrumb: list[str] = ["Global"]  # Inheritance path showing context chain
    right_panel_open: bool = True  # Context panel visibility

    # =========================================================================
    # CONVERSATION MANAGEMENT STATE
    # =========================================================================
    search_query: str = ""  # Filter conversations by text
    pinned_conversations: list[str] = []  # List of pinned conversation IDs
    has_seen_context_onboarding: bool = False  # Track if user saw onboarding

    @rx.event
    def set_input_text(self, value: str):
        """Set the chat input text."""
        self.input_text = value

    def _add_message(
        self,
        role: str,
        msg_type: str,
        content: str,
        data: dict = None,
        step: int = 0
    ) -> str:
        """Add a message to the chat thread.

        Args:
            role: 'user' or 'jupiter'
            msg_type: Message type (question, category_selection, documents, draft, etc.)
            content: Text content of the message
            data: Type-specific payload dict
            step: Which workflow step this relates to

        Returns:
            The message ID
        """
        msg_id = str(uuid.uuid4())
        message = {
            "id": msg_id,
            "role": role,
            "type": msg_type,
            "content": content,
            "data": data or {},
            "step": step,
            "timestamp": datetime.now().isoformat(),
        }
        self.messages = self.messages + [message]
        return msg_id

    def _remove_message(self, msg_id: str):
        """Remove a message from the chat thread (e.g., loading indicators)."""
        self.messages = [m for m in self.messages if m["id"] != msg_id]

    def _update_message(self, msg_id: str, updates: dict):
        """Update a message in the chat thread."""
        self.messages = [
            {**m, **updates} if m["id"] == msg_id else m
            for m in self.messages
        ]

    @rx.event
    def toggle_chat_ui(self):
        """Toggle between chat and step UI modes."""
        self.use_chat_ui = not self.use_chat_ui

    # =========================================================================
    # SIDEBAR METHODS
    # =========================================================================
    @rx.event
    def toggle_sidebar(self):
        """Toggle the history sidebar open/closed."""
        self.sidebar_open = not self.sidebar_open

    @rx.event
    def select_conversation(self, conversation_id: str):
        """Select a conversation from history and restore its state."""
        self.current_conversation_id = conversation_id
        # Find the conversation in history
        for conv in self.conversation_history:
            if conv.get("id") == conversation_id:
                # Restore the messages
                self.messages = conv.get("messages", [])
                self.request_text = conv.get("request_text", "")
                self.current_step = conv.get("current_step", 1)
                break

    def _save_current_conversation(self):
        """Save the current conversation to history."""
        if not self.session_id:
            return

        # Create conversation summary
        title = self.request_text[:50] + "..." if len(self.request_text) > 50 else self.request_text
        if not title:
            title = "New conversation"

        preview = ""
        if self.messages:
            # Get preview from first assistant message
            for msg in self.messages:
                if msg.get("role") == "jupiter" and msg.get("type") != "loading":
                    preview = msg.get("content", "")[:80]
                    if len(msg.get("content", "")) > 80:
                        preview += "..."
                    break

        conversation = {
            "id": self.session_id,
            "title": title or "New conversation",
            "preview": preview or "No response yet",
            "timestamp": datetime.now().strftime("%b %d, %H:%M"),
            "messages": self.messages.copy(),
            "request_text": self.request_text,
            "current_step": self.current_step,
        }

        # Update existing or add new
        existing_idx = None
        for i, conv in enumerate(self.conversation_history):
            if conv.get("id") == self.session_id:
                existing_idx = i
                break

        if existing_idx is not None:
            self.conversation_history[existing_idx] = conversation
        else:
            # Add to beginning of list
            self.conversation_history = [conversation] + self.conversation_history

        # Limit history to 20 conversations
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[:20]

    # =========================================================================
    # INITIALIZATION
    # =========================================================================
    def _ensure_session(self):
        """Ensure session_id is set."""
        if not self.session_id:
            self.session_id = str(uuid.uuid4())

    def _get_orchestrator(self):
        """Get cached orchestrator instance, creating on first call.

        Uses module-level cache to avoid expensive re-initialization on every request.
        The orchestrator and its agents are stateless for individual requests,
        so sharing a single instance is safe.
        """
        global _ORCHESTRATOR_CACHE

        if _ORCHESTRATOR_CACHE["instance"] is not None:
            return _ORCHESTRATOR_CACHE["instance"]

        # First-time initialization (if pre-warming didn't run)
        from pjj_tax_legal.agent import Agent
        from pjj_tax_legal.orchestrator import TaxOrchestrator

        project_root = Path(__file__).resolve().parent.parent.parent.parent
        data_path = project_root / "data" / "tax_legal"

        print("[TaxState] Initializing orchestrator (first-time, will be cached)...")
        agent = Agent(memory_path=str(data_path))
        orchestrator = TaxOrchestrator(agent, data_path)

        _ORCHESTRATOR_CACHE["instance"] = orchestrator
        _ORCHESTRATOR_CACHE["initialized"] = True
        print("[TaxState] Orchestrator cached successfully")

        return orchestrator

    # =========================================================================
    # LANDING PAGE → STEP 1: START WORKFLOW
    # =========================================================================
    @rx.event
    def start_workflow(self):
        """Transition from landing page to workflow. Moves 0 → 1."""
        self._ensure_session()
        self.current_step = 1

    # =========================================================================
    # STEP 1 → 2: SUBMIT QUESTION
    # =========================================================================
    @rx.event
    async def submit_question(self):
        """Submit tax request and get category suggestions. Moves 1 → 2."""
        self._ensure_session()

        if not self.request_text.strip():
            self.error_message = "Please enter a tax request"
            return

        if len(self.request_text.strip()) < 10:
            self.error_message = "Please enter a more detailed question (at least 10 characters)"
            return

        # Chat UI: Add user message
        if self.use_chat_ui:
            self._add_message("user", "question", self.request_text, {}, step=1)
            loading_id = self._add_message(
                "jupiter", "loading", "Analyzing your question...", {}, step=1
            )

        self.is_loading = True
        self.error_message = ""
        yield  # Update UI to show loading

        try:
            orchestrator = self._get_orchestrator()
            result = orchestrator.run_workflow(
                self.request_text,
                self.session_id,
                "user",
                step=1
            )

            # Chat UI: Remove loading message
            if self.use_chat_ui:
                self._remove_message(loading_id)

            if result.get("success"):
                self.suggested_categories = result.get("output", {}).get("suggested_categories", [])
                self.confirmed_categories = self.suggested_categories.copy()
                self.current_step = 2

                # Chat UI: Add category selection message
                if self.use_chat_ui:
                    self._add_message(
                        "jupiter",
                        "category_selection",
                        "I've analyzed your question and identified these relevant tax categories. Please confirm or adjust the selection:",
                        {
                            "suggested_categories": self.suggested_categories,
                            "confirmed": False,
                        },
                        step=2
                    )
            else:
                self.error_message = f"Categorization failed: {result.get('error', 'Unknown error')}"
                # Chat UI: Add error message
                if self.use_chat_ui:
                    self._add_message(
                        "jupiter", "error", self.error_message, {}, step=1
                    )

        except Exception as e:
            self.error_message = f"Error: {str(e)}"
            if self.use_chat_ui:
                self._remove_message(loading_id)
                self._add_message("jupiter", "error", self.error_message, {}, step=1)

        finally:
            self.is_loading = False

    @rx.event
    async def submit_chat_message(self):
        """Submit question from chat input. Used by chat UI."""
        if not self.input_text.strip():
            return

        # Move input to request_text and clear input
        self.request_text = self.input_text.strip()
        self.input_text = ""

        # If on landing, start workflow first
        if self.current_step == 0:
            self._ensure_session()
            self.current_step = 1

        # Submit the question
        yield
        async for _ in self.submit_question():
            yield

    # =========================================================================
    # STEP 2 → 3: CONFIRM CATEGORIES
    # =========================================================================
    @rx.event
    def set_confirmed_categories(self, categories: list[str]):
        """Update the confirmed categories selection."""
        self.confirmed_categories = categories

    @rx.event
    def toggle_category(self, category: str):
        """Toggle a category in the confirmed list."""
        if category in self.confirmed_categories:
            self.confirmed_categories = [c for c in self.confirmed_categories if c != category]
        else:
            self.confirmed_categories = self.confirmed_categories + [category]

    @rx.event
    async def confirm_categories(self):
        """Confirm selected categories and search past responses. Moves 2 → 3."""
        if not self.confirmed_categories:
            self.error_message = "Please select at least one category"
            return

        # Chat UI: Mark category selection as confirmed and add loading
        loading_id = None
        if self.use_chat_ui:
            # Update the category selection message to show confirmed
            for msg in self.messages:
                if msg.get("type") == "category_selection" and not msg.get("data", {}).get("confirmed"):
                    self._update_message(msg["id"], {
                        "data": {**msg.get("data", {}), "confirmed": True}
                    })
                    break
            loading_id = self._add_message(
                "jupiter", "loading", "Searching past memoranda...", {}, step=3
            )

        self.error_message = ""
        self.current_step = 3
        self.is_loading = True
        yield

        # Auto-search past responses
        try:
            orchestrator = self._get_orchestrator()
            # Convert Reflex MutableProxy objects to regular Python types
            result = orchestrator.run_workflow(
                self.request_text,
                self.session_id,
                "user",
                step=2,
                confirmed_categories=list(self.confirmed_categories)
            )

            # Chat UI: Remove loading
            if self.use_chat_ui and loading_id:
                self._remove_message(loading_id)

            if result.get("success"):
                self.past_responses = result.get("output", {}).get("past_responses", [])

                # Chat UI: Add past responses message
                if self.use_chat_ui:
                    count = len(self.past_responses)
                    if count > 0:
                        self._add_message(
                            "jupiter",
                            "past_responses",
                            f"I found {count} relevant past memoranda. Select any that should inform your response, or continue to search documents:",
                            {"past_responses": self.past_responses, "confirmed": False},
                            step=3
                        )
                    else:
                        self._add_message(
                            "jupiter",
                            "text",
                            "No past memoranda found for these categories. Let me search the tax document database...",
                            {},
                            step=3
                        )
            else:
                self.past_responses = []
                if self.use_chat_ui:
                    self._add_message(
                        "jupiter",
                        "text",
                        "No past memoranda found. Let me search the tax document database...",
                        {},
                        step=3
                    )

        except Exception as e:
            self.error_message = f"Error searching: {str(e)}"
            self.past_responses = []
            if self.use_chat_ui and loading_id:
                self._remove_message(loading_id)
                self._add_message("jupiter", "error", self.error_message, {}, step=3)

        finally:
            self.is_loading = False

    # =========================================================================
    # STEP 3 → 4: PROCEED TO DOCUMENTS
    # =========================================================================
    @rx.event
    def set_selected_past_responses(self, names: list[str]):
        """Update selected past responses."""
        self.selected_past_response_names = names

    @rx.event
    def select_all_past_responses(self):
        """Select all past responses."""
        self.selected_past_response_names = [
            r.get("filename", "") for r in self.past_responses if r.get("filename", "")
        ]

    @rx.event
    def select_all_files(self):
        """Select all recommended files."""
        self.selected_file_names = [
            f.get("filename", "") for f in self.recommended_files if f.get("filename", "")
        ]

    @rx.event
    def toggle_past_response(self, name: str):
        """Toggle a past response in the selected list."""
        if name in self.selected_past_response_names:
            self.selected_past_response_names = [n for n in self.selected_past_response_names if n != name]
        else:
            self.selected_past_response_names = self.selected_past_response_names + [name]

    @rx.event
    async def skip_to_synthesis(self):
        """Skip DB search and go straight to synthesis using past responses. Moves 3 → 5."""
        if not self.selected_past_response_names:
            self.error_message = "Please select at least one past response"
            return

        # Skip Step 4, go straight to Step 5
        self.current_step = 5
        self.recommended_files = []  # No DB documents
        self.selected_file_names = []  # No DB documents selected

        # Chat UI: Show skip message and go to synthesis
        if self.use_chat_ui:
            self._add_message(
                "jupiter",
                "text",
                "Skipping document search. Generating response based on selected past responses...",
                {},
                step=4
            )

        # Now trigger synthesis
        yield
        async for _ in self.synthesize_response():
            yield

    @rx.event
    async def proceed_to_documents(self):
        """Search tax database for documents. Moves 3 → 4."""
        # Chat UI: Add loading message
        loading_id = None
        if self.use_chat_ui:
            loading_id = self._add_message(
                "jupiter", "loading", "Searching tax document database...", {}, step=4
            )

        self.error_message = ""
        self.current_step = 4
        self.is_loading = True
        yield

        try:
            # Build selected past response data from Step 3
            selected_past_response = None
            selected_past_response_content = None
            if self.selected_past_response_names:
                # Get the first selected past response (typically only one is selected)
                for r in self.past_responses:
                    if r.get("filename", "") in self.selected_past_response_names:
                        selected_past_response = r
                        selected_past_response_content = r.get("content", "")
                        break

            orchestrator = self._get_orchestrator()
            # Convert Reflex MutableProxy objects to regular Python types
            result = orchestrator.run_workflow(
                self.request_text,
                self.session_id,
                "user",
                step=4,
                confirmed_categories=list(self.confirmed_categories),
                selected_past_response=dict(selected_past_response) if selected_past_response else None,
                selected_past_response_content=selected_past_response_content
            )

            # Chat UI: Remove loading
            if self.use_chat_ui and loading_id:
                self._remove_message(loading_id)

            if result.get("success"):
                self.recommended_files = result.get("output", {}).get("search_results", [])

                # Chat UI: Add document selection message
                if self.use_chat_ui:
                    count = len(self.recommended_files)
                    if count > 0:
                        self._add_message(
                            "jupiter",
                            "document_selection",
                            f"I found {count} relevant tax documents. Select the ones to include in your response:",
                            {"documents": self.recommended_files, "confirmed": False},
                            step=4
                        )
                    else:
                        # Still show document_selection so user can proceed with past responses
                        has_past_responses = len(self.selected_past_response_names) > 0
                        if has_past_responses:
                            self._add_message(
                                "jupiter",
                                "document_selection",
                                "No additional documents found, but you can continue with your selected past response:",
                                {"documents": [], "confirmed": False},
                                step=4
                            )
                        else:
                            self._add_message(
                                "jupiter",
                                "text",
                                "No documents found matching your query. Please try adjusting your question or categories.",
                                {},
                                step=4
                            )
            else:
                self.error_message = f"Search failed: {result.get('error', '')}"
                self.recommended_files = []
                if self.use_chat_ui:
                    self._add_message("jupiter", "error", self.error_message, {}, step=4)

        except Exception as e:
            self.error_message = f"Error: {str(e)}"
            self.recommended_files = []
            if self.use_chat_ui and loading_id:
                self._remove_message(loading_id)
                self._add_message("jupiter", "error", self.error_message, {}, step=4)

        finally:
            self.is_loading = False

    # =========================================================================
    # STEP 4 → 5: SYNTHESIZE RESPONSE
    # =========================================================================
    @rx.event
    def set_selected_files(self, names: list[str]):
        """Update selected document files."""
        self.selected_file_names = names

    @rx.event
    def toggle_file(self, name: str):
        """Toggle a file in the selected list."""
        if name in self.selected_file_names:
            self.selected_file_names = [n for n in self.selected_file_names if n != name]
        else:
            self.selected_file_names = self.selected_file_names + [name]

    @rx.event
    def toggle_file_preview(self, filename: str):
        """Toggle content preview for a file/document.

        Adds filename to expanded_files if not present, removes if present.
        Uses immutable list pattern for proper Reflex state updates.
        """
        if filename in self.expanded_files:
            self.expanded_files = [f for f in self.expanded_files if f != filename]
        else:
            self.expanded_files = self.expanded_files + [filename]

    @rx.event
    def open_file_preview(self, filename: str):
        """Open full-page preview overlay for a file.

        Searches recommended_files and past_responses to find the content.
        """
        self.previewing_file = filename
        # Search in recommended_files
        for doc in self.recommended_files:
            if doc.get("filename") == filename:
                self.previewing_file_content = doc.get("content", "")
                return
        # Search in past_responses
        for resp in self.past_responses:
            if resp.get("filename") == filename:
                self.previewing_file_content = resp.get("content", "")
                return
        # If not found, set empty content
        self.previewing_file_content = ""

    @rx.event
    def close_file_preview(self):
        """Close the file preview overlay."""
        self.previewing_file = ""
        self.previewing_file_content = ""

    @rx.event
    async def synthesize_response(self):
        """Synthesize KPMG response from selected documents. Moves 4 → 5."""
        # Allow proceeding if EITHER:
        # 1. Documents selected from DB search, OR
        # 2. Past responses selected (even if DB search found nothing)
        has_documents = bool(self.selected_file_names)
        has_past_responses = bool(self.selected_past_response_names)

        if not has_documents and not has_past_responses:
            self.error_message = "Please select at least one document or past response"
            return

        # Chat UI: Add loading message
        loading_id = None
        if self.use_chat_ui:
            loading_id = self._add_message(
                "jupiter", "loading", "Generating your response...", {}, step=5
            )

        self.error_message = ""
        self.current_step = 5
        self.is_loading = True
        yield

        try:
            # Build file contents dict from selected files
            file_contents = {}
            for doc in self.recommended_files:
                filename = doc.get("filename", "")
                if filename in self.selected_file_names:
                    file_contents[filename] = doc.get("content", "")

            orchestrator = self._get_orchestrator()
            # Convert Reflex MutableProxy objects to regular Python types
            # to avoid serialization errors in feedback collector
            result = orchestrator.run_workflow(
                self.request_text,
                self.session_id,
                "user",
                step=6,
                confirmed_categories=list(self.confirmed_categories),
                selected_documents=list(self.selected_file_names),
                selected_file_contents=dict(file_contents)
            )

            # Chat UI: Remove loading
            if self.use_chat_ui and loading_id:
                self._remove_message(loading_id)

            if result.get("success"):
                self.draft_response = result.get("output", {}).get("response", "")
                if not self.draft_response:
                    self.draft_response = result.get("output", {}).get("synthesized_response", "")

                # Chat UI: Add draft response message
                if self.use_chat_ui:
                    self._add_message(
                        "jupiter",
                        "draft_response",
                        "Here's my draft response based on the selected documents. Please review and approve, or regenerate if needed:",
                        {
                            "draft": self.draft_response,
                            "sources": self.selected_file_names,
                            "approved": False,
                        },
                        step=5
                    )
            else:
                self.error_message = f"Synthesis failed: {result.get('error', '')}"
                if self.use_chat_ui:
                    self._add_message("jupiter", "error", self.error_message, {}, step=5)

        except Exception as e:
            self.error_message = f"Error: {str(e)}"
            if self.use_chat_ui and loading_id:
                self._remove_message(loading_id)
                self._add_message("jupiter", "error", self.error_message, {}, step=5)

        finally:
            self.is_loading = False

    # =========================================================================
    # STEP 5 → 6: APPROVE DRAFT
    # =========================================================================
    @rx.event
    async def approve_draft(self):
        """Approve the draft and finalize with annotations. Moves 5 → 6.

        If annotations exist, sends draft + annotations to backend for
        final response generation that incorporates user feedback.
        """
        # Chat UI: Add loading message if we have annotations to process
        loading_id = None
        has_annotations = bool(self.draft_annotations)

        if has_annotations and self.use_chat_ui:
            loading_id = self._add_message(
                "jupiter", "loading", "Finalizing response with your feedback...", {}, step=6
            )

        self.is_loading = True
        yield

        try:
            # If annotations exist, call orchestrator for finalization
            if has_annotations:
                orchestrator = self._get_orchestrator()

                # Build file contents dict from selected files
                file_contents = {}
                for doc in self.recommended_files:
                    filename = doc.get("filename", "")
                    if filename in self.selected_file_names:
                        file_contents[filename] = doc.get("content", "")

                # Call step 7 for finalization with annotations
                result = orchestrator.run_workflow(
                    self.request_text,
                    self.session_id,
                    "user",
                    step=7,
                    confirmed_categories=list(self.confirmed_categories),
                    selected_documents=list(self.selected_file_names),
                    selected_file_contents=dict(file_contents),
                    draft_response=self.draft_response,
                    annotations=list(self.draft_annotations)
                )

                # Chat UI: Remove loading
                if self.use_chat_ui and loading_id:
                    self._remove_message(loading_id)

                if result.get("success"):
                    self.final_response = result.get("output", {}).get("response", self.draft_response)
                else:
                    # Fallback to draft if finalization fails
                    print(f"[approve_draft] Finalization failed: {result.get('error', '')}, using draft as final")
                    self.final_response = self.draft_response
            else:
                # No annotations - direct copy (original behavior)
                self.final_response = self.draft_response

            self.current_step = 6

            # Clear draft editing state
            self.draft_edit_mode = False
            self.draft_annotations = []
            self.show_annotation_popup = False
            self.annotation_input = ""
            self.current_selection = ""

            # Record HRPO approval feedback
            try:
                self._record_approval_feedback()
            except Exception as e:
                print(f"[HRPO] Failed to record approval feedback: {e}")

            # Chat UI: Add final response message
            if self.use_chat_ui:
                # Update draft message to show approved
                for msg in self.messages:
                    if msg.get("type") == "draft_response" and not msg.get("data", {}).get("approved"):
                        self._update_message(msg["id"], {
                            "data": {**msg.get("data", {}), "approved": True}
                        })
                        break

                self._add_message(
                    "jupiter",
                    "final_response",
                    "Your response has been finalized. You can copy it or start a new query.",
                    {
                        "response": self.final_response,
                        "sources": self.selected_file_names,
                        "categories": self.confirmed_categories,
                    },
                    step=6
                )

        except Exception as e:
            self.error_message = f"Error finalizing response: {str(e)}"
            print(f"[approve_draft] Error: {e}")
            if self.use_chat_ui and loading_id:
                self._remove_message(loading_id)
                self._add_message("jupiter", "error", self.error_message, {}, step=6)
            # Fallback: use draft as final
            self.final_response = self.draft_response
            self.current_step = 6

        finally:
            self.is_loading = False

    def _record_approval_feedback(self):
        """Record HRPO feedback signals with approval=True and citations.

        Note: This feature requires the optional feedback module.
        If not installed, this method is a no-op.
        """
        import re
        from datetime import datetime

        try:
            from pjj_tax_legal.feedback.storage import FeedbackStorage
            from pjj_tax_legal.feedback.signals import FeedbackSignal
        except ImportError:
            # Feedback module not installed - skip HRPO tracking
            print("[HRPO] Feedback module not available - skipping approval tracking")
            return

        # Extract citations from the draft response (look for [Source: filename] patterns)
        citations = []
        citation_patterns = [
            r'\[Source:\s*([^\]]+)\]',
            r'\[([^\]]+\.md)\]',
            r'Source:\s*([^\n,]+\.md)',
        ]
        for pattern in citation_patterns:
            matches = re.findall(pattern, self.draft_response)
            citations.extend([m.strip() for m in matches])
        citations = list(set(citations))  # Dedupe

        # Get all sources used (selected docs + past responses)
        all_sources = list(self.selected_file_names) + list(self.selected_past_response_names)

        storage = FeedbackStorage()

        # Record searcher approval (past responses - Step 2)
        if self.past_responses:
            retrieved_past = [r.get("filename", "") for r in self.past_responses]
            signal = FeedbackSignal(
                query=self.request_text,
                categories=list(self.confirmed_categories),
                retrieved=retrieved_past,
                selected=list(self.selected_past_response_names),
                citations=citations,
                approved=True,  # This is the key difference!
                hop_level=len(self.confirmed_categories) if self.confirmed_categories else 1,
                timestamp=datetime.now(),
                session_id=self.session_id,
                component="searcher",
                metadata={"approval_signal": True}
            )
            storage.append(signal)

        # Record recommender approval (DB documents - Step 4)
        if self.recommended_files:
            retrieved_docs = [d.get("filename", "") for d in self.recommended_files]
            signal = FeedbackSignal(
                query=self.request_text,
                categories=list(self.confirmed_categories),
                retrieved=retrieved_docs,
                selected=list(self.selected_file_names),
                citations=citations,
                approved=True,  # This is the key difference!
                hop_level=len(self.confirmed_categories) if self.confirmed_categories else 1,
                timestamp=datetime.now(),
                session_id=self.session_id,
                component="recommender",
                metadata={"approval_signal": True}
            )
            storage.append(signal)

        print(f"[HRPO] Recorded approval feedback for session {self.session_id} with {len(citations)} citations")

    @rx.event
    async def regenerate_draft(self):
        """Regenerate the draft response. Stays on 5."""
        # Chat UI: Add regeneration message
        if self.use_chat_ui:
            self._add_message(
                "jupiter", "text", "Regenerating response with the same documents...", {}, step=5
            )

        self.draft_response = ""
        self.current_step = 4  # Go back to trigger re-synthesis
        yield
        async for _ in self.synthesize_response():
            yield

    # =========================================================================
    # DRAFT EDITING (US-402)
    # =========================================================================
    @rx.event
    def toggle_draft_edit_mode(self):
        """Toggle between view mode and edit mode for draft."""
        if not self.draft_edit_mode:
            # Entering edit mode - save original
            self.original_draft = self.draft_response
        self.draft_edit_mode = not self.draft_edit_mode

    @rx.event
    def update_draft_content(self, content: str):
        """Update the draft response content during editing."""
        self.draft_response = content

    @rx.event
    def save_annotation(self):
        """Save the current annotation to the list."""
        import uuid
        if self.current_selection and self.annotation_input:
            annotation = {
                "id": str(uuid.uuid4()),
                "selected_text": self.current_selection,
                "comment": self.annotation_input,
            }
            self.draft_annotations = self.draft_annotations + [annotation]
            # Reset popup state
            self.show_annotation_popup = False
            self.annotation_input = ""
            self.current_selection = ""

    @rx.event
    def cancel_annotation(self):
        """Cancel the annotation popup without saving."""
        self.show_annotation_popup = False
        self.annotation_input = ""
        self.current_selection = ""

    @rx.event
    def show_manual_annotation(self):
        """Show annotation popup for manual text entry.

        If text is selected (via handle_text_selection), shows popup with that text.
        If no text is selected, shows popup anyway so user can type manually.
        """
        # Show popup regardless of whether text is selected
        # User can either select text first, or just add a general comment
        self.show_annotation_popup = True
        # If no selection, set a default placeholder
        if not self.current_selection:
            self.current_selection = "(General comment on draft)"

    @rx.event
    def delete_annotation(self, annotation_id: str):
        """Remove an annotation from the list by ID."""
        self.draft_annotations = [
            a for a in self.draft_annotations if a.get("id") != annotation_id
        ]

    @rx.event
    def set_annotation_input(self, value: str):
        """Set the annotation input text."""
        self.annotation_input = value

    @rx.event
    def handle_text_selection(self):
        """Capture text selection and coordinates for annotations using browser JavaScript.

        Captures both the selected text and its position to display the popup near the selection.
        """
        return rx.call_script(
            """
            (function() {
                const selection = window.getSelection();
                const text = selection.toString().trim();
                if (!text) return JSON.stringify({text: '', x: 0, y: 0});

                const range = selection.getRangeAt(0);
                const rect = range.getBoundingClientRect();

                return JSON.stringify({
                    text: text,
                    x: Math.round(rect.left + rect.width / 2),
                    y: Math.round(rect.bottom + 10)
                });
            })()
            """,
            callback=TaxState.process_text_selection_with_position,
        )

    @rx.event
    def process_text_selection_with_position(self, result: str):
        """Process the selected text and position from browser."""
        import json
        try:
            data = json.loads(result)
            if data.get("text"):
                self.current_selection = data["text"]
                self.annotation_popup_x = data.get("x", 0)
                self.annotation_popup_y = data.get("y", 0)
                self.show_annotation_popup = True
            else:
                self.current_selection = ""
                self.show_annotation_popup = False
        except (json.JSONDecodeError, TypeError):
            self.current_selection = ""
            self.show_annotation_popup = False

    @rx.event
    def process_text_selection(self, selected_text: str):
        """Process the selected text from browser and show annotation popup.

        Deprecated: Use process_text_selection_with_position instead.
        Kept for backwards compatibility.
        """
        if selected_text and len(selected_text) > 0:
            self.current_selection = selected_text
            self.show_annotation_popup = True
        else:
            # No text selected, clear state
            self.current_selection = ""
            self.show_annotation_popup = False

    # =========================================================================
    # NAVIGATION (BACK BUTTONS)
    # =========================================================================
    @rx.event
    def go_to_step_1(self):
        """Go back to Step 1: Enter Question."""
        self.current_step = 1
        self.error_message = ""

    @rx.event
    def go_to_step_2(self):
        """Go back to Step 2: Confirm Categories."""
        self.current_step = 2
        self.error_message = ""

    @rx.event
    def go_to_step_3(self):
        """Go back to Step 3: Past Responses."""
        self.current_step = 3
        self.error_message = ""

    @rx.event
    def go_to_step_4(self):
        """Go back to Step 4: Source Documents."""
        self.current_step = 4
        self.error_message = ""

    # =========================================================================
    # RESET WORKFLOW
    # =========================================================================
    @rx.event
    def reset_workflow(self):
        """Reset the entire workflow. Moves back to landing page (0)."""
        # Save current conversation first
        if self.session_id and self.messages:
            self._save_current_conversation()

        self.current_step = 0
        self.request_text = ""
        self.suggested_categories = []
        self.confirmed_categories = []
        self.past_responses = []
        self.selected_past_response_names = []
        self.recommended_files = []
        self.selected_file_names = []
        self.draft_response = ""
        self.final_response = ""
        self.error_message = ""
        self.is_loading = False
        self.session_id = str(uuid.uuid4())
        self.current_conversation_id = self.session_id
        # Chat UI: Clear messages
        self.messages = []
        self.input_text = ""

    @rx.event
    def start_new_chat(self):
        """Start a new chat conversation. For chat UI mode."""
        # Save current conversation first
        if self.session_id and self.messages:
            self._save_current_conversation()

        # Reset state for new conversation - go back to landing page (step 0)
        self.current_step = 0
        self.request_text = ""
        self.suggested_categories = []
        self.confirmed_categories = []
        self.past_responses = []
        self.selected_past_response_names = []
        self.recommended_files = []
        self.selected_file_names = []
        self.draft_response = ""
        self.final_response = ""
        self.error_message = ""
        self.is_loading = False
        self.messages = []
        self.input_text = ""
        self.session_id = str(uuid.uuid4())
        self.current_conversation_id = self.session_id
        # Don't add welcome message - let the welcome_page() component show the greeting
        # This ensures "New Chat" shows the same view as initial page load

    # =========================================================================
    # PROJECT MANAGEMENT METHODS
    # =========================================================================
    @rx.event
    def create_project(self, name: str):
        """Create a new project."""
        project = {
            "id": str(uuid.uuid4()),
            "name": name,
            "created_at": datetime.now().isoformat(),
        }
        self.projects = self.projects + [project]

    @rx.event
    def set_project_filter(self, filter_value: str):
        """Filter conversations by project.

        Args:
            filter_value: "all", "ungrouped", or a project ID
        """
        self.project_filter = filter_value

    @rx.event
    def assign_conversation_to_project(self, conv_id: str, project_id: str):
        """Assign a conversation to a project."""
        for i, conv in enumerate(self.conversation_history):
            if conv.get("id") == conv_id:
                self.conversation_history[i] = {**conv, "project_id": project_id}
                break

    @rx.event
    def delete_project(self, project_id: str):
        """Delete a project and unassign its conversations."""
        self.projects = [p for p in self.projects if p.get("id") != project_id]
        # Unassign conversations from deleted project
        for i, conv in enumerate(self.conversation_history):
            if conv.get("project_id") == project_id:
                conv_copy = dict(conv)
                conv_copy.pop("project_id", None)
                self.conversation_history[i] = conv_copy

    # =========================================================================
    # CONTEXT LEVEL METHODS
    # =========================================================================
    @rx.event
    def toggle_right_panel(self):
        """Toggle the context panel visibility."""
        self.right_panel_open = not self.right_panel_open

    @rx.event
    def set_context_level(self, level: str):
        """Set the active context level and update breadcrumb.

        Args:
            level: One of "global", "country", "office", "team", "project", "individual"
        """
        self.context_level = level
        levels = ["Global", "Country", "Office", "Team", "Project", "Individual"]
        try:
            level_idx = levels.index(level.title())
            self.context_breadcrumb = levels[:level_idx + 1]
        except ValueError:
            self.context_breadcrumb = ["Global"]

    @rx.event
    def dismiss_context_onboarding(self):
        """Mark context onboarding as seen."""
        self.has_seen_context_onboarding = True

    # =========================================================================
    # CONVERSATION SEARCH METHODS
    # =========================================================================
    @rx.event
    def set_search_query(self, value: str):
        """Update the conversation search filter."""
        self.search_query = value

    @rx.event
    def toggle_pin_conversation(self, conv_id: str):
        """Pin/unpin a conversation."""
        if conv_id in self.pinned_conversations:
            self.pinned_conversations = [c for c in self.pinned_conversations if c != conv_id]
        else:
            self.pinned_conversations = self.pinned_conversations + [conv_id]

    @rx.event
    def delete_conversation(self, conv_id: str):
        """Delete a conversation from history."""
        self.conversation_history = [c for c in self.conversation_history if c.get("id") != conv_id]
        # Also remove from pinned if present
        if conv_id in self.pinned_conversations:
            self.pinned_conversations = [c for c in self.pinned_conversations if c != conv_id]
        # If this was the current conversation, start new chat
        if self.current_conversation_id == conv_id:
            self.start_new_chat()

    @rx.event
    def rename_conversation(self, conv_id: str, new_title: str):
        """Rename a conversation."""
        for i, conv in enumerate(self.conversation_history):
            if conv.get("id") == conv_id:
                self.conversation_history[i] = {**conv, "title": new_title}
                break

    # =========================================================================
    # PROJECT MANAGEMENT METHODS (US-503)
    # Enterprise project management for Level 5 (shared) and Level 6 (ephemeral)
    # =========================================================================

    def _log_activity(self, action: str, metadata: dict = None):
        """Internal helper to log project activities.

        Prepends new activity to list and caps at 50 activities (newest first).
        """
        if not self.active_project_id:
            return
        activity: ProjectActivity = {
            "id": f"activity_{uuid.uuid4().hex[:8]}",
            "user_id": self.current_user_id,
            "user_name": self.current_user_name,
            "action": action,
            "timestamp": datetime.now().isoformat(),
            "project_id": self.active_project_id,
            "metadata": metadata or {},
        }
        # Prepend new activity and cap at 50
        self.project_activities = [activity] + self.project_activities[:49]

    def _check_permission(self, permission: str) -> bool:
        """Check if current user has a specific permission.

        Args:
            permission: One of "can_create", "can_approve", "can_share", "can_delete"

        Returns:
            True if user has the permission, False otherwise
        """
        role_perms = self.PERMISSION_LEVELS.get(self.current_user_role, {})
        return role_perms.get(permission, False)

    @rx.event
    def set_user_role(self, role: str):
        """Set the current user role at runtime.

        Validates that the role exists in PERMISSION_LEVELS before setting.
        Invalid roles are silently ignored.

        Args:
            role: One of "partner", "senior", "junior", "guest"
        """
        if role in self.PERMISSION_LEVELS:
            self.current_user_role = role

    # =========================================================================
    # TEAM PRESENCE METHODS (US-510)
    # =========================================================================

    @rx.event
    def update_presence(self):
        """Update current user's online status. Called every 30 seconds."""
        from datetime import datetime

        self.last_presence_ping = datetime.utcnow().isoformat()
        # In production: POST to /api/presence with user_id and timestamp

    @rx.event
    def fetch_team_presence(self):
        """Fetch which team members are currently online."""
        # In production: GET /api/projects/{project_id}/presence
        # For demo: return mock data
        if not self.active_project_id:
            self.online_team_members = []
            return

        # Mock data for demo
        self.online_team_members = [
            {"user_id": "user_001", "name": "Ms. Thuy", "status": "online"},
            {"user_id": "user_002", "name": "Mr. Duc", "status": "away"},
        ]

    @rx.event
    def create_project(self, name: str, client: str = ""):
        """Partner creates a new project. Only partners can create shared projects.

        Args:
            name: Project name
            client: Optional client name

        Raises:
            PermissionError: If current user is not a partner
        """
        # 1. Check permission: only partners can create projects
        if not self._check_permission("can_create"):
            self.error_message = f"Permission denied: {self.current_user_role} cannot create projects"
            return

        # 2. Generate UUID for project_id
        project_id = f"proj_{uuid.uuid4()}"

        # 3. Build context_chain from current context
        context_chain = list(self.context_breadcrumb) if self.context_breadcrumb else ["Global"]

        # 4. Create creator as first member (partner with full permissions)
        creator_member: ProjectMember = {
            "user_id": self.current_user_id,
            "name": self.current_user_name,
            "role": self.current_user_role,
            "permissions": "full",
        }

        # 5. Create Project dict with all required fields
        now = datetime.now().isoformat()
        project: Project = {
            "id": project_id,
            "name": name,
            "client": client,
            "status": "active",
            "created_at": now,
            "created_by": self.current_user_id,
            "context_chain": context_chain,
            "members": [creator_member],
            "work_products_count": 0,
            "last_activity": now,
        }

        # 6. Append to projects list
        self.projects = self.projects + [project]

        # 7. Set active_project_id to new project
        self.active_project_id = project_id

        # 8. Log activity
        self._log_activity("created_project", {"project_name": name})

        self.error_message = ""

    @rx.event
    def add_project_member(self, project_id: str, user_id: str, user_name: str, role: str):
        """Add a member to project. Only partners can add members.

        Args:
            project_id: ID of the project to add member to
            user_id: ID of the user to add
            user_name: Display name of the user
            role: One of "partner", "senior", "junior", "guest"
        """
        # 1. Check permission: only partners can add members
        if not self._check_permission("can_create"):
            self.error_message = f"Permission denied: {self.current_user_role} cannot add members"
            return

        # 2. Validate role
        if role not in ["partner", "senior", "junior", "guest"]:
            self.error_message = f"Invalid role: {role}"
            return

        # 3. Find project by project_id
        project_idx = None
        for i, proj in enumerate(self.projects):
            if proj.get("id") == project_id:
                project_idx = i
                break

        if project_idx is None:
            self.error_message = f"Project not found: {project_id}"
            return

        # 4. Check user not already a member
        existing_members = self.projects[project_idx].get("members", [])
        for member in existing_members:
            if member.get("user_id") == user_id:
                self.error_message = f"User {user_name} is already a member"
                return

        # 5. Create ProjectMember dict
        permission_map = {"partner": "full", "senior": "edit", "junior": "edit", "guest": "view"}
        new_member: ProjectMember = {
            "user_id": user_id,
            "name": user_name,
            "role": role,
            "permissions": permission_map.get(role, "view"),
        }

        # 6. Append to project["members"]
        updated_members = existing_members + [new_member]
        updated_project = {**self.projects[project_idx], "members": updated_members}
        self.projects = [
            updated_project if i == project_idx else p
            for i, p in enumerate(self.projects)
        ]

        # 7. Log activity
        old_active = self.active_project_id
        self.active_project_id = project_id
        self._log_activity("joined_project", {"user_name": user_name, "role": role})
        self.active_project_id = old_active

        self.error_message = ""

    @rx.event
    def select_project(self, project_id: str):
        """Switch to a different project context.

        Args:
            project_id: ID of the project to select
        """
        # 1. Find project by project_id
        selected_project = None
        for proj in self.projects:
            if proj.get("id") == project_id:
                selected_project = proj
                break

        if selected_project is None:
            self.error_message = f"Project not found: {project_id}"
            return

        # 2. Verify current user is a member
        is_member = False
        for member in selected_project.get("members", []):
            if member.get("user_id") == self.current_user_id:
                is_member = True
                break

        if not is_member:
            self.error_message = "Access denied: You are not a member of this project"
            return

        # 3. Set active_project_id
        self.active_project_id = project_id

        # 4. Update context_breadcrumb from project.context_chain
        context_chain = selected_project.get("context_chain", ["Global"])
        self.context_breadcrumb = list(context_chain)

        # 5. Load project_work_products for this project
        # Filter work products by project_id (would come from storage in real implementation)
        # For now, work_products are already in state

        # 6. Set project_view_mode to "detail"
        self.project_view_mode = "detail"

        self.error_message = ""

    @rx.event
    def start_new_session(self, project_id: str = ""):
        """Start a new private session (Level 6 - ephemeral).

        Args:
            project_id: Optional project to associate session with
        """
        # 1. Generate UUID for session_id
        session_id = f"session_{uuid.uuid4()}"

        # 2. Create PrivateSession dict
        now = datetime.now().isoformat()
        session: PrivateSession = {
            "id": session_id,
            "title": "New Session",
            "project_id": project_id if project_id else None,
            "created_at": now,
            "messages": [],
            "is_private": True,
            "ttl_days": 30,
        }

        # 3. Append to private_sessions
        self.private_sessions = [session] + self.private_sessions

        # 4. Set active_session_id
        self.active_session_id = session_id

        # 5. Clear current messages for fresh start
        self.messages = []
        self.request_text = ""
        self.current_step = 0

        # 6. Generate new session_id for workflow
        self.session_id = str(uuid.uuid4())

        # 7. Log activity if project is set
        if project_id and self.active_project_id:
            self._log_activity("created_session", {"session_title": "New Session"})

        self.error_message = ""

    @rx.event
    def promote_to_work_product(self, session_id: str, response_content: str, citations: list):
        """Partner approves a session response, promoting it to shared work product.

        Args:
            session_id: ID of the session containing the response
            response_content: The response text to promote
            citations: List of citation dicts

        Raises:
            PermissionError: If current user is not a partner
            ValueError: If no active project is selected
        """
        # 1. Check permission: only partners can approve
        if not self._check_permission("can_approve"):
            self.error_message = f"Permission denied: {self.current_user_role} cannot approve work products"
            return

        # 2. Verify active_project_id is set
        if not self.active_project_id:
            self.error_message = "No project selected. Please select a project first."
            return

        # 3. Generate UUID for work_product_id
        wp_id = f"wp_{uuid.uuid4()}"

        # 4. Create title from first 50 chars of content
        title = response_content[:50] + "..." if len(response_content) > 50 else response_content
        title = title.replace("\n", " ").strip()

        # 5. Create WorkProduct dict
        now = datetime.now().isoformat()
        work_product: WorkProduct = {
            "id": wp_id,
            "title": title,
            "content": response_content,
            "citations": list(citations) if citations else [],
            "created_by": self.current_user_id,
            "created_at": now,
            "approved_by": self.current_user_id,
            "approved_at": now,
            "project_id": self.active_project_id,
            "tags": list(self.confirmed_categories) if self.confirmed_categories else [],
            "is_anonymized": False,
            "anonymization_audit": None,
        }

        # 6. Append to project_work_products
        self.project_work_products = [work_product] + self.project_work_products

        # 7. Increment project.work_products_count
        for i, proj in enumerate(self.projects):
            if proj.get("id") == self.active_project_id:
                count = proj.get("work_products_count", 0) + 1
                updated_project = {**proj, "work_products_count": count}
                self.projects = [
                    updated_project if j == i else p
                    for j, p in enumerate(self.projects)
                ]
                break

        # 8. Log activity
        self._log_activity("approved_work_product", {"work_product_title": title})

        self.error_message = ""

    @rx.event
    async def promote_current_response(self):
        """Wrapper to promote the current final response to work product.

        This is called from the work product promotion banner in the chat UI
        when a partner clicks "Promote to Work Product" at step 6.
        """
        import asyncio

        # 1. Validate that we have a final response
        if not self.final_response:
            self.error_message = "No response to promote"
            return

        # 2. Validate that a project is selected
        if not self.active_project_id:
            self.error_message = "No project selected. Please select a project first."
            return

        # 3. Extract citations from final response
        import re
        citations = []
        citation_patterns = [
            r'\[Source:\s*([^\]]+)\]',
            r'\[([^\]]+\.md)\]',
            r'Source:\s*([^\n,]+\.md)',
        ]
        for pattern in citation_patterns:
            matches = re.findall(pattern, self.final_response)
            citations.extend([m.strip() for m in matches])
        citations = list(set(citations))  # Dedupe

        # 4. Call promote_to_work_product
        self.promote_to_work_product(
            session_id=self.active_session_id or self.session_id,
            response_content=self.final_response,
            citations=citations,
        )

        # 5. Show success indicator (if no error was set)
        if not self.error_message:
            self.show_promotion_success = True
            yield

            # 6. Auto-dismiss after 3 seconds
            await asyncio.sleep(3)
            self.show_promotion_success = False

    @rx.event
    def dismiss_promotion_success(self):
        """Dismiss the promotion success toast."""
        self.show_promotion_success = False

    @rx.event
    def add_comment(self, work_product_id: str):
        """Add a comment to a work product.

        Args:
            work_product_id: ID of the work product to comment on
        """
        import uuid
        from datetime import datetime

        # 1. Validate comment not empty
        if not self.new_comment_text.strip():
            return

        # 2. Generate unique ID and create comment
        comment = {
            "id": f"comment_{uuid.uuid4().hex[:8]}",
            "user_id": self.current_user_id,
            "user_name": self.current_user_name,
            "content": self.new_comment_text.strip(),
            "timestamp": datetime.utcnow().isoformat(),
            "work_product_id": work_product_id,
        }

        # 3. Append to comments list (immutable update for Reflex)
        self.work_product_comments = self.work_product_comments + [comment]

        # 4. Clear input
        self.new_comment_text = ""

        # 5. Log activity
        self._log_activity("added_comment", {"work_product_id": work_product_id})

    @rx.event
    def fetch_comments(self, work_product_id: str):
        """Fetch comments for a specific work product.

        Args:
            work_product_id: ID of the work product to fetch comments for
        """
        # Set selected_work_product_id to track which work product is being viewed
        self.selected_work_product_id = work_product_id
        # Comments are already in state, just filter by work_product_id in the UI
        # In production: GET /api/work-products/{id}/comments

    @rx.event
    def set_new_comment_text(self, value: str):
        """Set the new comment text input value."""
        self.new_comment_text = value

    @rx.event
    def toggle_project_bar_section(self, section: str):
        """Toggle between project bar sections: projects, team, private.

        Args:
            section: One of "projects", "team", "private"
        """
        # 1. Validate section
        if section not in ["projects", "team", "private"]:
            self.error_message = f"Invalid section: {section}. Must be 'projects', 'team', or 'private'"
            return

        # 2. Set project_bar_section
        self.project_bar_section = section
        self.error_message = ""

    @rx.event
    def set_active_session_id(self, session_id: str):
        """Set the active session ID (explicit setter for Reflex 0.9 compatibility)."""
        self.active_session_id = session_id

    @rx.event
    def toggle_show_all_activities(self):
        """Toggle between showing all activities and showing only the last 5."""
        self.show_all_activities = not self.show_all_activities

    @rx.event
    def toggle_audit_details(self):
        """Toggle audit details visibility for anonymization badge (US-603).

        Partners can expand to see anonymization audit details
        (replacements count, hash).
        """
        self.show_audit_details = not self.show_audit_details

    @rx.event
    def toggle_telemetry_expanded(self):
        """Toggle telemetry detail panel visibility (US-701c).

        Expands to show step-by-step breakdown of tokens and latency.
        """
        self.show_telemetry_expanded = not self.show_telemetry_expanded

    @rx.event
    def toggle_version_history(self):
        """Toggle version history section visibility (US-702c).

        Expands/collapses the version history section in work product view.
        """
        self.show_version_history = not self.show_version_history

    @rx.event
    def toggle_quality_breakdown(self):
        """Toggle quality criteria breakdown visibility (US-703d).

        Expands/collapses the quality score breakdown showing individual criteria scores.
        """
        self.show_quality_breakdown = not self.show_quality_breakdown

    @rx.event
    def fetch_version_history(self, work_product_id: str):
        """Fetch version history for a work product (US-702c).

        Loads version history from backend for display.

        Args:
            work_product_id: ID of the work product to get versions for
        """
        # In a real implementation, this would call the backend HouseViewVersionManager
        # For now, provide mock data for UI development
        self.version_history = [
            {
                "version_id": "v_demo001",
                "level_id": 5,
                "content_hash": "a1b2c3d4e5f6",
                "created_at": datetime.now().isoformat(),
                "created_by": "Partner Demo",
                "change_summary": "Initial version approved"
            },
        ]
        self.show_version_history = True

    @rx.event
    def restore_version(self, version_id: str):
        """Restore a previous version (US-702c). Partners only.

        Creates a new version with the content from the specified version.
        This preserves the full audit trail (no deletion of history).

        Args:
            version_id: ID of the version to restore
        """
        # Check permission - only partners can restore
        if self.current_user_role != "partner":
            self.error_message = "Permission denied: Only partners can restore versions"
            return

        # In a real implementation, this would call HouseViewVersionManager.rollback_to_version()
        # For now, just log the action
        self._log_activity("restored_version", {"version_id": version_id})

        # Reset selected version
        self.selected_version_id = ""

    @rx.event
    def set_selected_version_id(self, version_id: str):
        """Set the selected version ID for preview/restore (US-702c)."""
        self.selected_version_id = version_id

    @rx.event
    def archive_project(self, project_id: str):
        """Archive a project. Only partners can archive.

        Args:
            project_id: ID of the project to archive
        """
        # 1. Check permission: only partners can archive (delete permission)
        if not self._check_permission("can_delete"):
            self.error_message = f"Permission denied: {self.current_user_role} cannot archive projects"
            return

        # 2. Find project by project_id
        project_idx = None
        for i, proj in enumerate(self.projects):
            if proj.get("id") == project_id:
                project_idx = i
                break

        if project_idx is None:
            self.error_message = f"Project not found: {project_id}"
            return

        # 3. Set project["status"] to "archived"
        updated_project = {**self.projects[project_idx], "status": "archived"}
        self.projects = [
            updated_project if i == project_idx else p
            for i, p in enumerate(self.projects)
        ]

        # 4. If active_project_id == project_id, clear it
        if self.active_project_id == project_id:
            self.active_project_id = ""
            self.project_view_mode = "list"

        # 5. Log activity (temporarily set active project to log)
        old_active = self.active_project_id
        self.active_project_id = project_id
        self._log_activity("archived_project", {"project_name": self.projects[project_idx].get("name")})
        self.active_project_id = old_active

        self.error_message = ""

    # =========================================================================
    # SHARED SESSION METHODS (US-512)
    # =========================================================================

    @rx.event
    def share_session_with_partner(self, session_id: str, partner_user_id: str):
        """Share a private session with a partner for review.

        Args:
            session_id: ID of the session to share
            partner_user_id: ID of the partner to share with
        """
        # 1. Validate: cannot share if no project
        if not self.active_project_id:
            self.error_message = "Cannot share: No active project"
            return

        # 2. Find the session
        session = next((s for s in self.private_sessions if s.get("id") == session_id), None)
        if not session:
            self.error_message = f"Session not found: {session_id}"
            return

        # 3. Create share record
        shared: dict = {
            "id": f"share_{uuid.uuid4().hex[:8]}",
            "session_id": session_id,
            "session_title": session.get("title", "Untitled Session"),
            "session_messages": session.get("messages", []),
            "shared_by": self.current_user_id,
            "shared_by_name": self.current_user_name,
            "shared_with": partner_user_id,
            "timestamp": datetime.now().isoformat(),
            "status": "pending",  # "pending" | "reviewed" | "approved" | "rejected"
            "project_id": self.active_project_id,
        }

        # 4. Add to shared sessions
        self.shared_sessions = self.shared_sessions + [shared]
        self.show_share_dialog = False
        self.selected_partner_id = ""

        # 5. Log activity
        self._log_activity("shared_session", {"session_id": session_id, "partner_id": partner_user_id})
        self.error_message = ""

    @rx.event
    def review_shared_session(self, share_id: str):
        """Partner views a shared session for review.

        Args:
            share_id: ID of the share record
        """
        share = next((s for s in self.shared_sessions if s.get("id") == share_id), None)
        if not share:
            self.error_message = f"Shared session not found: {share_id}"
            return

        # Load session messages for review
        self.review_session_messages = share.get("session_messages", [])
        self.review_session_title = share.get("session_title", "")
        self.reviewing_share_id = share_id

        # Mark as reviewed
        updated_shares = []
        for s in self.shared_sessions:
            if s.get("id") == share_id:
                updated_shares.append({**s, "status": "reviewed"})
            else:
                updated_shares.append(s)
        self.shared_sessions = updated_shares

        # Update pending count
        self._update_pending_count()
        self.error_message = ""

    @rx.event
    def get_pending_reviews(self):
        """Get sessions shared with current user awaiting review."""
        self._update_pending_count()

    def _update_pending_count(self):
        """Internal: update pending review count."""
        self.pending_review_count = len([
            s for s in self.shared_sessions
            if s.get("shared_with") == self.current_user_id and s.get("status") == "pending"
        ])

    @rx.event
    def approve_shared_session(self, share_id: str, response_content: str, citations: list):
        """Partner approves shared session, promoting to work product.

        Args:
            share_id: ID of the share record
            response_content: Content to promote as work product
            citations: List of citation dicts
        """
        share = next((s for s in self.shared_sessions if s.get("id") == share_id), None)
        if not share:
            self.error_message = f"Shared session not found: {share_id}"
            return

        # Only partners can approve
        if self.current_user_role != "partner":
            self.error_message = "Permission denied: Only partners can approve work products"
            return

        # Promote to work product
        self.promote_to_work_product(
            session_id=share.get("session_id", ""),
            response_content=response_content,
            citations=citations,
        )

        # Update share status
        updated_shares = []
        for s in self.shared_sessions:
            if s.get("id") == share_id:
                updated_shares.append({**s, "status": "approved"})
            else:
                updated_shares.append(s)
        self.shared_sessions = updated_shares

        # Update pending count
        self._update_pending_count()

        # Log activity
        self._log_activity("approved_work_product", {"share_id": share_id})
        self.error_message = ""

        # Clear review state
        self.review_session_messages = []
        self.review_session_title = ""
        self.reviewing_share_id = ""

    @rx.event
    def set_selected_partner_id(self, partner_id: str):
        """Set the selected partner ID for sharing."""
        self.selected_partner_id = partner_id

    @rx.event
    def set_show_share_dialog(self, show: bool):
        """Set whether to show the share dialog."""
        self.show_share_dialog = show

    @rx.var
    def project_partners(self) -> list[dict]:
        """Get list of partners in the active project for sharing dialog."""
        if not self.active_project_id:
            return []

        # Find active project
        project = next((p for p in self.projects if p.get("id") == self.active_project_id), None)
        if not project:
            return []

        # Filter members with partner role
        members = project.get("members", [])
        partners = [m for m in members if m.get("role") == "partner"]
        return partners

    @rx.var
    def pending_shares_for_current_user(self) -> list[dict]:
        """Get shares pending review for current user."""
        return [
            s for s in self.shared_sessions
            if s.get("shared_with") == self.current_user_id and s.get("status") == "pending"
        ]

    # =========================================================================
    # COMPUTED PROPERTIES FOR FILTERING
    # =========================================================================
    @rx.var
    def filtered_conversations(self) -> list[dict]:
        """Get conversations filtered by current project."""
        if self.project_filter == "all":
            return self.conversation_history
        elif self.project_filter == "ungrouped":
            return [c for c in self.conversation_history if not c.get("project_id")]
        return [c for c in self.conversation_history
                if c.get("project_id") == self.project_filter]

    @rx.var
    def searched_conversations(self) -> list[dict]:
        """Apply search filter to conversations."""
        if not self.search_query.strip():
            return self.filtered_conversations
        query = self.search_query.lower()
        return [
            c for c in self.filtered_conversations
            if query in c.get("title", "").lower() or query in c.get("preview", "").lower()
        ]

    @rx.var
    def project_conversation_counts(self) -> dict:
        """Count conversations per project for badges."""
        counts = {}
        for conv in self.conversation_history:
            proj_id = conv.get("project_id", "ungrouped")
            counts[proj_id] = counts.get(proj_id, 0) + 1
        return counts

    # =========================================================================
    # COMPUTED PROPERTIES
    # =========================================================================
    @rx.var
    def selected_past_responses(self) -> list[dict]:
        """Get full dict objects for selected past responses."""
        return [
            r for r in self.past_responses
            if r.get("filename", "") in self.selected_past_response_names
        ]

    @rx.var
    def selected_files(self) -> list[dict]:
        """Get full dict objects for selected files."""
        return [
            f for f in self.recommended_files
            if f.get("filename", "") in self.selected_file_names
        ]

    @rx.var
    def past_response_options(self) -> list[str]:
        """Get list of past response filenames for selection."""
        return [r.get("filename", f"Response {i}") for i, r in enumerate(self.past_responses)]

    @rx.var
    def document_options(self) -> list[str]:
        """Get list of document filenames for selection."""
        return [d.get("filename", f"Document {i}") for i, d in enumerate(self.recommended_files)]

    @rx.var
    def short_session_id(self) -> str:
        """Truncated session ID for display."""
        return f"{self.session_id[:8]}..." if self.session_id else "---"

    @rx.var
    def step_names(self) -> dict[int, str]:
        """Map step numbers to names."""
        return {
            0: "Landing",
            1: "Enter Question",
            2: "Confirm Categories",
            3: "Past Responses",
            4: "Source Documents",
            5: "Review Draft",
            6: "Complete",
        }

    @rx.var
    def current_step_name(self) -> str:
        """Get the name of the current step."""
        names = {
            0: "Landing",
            1: "Enter Question",
            2: "Confirm Categories",
            3: "Past Responses",
            4: "Source Documents",
            5: "Review Draft",
            6: "Complete",
        }
        return names.get(self.current_step, "Unknown")

    @rx.var
    def active_project(self) -> dict:
        """Get the currently active project, or empty dict if none selected."""
        if not self.active_project_id:
            return {}
        for proj in self.projects:
            if proj.get("id") == self.active_project_id:
                return proj
        return {}

    @rx.var
    def active_project_members(self) -> list[dict]:
        """Get members of the currently active project, or empty list if none."""
        if not self.active_project_id:
            return []
        for proj in self.projects:
            if proj.get("id") == self.active_project_id:
                return proj.get("members", [])
        return []


# Pre-warm orchestrator on app startup (background thread)
# This runs when the app starts, eliminating first-request lag
import threading
_prewarm_thread = threading.Thread(target=_prewarm_orchestrator, daemon=True)
_prewarm_thread.start()
