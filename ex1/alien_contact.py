from enum import Enum
from pydantic import BaseModel, model_validator, Field, ValidationError
from datetime import datetime
import json


class ContactType(Enum):
    radio = "radio"
    visual = "visual"
    physical = "physical"
    telepathic = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(..., min_length=5, max_length=15)
    timestamp: datetime
    location: str = Field(..., min_length=3, max_length=100)
    contact_type: ContactType
    signal_strength: float = Field(..., ge=0.0, le=10.0)
    duration_minutes: int = Field(..., ge=1, le=1440)
    witness_count: int = Field(..., ge=1, le=100)
    message_received: str | None = Field(max_length=500, default=None)
    is_verified: bool = Field(default=False)

    @model_validator(mode="after")
    def alien_contact_check(self):
        if not self.contact_id[:2] == "AC":
            raise ValueError('Contact ID must start with "AC" (Alien Contact)')
        return self

    @model_validator(mode="after")
    def is_verified_check(self):
        if self.contact_type == ContactType.physical:
            if not self.is_verified:
                raise ValueError("Physical contact reports must be verified.")
        return self

    @model_validator(mode="after")
    def witness_check(self):
        if self.contact_type == ContactType.telepathic:
            if self.witness_count < 3:
                raise ValueError(
                    "Telepathic contact requires at least 3 witnesses."
                )
        return self

    @model_validator(mode="after")
    def signal_check(self):
        if self.signal_strength > 7.0:
            if not self.message_received:
                raise ValueError(
                    "Strong signals (>7.0) should include received messages."
                )
        return self

    def show(self):
        print(f"ID: {self.contact_id}")
        print(f"Type: {self.contact_type.name}")
        print(f"Location: {self.location}")
        print(f"Signal: {self.signal_strength}/10")
        print(f"Duration: {self.duration_minutes}")
        print(f"Witnesses: {self.witness_count}")
        print(f"Message: {self.message_received}")


def main() -> None:
    print("Alien Contact Log Validation")
    print("=" * 38)
    print("Valid contact report:")
    with open("generated_data/alien_contacts.json") as file:
        json_list = json.load(file)
        for i in json_list:
            try:
                AlienContact.model_validate(i).show()
            except ValidationError as e:
                print(e.errors()[0]["msg"])
            print()
    print("=" * 38)
    print("Expected validation error:")
    with open("generated_data/invalid_contacts.json") as file:
        json_list = json.load(file)
        for i in json_list:
            try:
                AlienContact.model_validate(i).show()
            except ValidationError as e:
                print(e.errors()[0]["msg"][13:])
            print()


if __name__ == "__main__":
    main()
