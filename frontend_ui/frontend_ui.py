import reflex as rx
import os
import google.genai as genai
from dotenv import load_dotenv

load_dotenv()

# Configure the Gemini API
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])



class QA(rx.Base):
    """A question and answer pair."""

    question: str
    answer: str


class State(rx.State):
    """The app state."""

    # A dict from the chat name to the list of questions and answers.
    chats: dict[str, list[QA]] = {
        "Intros": [
            QA(
                question="What is Reflex?",
                answer="A way to build web apps in pure Python!",
            ),
            QA(
                question="What can I make with it?",
                answer="Anything from a simple website to a complex web app!",
            ),
        ]
    }

    # The current question.
    question: str

    # The name of the current chat.
    current_chat = "Intros"

    # Whether we are processing the question.
    processing = False

    # The name of the new chat.
    new_chat_name: str = ""

    def create_chat_from_form(self, form_data: dict[str, str]):
        """Create a new chat from the form."""
        # Add the new chat to the list of chats.
        self.chats[form_data["new_chat_name"]] = []
        self.new_chat_name = ""

    def create_chat_from_button(self):
        """Create a new chat from the button."""
        # Add the new chat to the list of chats.
        if self.new_chat_name:
            self.chats[self.new_chat_name] = []
            self.new_chat_name = ""

    def delete_chat(self):
        """Delete the current chat."""
        del self.chats[self.current_chat]
        self.current_chat = "Intros"

    @rx.var
    def chat_titles(self) -> list[str]:
        """Get the list of chat titles."""
        return list(self.chats.keys())

    async def generate_content(self):
        """Get the answer from the API."""
        if not self.question.strip():
            return

        self.processing = True
        self.chats[self.current_chat].append(
            QA(question=self.question, answer="")
        )
        self.question = ""
        yield

        # Stream the response from the API.
        res = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=self.chats[self.current_chat][-1].question,
            stream=True
        )
        for chunk in res:
            self.chats[self.current_chat][-1].answer += chunk.text
            yield


def qa(qa: QA) -> rx.Component:
    """A question and answer component."""
    return rx.box(
        rx.box(
            rx.text(
                qa.question,
                bg=rx.color("gray", 4),
                px="4",
                py="2",
                border_radius="lg",
            ),
            text_align="right",
            margin_top="1em",
        ),
        rx.box(
            rx.text(
                qa.answer,
                bg=rx.color("accent", 4),
                px="4",
                py="2",
                border_radius="lg",
            ),
            text_align="left",
            padding_top="1em",
        ),
        width="100%",
    )


def chat_area() -> rx.Component:
    """The chat area."""
    return rx.box(
        rx.vstack(
            rx.box(
                rx.foreach(
                    State.chats[State.current_chat],
                    qa,
                )
            ),
            py="8",
            flex="1",
            width="100%",
            max_width="50em",
            padding_x="4",
            align_self="center",
            overflow="hidden",
            padding_bottom="5em",
        )
    )


def chat_input() -> rx.Component:
    """The chat input."""
    return rx.box(
        rx.hstack(
            rx.input(
                value=State.question,
                placeholder="Ask a question",
                on_change=State.set_question,
                flex="1",
            ),
            rx.button(
                "Ask",
                on_click=State.generate_content,
                is_loading=State.processing,
            ),
        ),
        display="flex",
        width="100%",
        max_width="50em",
        mx="auto",
        position="sticky",
        bottom="0",
        left="0",
        py="4",
        bg=rx.color("mauve", 2),
        border_top=f"1px solid {rx.color('mauve', 4)}",
    )


def sidebar() -> rx.Component:
    """The sidebar."""
    return rx.drawer.root(
        rx.drawer.trigger(
            rx.button(
                rx.icon("menu"),
                position="fixed",
                top="1em",
                left="1em",
                z_index="10",
            ),
        ),
        rx.drawer.overlay(),
        rx.drawer.portal(
            rx.drawer.content(
                rx.vstack(
                    rx.heading("Chats"),
                    rx.foreach(
                        State.chat_titles,
                        lambda chat: rx.hstack(
                            rx.button(
                                chat,
                                on_click=lambda: State.set_current_chat(chat),
                                flex="1",
                            ),
                            rx.button(
                                rx.icon("trash"),
                                on_click=State.delete_chat,
                            ),
                        ),
                    ),
                    rx.form.root(
                        rx.hstack(
                            rx.input(
                                value=State.new_chat_name,
                                placeholder="New chat",
                                on_change=State.set_new_chat_name,
                                flex="1",
                            ),
                            rx.button(
                                "+",
                                on_click=State.create_chat_from_button,
                            ),
                        ),
                        on_submit=State.create_chat_from_form,
                    ),
                    align_items="stretch",
                    width="100%",
                ),
                top="auto",
                right="auto",
                height="100%",
                width="20em",
                padding="2em",
                bg=rx.color("mauve", 2),
            )
        ),
        direction="left",
    )


def index() -> rx.Component:
    """The main app."""
    return rx.fragment(
        sidebar(),
        rx.box(
            chat_area(),
            chat_input(),
            height="100vh",
            width="100vw",
            overflow="hidden",
        ),
    )


# Add state and page to the app.
app = rx.App()
app.add_page(index)
