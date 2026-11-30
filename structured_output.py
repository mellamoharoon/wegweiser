
from pydantic import BaseModel


# 1. Define the structure of a decision option
class DecisionOption(BaseModel):
    title: str
    advantages: list[str]
    disadvantages: list[str]


# 2. Create an example option
option = DecisionOption(
    title="Explore a new job",
    advantages=[
        "Potentially better work-life balance",
        "New career opportunities"
    ],
    disadvantages=[
        "Financial uncertainty",
        "Time required for applications"
    ]
)


# 3. Display the information
print("Option:", option.title)

print("\nAdvantages:")
for advantage in option.advantages:
    print("-", advantage)

print("\nDisadvantages:")
for disadvantage in option.disadvantages:
    print("-", disadvantage)


# 4. Convert the object into JSON
print("\nJSON representation:")
print(option.model_dump_json(indent=2))

