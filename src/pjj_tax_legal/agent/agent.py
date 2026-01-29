import logging
from .engine import execute_sandboxed_code
from .model import get_model_response
from ..utils.llm_provider import get_llm
from .utils import (
    load_system_prompt,
    create_memory_if_not_exists,
    extract_python_code,
    format_results,
    extract_reply,
    extract_thoughts,
)
from .settings import (
    MEMORY_PATH,
    SAVE_CONVERSATION_PATH,
    MAX_TOOL_TURNS,
)
from .schemas import ChatMessage, Role, AgentResponse
from typing import Union, Tuple
import json
import os
import uuid

logger = logging.getLogger(__name__)

class Agent:
    def __init__(
        self,
        max_tool_turns: int = MAX_TOOL_TURNS,
        memory_path: str = None,
        predetermined_memory_path: bool = False,
        **kwargs  # Accept and ignore legacy kwargs
    ):
        self.system_prompt = load_system_prompt()
        self.messages: list[ChatMessage] = [
            ChatMessage(role=Role.SYSTEM, content=self.system_prompt)
        ]
        self.max_tool_turns = max_tool_turns
        
        logger.info(f"--- [Agent] Initializing LLM from shared provider ---")
        # FORCE OVERWRITE to use shared provider, ignore model parameter
        self.model = get_llm()
        self._client = self.model
        logger.info(f"--- [Agent] LLM initialized successfully: {self.model.__class__.__name__} ---")

        if memory_path is not None:
            if predetermined_memory_path:
                self.memory_path = os.path.join("memory", memory_path)
            else:
                self.memory_path = memory_path
        else:
            self.memory_path = os.path.join("memory", MEMORY_PATH)

        self.memory_path = os.path.abspath(self.memory_path)
        logger.info(f"[Agent] Agent initialized with memory_path: {self.memory_path}")

    def _add_message(self, message: Union[ChatMessage, dict]):
        if isinstance(message, dict):
            self.messages.append(ChatMessage(**message))
        elif isinstance(message, ChatMessage):
            self.messages.append(message)
        else:
            raise ValueError("Invalid message type")

    def extract_response_parts(self, response: str) -> Tuple[str, str, str]:
        thoughts = extract_thoughts(response)
        reply = extract_reply(response)
        python_code = extract_python_code(response)
        return thoughts, reply, python_code

    def chat(self, message: str) -> AgentResponse:
        logger.debug(f"[Agent.chat] Called with message length: {len(message)}")
        self._add_message(ChatMessage(role=Role.USER, content=message))

        logger.debug(f"[Agent.chat] Calling get_model_response() with {len(self.messages)} messages")
        response = get_model_response(
            messages=self.messages,
            client=self._client,
        )
        logger.debug(f"[Agent.chat] Received response from get_model_response(): {len(response)} characters")

        thoughts, reply, python_code = self.extract_response_parts(response)

        result = ({}, "")
        if python_code:
            create_memory_if_not_exists(self.memory_path)
            result = execute_sandboxed_code(
                code=python_code,
                allowed_path=self.memory_path,
                import_module="pjj_tax_legal.agent.tools",
            )

        self._add_message(ChatMessage(role=Role.ASSISTANT, content=response))

        remaining_tool_turns = self.max_tool_turns
        while remaining_tool_turns > 0 and not reply:
            self._add_message(
                ChatMessage(role=Role.USER, content=format_results(result[0], result[1]))
            )
            response = get_model_response(
                messages=self.messages,
                client=self._client,
            )

            thoughts, reply, python_code = self.extract_response_parts(response)
            self._add_message(ChatMessage(role=Role.ASSISTANT, content=response))
            if python_code:
                create_memory_if_not_exists(self.memory_path)
                result = execute_sandboxed_code(
                    code=python_code,
                    allowed_path=self.memory_path,
                    import_module="pjj_tax_legal.agent.tools",
                )
            remaining_tool_turns -= 1

        return AgentResponse(thoughts=thoughts, reply=reply, python_block=python_code, execution_results=result[0])

    def generate_response(self, prompt: str) -> str:
        logger.debug(f"[Agent.generate_response] Called with prompt length: {len(prompt)}")
        response = self.chat(prompt)
        logger.debug(f"[Agent.generate_response] Chat response - reply: {len(response.reply) if response.reply else 0}, thoughts: {len(response.thoughts) if response.thoughts else 0}")
        if response.reply:
            return response.reply
        elif response.thoughts:
            return response.thoughts
        else:
            logger.warning(f"[Agent.generate_response] WARNING: Both reply and thoughts are empty")
            return ""

    def generate_text(self, prompt: str, system_prompt: str = None) -> str:
        logger.debug(f"[Agent.generate_text] Called with prompt length: {len(prompt)}")
        if system_prompt is None:
            system_prompt = "You are a senior tax advisor at KPMG Vietnam. Generate professional, well-structured responses."
        
        temp_messages = [
            ChatMessage(role=Role.SYSTEM, content=system_prompt),
            ChatMessage(role=Role.USER, content=prompt)
        ]
        
        logger.debug(f"[Agent.generate_text] Calling get_model_response() with {len(temp_messages)} messages (direct call, no tool loop)")
        response = get_model_response(
            messages=temp_messages,
            client=self._client,
        )
        logger.debug(f"[Agent.generate_text] Received response: {len(response)} characters")
        return response

    def save_conversation(self, log: bool = False, save_folder: str = None):
        if not os.path.exists(SAVE_CONVERSATION_PATH):
            os.makedirs(SAVE_CONVERSATION_PATH, exist_ok=True)

        unique_id = uuid.uuid4()
        if not save_folder:
            file_path = os.path.join(SAVE_CONVERSATION_PATH, f"convo_{unique_id}.json")
        else:
            folder_path = save_folder
            if not os.path.exists(folder_path):
                os.makedirs(folder_path)
            file_path = os.path.join(folder_path, f"convo_{unique_id}.json")

        messages = [
            (
                ChatMessage(role=Role.TOOL, content=message.content)
                if message.content.startswith("<result>")
                else ChatMessage(role=message.role, content=message.content)
            )
            for message in self.messages
        ]
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump([message.model_dump() for message in messages], f, indent=4, ensure_ascii=False)
        except Exception as e:
            if log:
                logger.error(f"Error saving conversation: {e}", exc_info=True)
        if log:
            logger.info(f"Conversation saved to {file_path}")
