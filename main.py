
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command


# 1. Define the information Wegweiser remembers
class WegweiserState(TypedDict):
    dilemma: str
    priorities: str
    options: list[str]
    selected_option: str


# 2. Check whether the dilemma is clear
def check_dilemma(state: WegweiserState):
    return {}


# 3. Choose the next stage
def route_after_check(state: WegweiserState):
    if not state["dilemma"].strip():
        return "clarify"

    return "priorities"


# 4. Ask the user to clarify
def clarify_dilemma(state: WegweiserState):
    answer = interrupt(
        "Could you explain what decision you are facing?"
    )

    return {"dilemma": answer}


# 5. Understand the user's priorities
def identify_priorities(state: WegweiserState):
    answer = interrupt(
        "What matters most to you in this decision?"
    )

    return {"priorities": answer}


# 6. Explore possible options
def explore_options(state: WegweiserState):
    options = [
        "Keep the current situation for now.",
        "Explore a change through a small, manageable step."
    ]

    return {"options": options}


# 7. Let the human choose
def human_decision(state: WegweiserState):
    prompt = (
        "Here are two possible options:\n"
        f"1. {state['options'][0]}\n"
        f"2. {state['options'][1]}\n\n"
        "Which option would you like to explore?"
    )

    choice = interrupt(prompt)

    return {"selected_option": choice}


# 8. Create the graph
graph = StateGraph(WegweiserState)

graph.add_node("check", check_dilemma)
graph.add_node("clarify", clarify_dilemma)
graph.add_node("priorities", identify_priorities)
graph.add_node("options", explore_options)
graph.add_node("decision", human_decision)


# 9. Connect the nodes
graph.add_edge(START, "check")

graph.add_conditional_edges(
    "check",
    route_after_check,
    {
        "clarify": "clarify",
        "priorities": "priorities"
    }
)

graph.add_edge("clarify", "priorities")
graph.add_edge("priorities", "options")
graph.add_edge("options", "decision")
graph.add_edge("decision", END)


# 10. Add checkpointing
memory = InMemorySaver()
app = graph.compile(checkpointer=memory)


# 11. Start a conversation
config = {
    "configurable": {
        "thread_id": "wegweiser_session_1"
    }
}

print("Welcome to Wegweiser!")
dilemma = input("\nWhat decision are you struggling with? ")

initial_state = {
    "dilemma": dilemma,
    "priorities": "",
    "options": [],
    "selected_option": ""
}


# 12. Run and resume the graph whenever it pauses
result = app.invoke(initial_state, config)

while "__interrupt__" in result:
    pause = result["__interrupt__"][0]

    print("\nWegweiser:", pause.value)
    user_answer = input("\nYou: ")

    result = app.invoke(
        Command(resume=user_answer),
        config
    )


# 13. Display the final result
print("\n------------------------------")
print("Wegweiser conversation complete")
print("------------------------------")

print("Your dilemma:", result["dilemma"])
print("Your priorities:", result["priorities"])
print("Your selected option:", result["selected_option"])

print("\nWegweiser: Remember, the final decision is yours.")
