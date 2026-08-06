from typing import TypedDict,Literal
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import get_settings
from langgraph.graph import END, StateGraph

from scripts.module2_rephrase import chain as rephrase_chain
from scripts.module3_action_items import chain as action_items_chain

#NoteState extending the TypedDict is basically the shared state variable that will be shared through out the 
#graph so that the router can use this. note_text is the input, intent is filled bt the router and result gets 
#filled by whichever specialist runs
class NoteState(TypedDict):
    note_text: str
    intent: str
    result: str


#RouterDecision class is used to offer options to the router so that it can pick between these literal and nothign more
#based on the note_text, Pick a literal that will do the job
class RouterDecision(BaseModel):
    intent: Literal["rephrase","action_items"]

settings= get_settings()

model = ChatOpenAI(
    base_url=settings.ai_server_base_url,
    api_key=settings.ai_server_api_key,
    model="qwen2.5-agent"
)

router_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Classify what the user wants done to this note. Reply with "
            "'rephrase' if they want it reworded or made clearer, or "
            "'action_items' if they want actionable tasks extracted from it.",
        ),
        ("user","{note_text}")
    ]
)

router_chain = router_prompt | model.with_structured_output(RouterDecision)

#a fucntion which will be used as a node in the graph to make a decision
def router_node(state: NoteState) -> dict:
    decision = router_chain.invoke({"note_text":state["note_text"]})
    return {"intent":decision.intent}

#reusing the chain we built for rephrasing as a node
def rephrase_node(state: NoteState) -> dict:
    result = rephrase_chain.invoke({"note_text": state["note_text"]})
    return {"result":result}


#reusing the chain we built for action_items as a node 
def action_items_node(state: NoteState)->dict:
    action_items = action_items_chain.invoke({"note_text":state["note_text"]})
    formatted="\n".join(f"- {item.task}" for item in action_items.items)
    return {"result":formatted}


def route(state:NoteState)-> str:
    return state["intent"]

graph_builder = StateGraph(NoteState)
graph_builder.add_node("router",router_node)
graph_builder.add_node("rephrase",rephrase_node)
graph_builder.add_node("action_items",action_items_node)

graph_builder.set_entry_point("router")
graph_builder.add_conditional_edges(
    "router",
    route,
    {"rephrase":"rephrase","action_items":"action_items"},
)
graph_builder.add_edge("rephrase",END)
graph_builder.add_edge("action_items",END)

graph = graph_builder.compile()


if __name__ == "__main__":
    rephrase_note = "so basically what happened is the meeting got moved to thursday instead of wednesday because sarah is out and also we need to figure out the budget thing"
    action_note = "Had a good chat with the team today. Need to send the budget report to Sarah by Friday. Also enjoyed the coffee this morning. Don't forget to book the conference room for Monday's review."

    result1 = graph.invoke({"note_text": action_note,"intent":"", "result":""})
    print("--- routed to:", result1["intent"], "---")
    print(result1["result"])

    result2 = graph.invoke({"note_text":rephrase_note,"intent":"","result":""})
    print("--- routed to:", result2["intent"], "---")
    print(result2["result"])


