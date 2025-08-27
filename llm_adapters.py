import openai
import os
from openai.types.chat import ChatCompletionMessage

class OpenAIAdapter:
    """
    针对OpenAI API的适配器。
    """
    def __init__(self, api_key, model_name=None, base_url=None):
        if not api_key:
            raise ValueError("OpenAI API Key is required.")
        
        self.client = openai.OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.model_name = model_name or "gpt-4.1-mini"
        print(f"\033[92m[OpenAIAdapter] Initialized with model: {self.model_name}\033[0m")

    def chat_completion(self, messages, temperature=0.7):
        """
        调用OpenAI的chat completion API。
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
            )
            return response.choices[0].message
        except Exception as e:
            print(f"\033[91m[OpenAIAdapter] API调用出错: {e}\033[0m")
            return None
