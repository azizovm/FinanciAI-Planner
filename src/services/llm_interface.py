import asyncio
from src.security.anonymizer import AnonymizerService


class LLMInterface:
    def __init__(self):
        self.anonymizer = AnonymizerService()

    async def get_financial_advice(self, user_input: str) -> str:

        print(f"🔒 Raw Input: {user_input}")
        sanitized_input = self.anonymizer.mask_pii(user_input)
        print(f"🛡️ Sanitized Input to LLM: {sanitized_input}")
        llm_response = await self._call_openai_mock(sanitized_input)
        print(f"🤖 Raw LLM Response: {llm_response}")
        final_response = self.anonymizer.deanonymize_user_profile(llm_response)
        print(f"✅ Final Response to User: {final_response}")

        return final_response

    async def _call_openai_mock(self, prompt: str) -> str:
        if "USER_" in prompt:
            return f"Hello there! I see you are {prompt.split('name is ')[-1] if 'name is' in prompt else 'a user'}. Based on your input: '{prompt}', I recommend saving 20% of your income."
        else:
            return "I can help you with your finances. What are your goals?"

llm_service = LLMInterface()
