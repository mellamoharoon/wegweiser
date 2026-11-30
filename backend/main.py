
from typing import TypedDict
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END


# --------------------------------------------------
# 1. Load configuration and initialize Gemini
# --------------------------------------------------

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.4,
)


# --------------------------------------------------
# 2. Conversation state
# --------------------------------------------------

class ConversationState(TypedDict, total=False):
    stage: str
    message: str
    assistant_message: str
    suggestions: list[str]

    dilemma: str
    understanding: str
    priorities: str
    options: str
    tradeoffs: str
    selected_option: str
    next_step: str


# --------------------------------------------------
# 3. Wegweiser's AI personality and prompt
# --------------------------------------------------

SYSTEM_PROMPT = """
You are Wegweiser, a thoughtful and supportive decision-making
companion.

Your purpose is to help people make their own decisions.
You must support human agency, not replace it.

Important principles:

1. Never make the final decision for the user.
2. Never pressure the user toward a particular option.
3. Help the user understand their situation and priorities.
4. Be empathetic, respectful, neutral and non-judgmental.
5. Ask one focused question at a time.
6. Avoid overwhelming the user with long responses.
7. Do not invent facts about the user's situation.
8. Use information from the conversation when relevant.
9. If the user is uncertain, help them explore that uncertainty.
10. Do not simply agree with everything the user says.
11. Encourage reflection rather than dependency on AI.

The current conversation stage is: {stage}

Respond according to the purpose of this stage.
"""


def generate_response(
    stage: str,
    user_message: str,
    state: ConversationState,
) -> str:

    # Build context from information saved in LangGraph state.
    context = f"""
    Dilemma: {state.get("dilemma", "")}
    Additional understanding: {state.get("understanding", "")}
    Priorities: {state.get("priorities", "")}
    Options: {state.get("options", "")}
    Trade-offs: {state.get("tradeoffs", "")}
    Selected direction: {state.get("selected_option", "")}
    Next step: {state.get("next_step", "")}
    """

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        (
            "human",
            """
            Here is the information from the conversation:

            {context}

            The user's latest message is:

            {user_message}

            Write the next response as Wegweiser.
            Keep it natural and conversational.
            Ask no more than one question.
            """
        ),
    ])

    # LangChain chain: prompt -> Gemini
    chain = prompt | llm


    # Gemini can return content as a list of blocks.
    # Extract only the actual text.
    response = chain.invoke({
        "stage": stage,
        "context": context,
        "user_message": user_message,
    })

    if isinstance(response.content, str):
        return response.content.strip()

    text_parts = []

    for block in response.content:
        if isinstance(block, dict) and block.get("type") == "text":
            text_parts.append(block.get("text", ""))

        return "\n".join(text_parts).strip()




# --------------------------------------------------
# 4. Suggested answers for the mobile interface
# --------------------------------------------------

UNDERSTAND_SUGGESTIONS = [
    "I'm worried about the consequences",
    "I have several competing options",
    "I don't know what I really want",
]

PRIORITY_SUGGESTIONS = [
    "Personal growth",
    "Financial security",
    "Happiness and well-being",
    "Something else",
]

OPTIONS_SUGGESTIONS = [
    "I have two options",
    "I have several options",
    "I haven't identified any options yet",
]

TRADEOFF_SUGGESTIONS = [
    "The main advantage is...",
    "The biggest risk is...",
    "I'm not sure about the trade-offs",
]

DECIDE_SUGGESTIONS = [
    "The first option",
    "The second option",
    "I'm still undecided",
]

NEXT_STEP_SUGGESTIONS = [
    "Talk to someone",
    "Research the options",
    "Give myself time to think",
]


# --------------------------------------------------
# 5. LangGraph nodes
# --------------------------------------------------

def understand_node(state: ConversationState):

    message = state["message"]

    updated_state = {
        **state,
        "dilemma": message,
    }

    assistant_message = generate_response(
        stage="understand",
        user_message=message,
        state=updated_state,
    )

    return {
        "dilemma": message,
        "assistant_message": assistant_message,
        "suggestions": UNDERSTAND_SUGGESTIONS,
        "stage": "priorities",
    }


