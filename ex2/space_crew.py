from enum import Enum
from pydantic import BaseModel, Field, model_validator, ValidationError
from datetime import datetime
import json


class Rank(Enum):
    cadet = "cadet"
    officer = "officer"
    lieutenant = "lieutenant"
    captain = "captain"
    commander = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(..., min_length=3, max_length=10)
    name: str = Field(..., min_length=2, max_length=50)
    rank: Rank
    age: int = Field(..., ge=18, le=80)
    specialization: str = Field(..., min_length=3, max_length=30)
    years_experience: int = Field(..., ge=0, le=50)
    is_active: bool = Field(default=True)


class SpaceMission(BaseModel):
    mission_id: str = Field(..., min_length=5, max_length=15)
    mission_name: str = Field(..., min_length=3, max_length=100)
    destination: str = Field(..., min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(..., ge=1, le=3650)
    crew: list[CrewMember] = Field(..., min_length=1, max_length=12)
    mission_status: str = Field(default="planned")
    budget_millions: float = Field(..., ge=1.0, le=10000.0)

    @model_validator(mode="after")
    def mission_id_check(self):
        if not self.mission_id[0] == "M":
            raise ValueError('Mission ID must start with "M"')
        return self

    @model_validator(mode="after")
    def commander_or_captain_check(self):
        rank_list = [
            member
            for member in self.crew
            if member.rank == Rank.captain or member.rank == Rank.commander
        ]
        if len(rank_list) == 0:
            raise ValueError("Must have at least one Commander or Captain")
        return self

    @model_validator(mode="after")
    def long_mission_experience_check(self):
        if self.duration_days > 365:
            crew_member_five_plus = []
            crew_member_less_five = []
            for member in self.crew:
                if member.years_experience > 5:
                    crew_member_five_plus.append(member)
                else:
                    crew_member_less_five.append(member)
            if (len(crew_member_five_plus) / len(self.crew)) * 100 < 50:
                raise ValueError("Long missions (> 365 days) need 50% ")
        return self

    @model_validator(mode="after")
    def is_active_check(self):
        for member in self.crew:
            if not member.is_active:
                raise ValueError("All crew members must be active")
        return self

    def show(self):
        print(f"Mission: {self.mission_name}")
        print(f"ID: {self.mission_id}")
        print(f"Destination: {self.destination}")
        print(f"Duration: {self.duration_days}")
        print(f"Budget: {self.budget_millions}")
        print(f"Crew size: {len(self.crew)}")
        print("Crew Members:")
        for member in self.crew:
            print(f"- {member.name} ({member.rank}) - {member.specialization}")


def main():
    print("Space Mission Crew Validation")
    print("=" * 41)
    print("Valid mission created:")
    with open("generated_data/space_missions.json") as file:
        json_list = json.load(file)
        for i in json_list:
            try:
                SpaceMission.model_validate(i).show()
            except ValidationError as e:
                print(e.errors()[0]["msg"][13:])
            print()


if __name__ == "__main__":
    main()
