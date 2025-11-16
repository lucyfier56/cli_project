from groq import Groq
import os
import json


class Claude:
    def __init__(self, model: str):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = model

    def add_user_message(self, messages: list, message):
        # Handle tool results (list of tool result blocks)
        if isinstance(message, list) and len(message) > 0 and isinstance(message[0], dict) and "tool_use_id" in message[0]:
            # Convert tool results to Groq format - each tool result is a separate message
            for tool_result in message:
                tool_message = {
                    "role": "tool",
                    "content": tool_result.get("content", ""),
                    "tool_call_id": tool_result.get("tool_use_id"),
                }
                messages.append(tool_message)
        else:
            user_message = {
                "role": "user",
                "content": message.get("content") if isinstance(message, dict) else message,
            }
            messages.append(user_message)

    def add_assistant_message(self, messages: list, message):
        assistant_message = {
            "role": "assistant",
            "content": message.get("content") if isinstance(message, dict) else message,
        }

        # If there are tool calls, add them in Groq format
        if isinstance(message, dict) and "tool_calls" in message:
            assistant_message["tool_calls"] = [
                {
                    "id": tc["id"],
                    "type": "function",
                    "function": {
                        "name": tc["name"],
                        "arguments": json.dumps(tc["input"]) if isinstance(tc["input"], dict) else tc["input"],
                    }
                }
                for tc in message["tool_calls"]
            ]

        messages.append(assistant_message)

    def text_from_message(self, message):
        if isinstance(message, dict) and "content" in message:
            return message["content"]
        return str(message.choices[0].message.content if hasattr(message, "choices") else message)

    def chat(
        self,
        messages,
        system=None,
        temperature=1.0,
        stop_sequences=[],
        tools=None,
        thinking=False,
        thinking_budget=1024,
    ):
        # Add system message as the first message if provided
        chat_messages = messages.copy()
        if system:
            chat_messages.insert(0, {
                "role": "system",
                "content": system
            })

        params = {
            "model": self.model,
            "max_tokens": 8000,
            "messages": chat_messages,
            "temperature": temperature,
        }

        if stop_sequences:
            params["stop"] = stop_sequences

        if tools:
            params["tools"] = tools

        # Groq doesn't support thinking parameter, so we ignore it

        response = self.client.chat.completions.create(**params)

        # Convert Groq response to a format compatible with existing code
        message = response.choices[0].message
        result = {
            "content": message.content or "",
            "role": "assistant",
            "model": response.model,
            "stop_reason": response.choices[0].finish_reason,
        }

        # Handle tool calls from Groq response
        if hasattr(message, "tool_calls") and message.tool_calls:
            result["tool_calls"] = [
                {
                    "type": "tool_use",
                    "id": tc.id,
                    "name": tc.function.name,
                    "input": json.loads(tc.function.arguments) if isinstance(tc.function.arguments, str) else tc.function.arguments,
                }
                for tc in message.tool_calls
            ]

        return result