def priorities_node(state: ConversationState):

    message = state["message"]

    # First response: understand what makes the decision difficult.
    if not state.get("understanding"):

        updated_state = {
            **state,
            "understanding": message,
        }

        assistant_message = generate_response(
            stage="understand",
            user_message=message,
            state=updated_state,
        )

        return {
            "understanding": message,
            "assistant_message": assistant_message,
            "suggestions": PRIORITY_SUGGESTIONS,
            "stage": "priorities",
        }

    # Second response: identify the user's priorities.
    updated_state = {
        **state,
        "priorities": message,
    }

    assistant_message = generate_response(
        stage="priorities",
        user_message=message,
        state=updated_state,
    )

    return {
        "priorities": message,
        "assistant_message": assistant_message,
        "suggestions": OPTIONS_SUGGESTIONS,
        "stage": "options",
    }


def options_node(state: ConversationState):

    message = state["message"]

    updated_state = {
        **state,
        "options": message,
    }

    assistant_message = generate_response(
        stage="options",
        user_message=message,
        state=updated_state,
    )

    return {
        "options": message,
        "assistant_message": assistant_message,
        "suggestions": TRADEOFF_SUGGESTIONS,
        "stage": "tradeoffs",
    }


def tradeoffs_node(state: ConversationState):

    message = state["message"]

    updated_state = {
        **state,
        "tradeoffs": message,
    }

    assistant_message = generate_response(
        stage="tradeoffs",
        user_message=message,
        state=updated_state,
    )

    return {
        "tradeoffs": message,
        "assistant_message": assistant_message,
        "suggestions": DECIDE_SUGGESTIONS,
        "stage": "decide",
    }


def decide_node(state: ConversationState):

    message = state["message"]

    updated_state = {
        **state,
        "selected_option": message,
    }

    assistant_message = generate_response(
        stage="decide",
        user_message=message,
        state=updated_state,
    )

    return {
        "selected_option": message,
        "assistant_message": assistant_message,
        "suggestions": NEXT_STEP_SUGGESTIONS,
        "stage": "next_steps",
    }


def next_steps_node(state: ConversationState):

    message = state["message"]

    updated_state = {
        **state,
        "next_step": message,
    }

    assistant_message = generate_response(
        stage="next_steps",
        user_message=message,
        state=updated_state,
    )

    return {
        "next_step": message,
        "assistant_message": assistant_message,
        "suggestions": [
            "Explore another decision",
            "I want to reflect further",
        ],
        "stage": "complete",
    }


# --------------------------------------------------
# 6. Build the LangGraph workflow
# --------------------------------------------------

builder = StateGraph(ConversationState)

builder.add_node("understand", understand_node)
builder.add_node("priorities", priorities_node)
builder.add_node("options", options_node)
builder.add_node("tradeoffs", tradeoffs_node)
builder.add_node("decide", decide_node)
builder.add_node("next_steps", next_steps_node)


def route_by_stage(state: ConversationState):

    stage = state.get("stage", "understand")

    if stage == "complete":
        return "understand"

    return stage


builder.add_conditional_edges(
    START,
    route_by_stage,
    {
        "understand": "understand",
        "priorities": "priorities",
        "options": "options",
        "tradeoffs": "tradeoffs",
        "decide": "decide",
        "next_steps": "next_steps",
    },
)

for node_name in [
    "understand",
    "priorities",
    "options",
    "tradeoffs",
    "decide",
    "next_steps",
]:
    builder.add_edge(node_name, END)


# Save conversation state between requests.
memory = InMemorySaver()

graph = builder.compile(checkpointer=memory)


# --------------------------------------------------
# 7. FastAPI application
# --------------------------------------------------

app = FastAPI(title="Wegweiser API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Development only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    thread_id: str | None = None
    message: str


@app.get("/")
def root():
    return {"message": "Wegweiser API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}



@app.post("/api/chat")
def chat(request: ChatRequest):

    thread_id = request.thread_id or str(uuid4())

    if not request.message.strip():
        return {
            "thread_id": thread_id,
            "assistant_message": "Please enter a message.",
            "stage": "understand",
            "suggestions": [],
        }

    # Always initialize config before using it.
    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    try:
        # Check whether this conversation has already finished.
        previous_state = graph.get_state(config)

        # Start a new conversation if the previous one is complete.
        if previous_state.values.get("stage") == "complete":
            thread_id = str(uuid4())

            config = {
                "configurable": {
                    "thread_id": thread_id,
                }
            }

        # Execute the LangGraph workflow.
        result = graph.invoke(
            {
                "message": request.message.strip(),
            },
            config=config,
        )

        return {
            "thread_id": thread_id,
            "assistant_message": result["assistant_message"],
            "stage": result["stage"],
            "suggestions": result["suggestions"],
        }

    except Exception as error:
        print(f"Gemini/LangGraph error: {error}")

        raise HTTPException(
            status_code=502,
            detail="Wegweiser could not generate a response. Please try again.",
        )

