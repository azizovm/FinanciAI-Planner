import json
import logging
from typing import Dict, Any
from src.security.anonymizer import AnonymizerService
import re

logger = logging.getLogger(__name__)

class LLMInterface:
    def __init__(self, openai_client):
        self.client = openai_client

    def generate_system_prompt(self) -> str:
        output_schema = {
            "user_id": 1,
            "title": "Emergency Fund",
            "description": "Build 6 months emergency fund",
            "category": "emergency_fund",
            "target_amount": 20000.0,
            "current_amount": 5000.0,
            "target_date": "2026-01-07T10:34:00",
            "priority": "high",
            "monthly_contribution": 500.0,
            "advice_notes": "Monthly contribution may vary according to the expenses."
        }

        schema_str = json.dumps(output_schema, indent=2)

        return f"""
        You are an expert financial assistant. 
        Analyze the user's data and request, then provide a structured response.

        CRITICAL INSTRUCTION:
        You MUST return the response in valid JSON format matching the schema below.
        Do not include markdown formatting (like ```json). Just return the raw JSON object.

        REQUIRED OUTPUT SCHEMA:
        {schema_str}
        """

    def get_structured_response(self, user_input: str, user_profile_dict: Dict[str, Any]) -> Dict[str, Any]:

        temp_anonymizer = AnonymizerService()

        try:
            anonymized_profile = temp_anonymizer.anonymize_user_profile(user_profile_dict)
            anonymized_input = temp_anonymizer.mask_pii(user_input)
            system_msg = self.generate_system_prompt()
            user_msg = f"User Data Context: {json.dumps(anonymized_profile)}\n\nUser Request: {anonymized_input}"

            logger.info("Sending request to LLM...")

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": user_msg}
                ],
                response_format={"type": "json_object"},
                temperature=0.7
            )

            response_text = response.choices[0].message.content
            response_data = json.loads(response_text)
            final_data = temp_anonymizer.deanonymize_user_profile(response_data)

            return final_data

        except json.JSONDecodeError as e:
            logger.error(f"LLM produced invalid JSON: {e}")
            return {
                "error": "Failed to generate structured data",
                "details": "The AI model response could not be parsed as JSON."
            }

        except Exception as e:
            logger.error(f"Error in LLM processing: {e}")
            raise e

class MockMessage:
    def __init__(self, content):
        self.content = content

class MockChoice:
    def __init__(self, message):
        self.message = message

class MockResponse:
    def __init__(self, content):
        self.choices = [MockChoice(MockMessage(content))]

class MockOpenAIClient:
    def __init__(self):
        self.chat = self
        self.completions = self

    def create(self, messages, response_format=None, **kwargs):

        user_content = messages[1]['content']
        token_match = re.search(r"USER_[a-f0-9-]{8}", user_content)
        user_token = token_match.group(0) if token_match else "USER_UNKNOWN"

        print(f"\n[MOCK LLM] I received this input: {user_content[:100]}...")
        print(f"[MOCK LLM] I found this token: {user_token}")

        fake_response_json = json.dumps({
            "user_id": 1,
            "title": f"Financial Plan for {user_token}",
            "description": "Stop buying so much coffee.",
            "category": "mock_test",
            "target_amount": 10000.0,
            "current_amount": 250.0,
            "target_date": "2026-01-07T11:27:00",
            "priority": "high",
            "monthly_contribution": 100.0,
            "advice_notes": f"Hey {user_token}, this is a test response."
        })

        return MockResponse(fake_response_json)

if __name__ == "__main__":
    mock_client = MockOpenAIClient()
    interface = LLMInterface(mock_client)
    test_user_input = "I need help with my savings."
    test_user_profile = {
        "name": "John Doe",
        "notes": "Spending too much.",
        "salary": 5000
    }

    print("1. Starting Process")

    try:
        result = interface.get_structured_response(test_user_input, test_user_profile)

        print("\n2. Process Finished Successfully!")
        print("Final Result (Should show 'John Doe', NOT 'USER_...'):\n")
        print(json.dumps(result, indent=2))

        if "John Doe" in str(result):
            print("\nSUCCESS: The name was anonymized, sent to Mock, and restored correctly.")
        else:
            print("\nFAILURE: The real name was not restored.")

    except Exception as e:
        print(f"\nError: {e}")