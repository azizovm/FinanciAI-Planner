import re
import spacy
import uuid
import os
from typing import Dict, Any, List, Union


class AnonymizerService:
    def __init__(self):
        model_name = os.getenv("SPACY_MODEL", "en_core_web_sm")
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            # Allow the app to run without the optional spaCy model installed.
            # In this mode we still anonymize emails/phones via regex, but PERSON NER
            # will be unavailable.
            self.nlp = spacy.blank("en")
        self.email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        self.phone_pattern = r'\b(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]?\d{3}[-. ]?\d{4}\b|\b\d{3}[-. ]?\d{4}\b'
        self.token_map: Dict[str, str] = {}

    def mask_pii(self, text: str) -> str:
        if not text:
            raise ValueError("Empty text.")

        if not isinstance(text, str):
            raise ValueError("Input must be a string.")

        text = re.sub(self.email_pattern, "[EMAIL ANONYMIZED]", text)
        text = re.sub(self.phone_pattern, "[PHONE ANONYMIZED]", text)

        doc = self.nlp(text)
        names_to_anonymize = []

        for entity in doc.ents:
            if entity.label_ == "PERSON":
                names_to_anonymize.append(entity.text)

        names_to_anonymize.sort(key=len, reverse=True)

        for name in names_to_anonymize:
            existing_token = None
            for token, real_name in self.token_map.items():
                if real_name == name:
                    existing_token = token
                    break

            if existing_token:
                replacement = existing_token
            else:
                replacement = f"USER_{str(uuid.uuid4())[:8]}"
                self.token_map[replacement] = name

            text = text.replace(name, replacement)

        return text

    def anonymize_user_profile(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        if not user_data:
            raise ValueError("Empty user data.")

        clean_data = user_data.copy()
        keys_to_delete = ["user_id", "created_at", "updated_at", "completed_at"]

        for key in keys_to_delete:
            if key in clean_data:
                del clean_data[key]

        text_fields_to_anonymize = ["description", "notes", "title", "name"]

        for field in text_fields_to_anonymize:
            if field in clean_data:
                if clean_data[field]:
                    clean_data[field] = self.mask_pii(clean_data[field])

        return clean_data

    def deanonymize_string(self, text: str) -> str:
        clean_text = text
        for token, real_name in self.token_map.items():
            if token in clean_text:
                clean_text = clean_text.replace(token, real_name)
        return clean_text

    def deanonymize_user_profile(self, data: Union[Dict, List, str]) -> Any:
        if isinstance(data, list):
            return [self.deanonymize_user_profile(item) for item in data]

        if isinstance(data, dict):
            new_data = {}
            for key, value in data.items():
                new_data[key] = self.deanonymize_user_profile(value)
            return new_data

        if isinstance(data, str):
            return self.deanonymize_string(data)

        return data


# Export singleton instance
anonymizer_service = AnonymizerService()