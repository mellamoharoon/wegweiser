
from pydantic import BaseModel, Field
from langchain_core.output_parsers import PydanticOutputParser


# 1. Define the expected output
class DecisionOption(BaseModel):
    title: str = Field(description="Name of the decision option")
    advantages: list[str] = Field(
        description="Potential advantages of this option"
    )
    disadvantages: list[str] = Field(
        description="Potential disadvantages of this option"
    )


# 2. Create the parser
parser = PydanticOutputParser(
    pydantic_object=DecisionOption
)


# 3. Get formatting instructions
instructions = parser.get_format_instructions()

print("Instructions for the AI:\n")
print(instructions)


# 4. Simulate an AI response
fake_ai_response = """
{
    "title": "Explore a new job",
    "advantages": [
        "Potentially better work-life balance",
        "New opportunities"
    ],
    "disadvantages": [
        "Financial uncertainty",
        "Time required for applications"
    ]
}
"""


# 5. Parse the response
result = parser.parse(fake_ai_response)

print("\nParsed result:")
print(result)

print("\nOption title:", result.title)

