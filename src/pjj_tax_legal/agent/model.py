import logging
from typing import Optional, Union, List
import google.generativeai as genai
from .settings import GEMINI_MODEL
from .schemas import ChatMessage, Role

logger = logging.getLogger(__name__)

def _as_gemini_message(msg: Union[ChatMessage, dict]) -> dict:
    """
    Accept ChatMessage or raw dict and return a dict in Gemini's message format.
    Gemini message format: {"role": "...", "parts": ["..."]}
    """
    if isinstance(msg, ChatMessage):
        role_map = {Role.USER: "user", Role.ASSISTANT: "model", Role.TOOL: "user"}
        role = role_map.get(msg.role, "user")
        return {"role": role, "parts": [{"text": msg.content}]}
    elif isinstance(msg, dict):
        role_map = {"user": "user", "assistant": "model", "tool": "user", "system": "user"}
        role = role_map.get(msg.get("role", "user"), "user")
        return {"role": role, "parts": [{"text": msg.get("content", "")}]}
    else:
        raise ValueError("Invalid message type")

def get_model_response(
        messages: Optional[list[ChatMessage]] = None,
        message: Optional[str] = None,
        system_prompt: Optional[str] = None,
        client: Optional[genai.GenerativeModel] = None,
) -> str:
    """
    Get a response from Google Gemini model with streaming enabled for large outputs.
    """
    if messages is None and message is None:
        raise ValueError("Either 'messages' or 'message' must be provided.")

    if client is None:
        from ..utils.llm_provider import get_llm
        client = get_llm()

    gemini_history = []
    current_prompt_message_content = ""
    system_instruction_content = None

    if messages is None:
        if system_prompt:
            system_instruction_content = system_prompt
        current_prompt_message_content = message
    else:
        for msg_obj in messages:
            if msg_obj.role == Role.SYSTEM:
                system_instruction_content = msg_obj.content
            else:
                gemini_formatted_msg = _as_gemini_message(msg_obj)
                if msg_obj == messages[-1]:
                    current_prompt_message_content = gemini_formatted_msg["parts"][0]["text"]
                else:
                    gemini_history.append(gemini_formatted_msg)

    # Note: In the new setup, the client is already initialized. 
    # If we need to change system_instruction, we might need a new model instance from the same genai config.
    # However, for consistency with the existing provider, we'll try to use the provided client.
    
    # If system_instruction is provided, we create a new GenerativeModel instance using the same configuration
    # but with the specific system instruction. This is how google.generativeai handles system instructions.
    active_client = client
    if system_instruction_content:
        # We assume genai.configure was already called by LLMProvider
        active_client = genai.GenerativeModel(
            model_name=client.model_name if hasattr(client, 'model_name') else 'gemini-flash-latest',
            system_instruction=system_instruction_content
        )

    parts: list[str] = []
    chunk_count = 0
    try:
        chat_session = active_client.start_chat(history=gemini_history)
        stream = chat_session.send_message(current_prompt_message_content, stream=True)

        for chunk in stream:
            chunk_count += 1
            if chunk.text:
                parts.append(chunk.text)

    except Exception as e:
        logger.error(f"[Gemini API] Streaming error: {type(e).__name__}: {str(e)}", exc_info=True)

    result = "".join(parts)
    logger.info(f"[Gemini API] Response received: {len(result)} characters, {chunk_count} chunks")

    return result
