import re
import spacy
from typing import Dict, Any


class AnonymizerService:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        self.email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        self.phone_pattern = r'\b(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]?\d{3}[-. ]?\d{4}\b|\b\d{3}[-. ]?\d{4}\b'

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

        for name in names_to_anonymize:
            text = text.replace(name, "[NAME ANONYMIZED]")

        return text

    def anonymize_user_profile(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        if not user_data:
            raise ValueError("Empty user data.")

        clean_data = user_data.copy()
        keys_to_delete = ["user_id", "created_at", "updated_at", "completed_at"]

        for key in keys_to_delete:
            if key in clean_data:
                del clean_data[key]

        text_fields_to_anonymize = ["description", "notes", "title"]

        for field in text_fields_to_anonymize:
            if field in clean_data:
                if clean_data[field]:
                    clean_data[field] = self.mask_pii(clean_data[field])

        return clean_data

anonymizer_service = AnonymizerService()