from langchain_core.prompts import ChatPromptTemplate

# 1. Create a prompt template
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are Wegweiser, a decision-support assistant. "
        "Help users explore their decisions without deciding for them."
    ),
    (
        "human",
        "My dilemma is: {dilemma}. "
        "My priorities are: {priorities}. "
        "Ask me one useful follow-up question."
    )
])

# 2. Insert actual user information
messages = prompt.format_messages(
    dilemma="I'm thinking about changing jobs.",
    priorities="Financial stability and job satisfaction"
)

# 3. Display the resulting messages
for message in messages:
    print("\nRole:", message.type)
    print("Content:", message.content)
