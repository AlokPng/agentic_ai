from langgraph.graph import StateGraph
from typing import TypedDict

from agents import data_agent, eda_agent, preprocess_agent, model_agent


#  define state
class PipelineState(TypedDict):
    user_input: str
    user_state: dict
    result: dict


#  nodes
def generate_node(state: PipelineState):
    res = data_agent.run({"rows": 100}, )
    state["user_state"] = {"dataset_path": res["file"]}
    state["result"] = res
    return state


def eda_node(state: PipelineState):
    res = eda_agent.run({}, state["user_state"])
    state["result"] = res
    return state


def preprocess_node(state: PipelineState):
    res = preprocess_agent.run({}, state["user_state"])
    state["user_state"]["dataset_path"] = res["file"]
    state["result"] = res
    return state


def model_node(state: PipelineState):
    res = model_agent.run({}, state["user_state"])
    state["result"] = res
    return state


#  build graph
def build_pipeline():
    graph = StateGraph(PipelineState)

    graph.add_node("generate", generate_node)
    graph.add_node("eda", eda_node)
    graph.add_node("preprocess", preprocess_node)
    graph.add_node("model", model_node)

    # linear pipeline
    graph.set_entry_point("generate")
    graph.add_edge("generate", "eda")
    graph.add_edge("eda", "preprocess")
    graph.add_edge("preprocess", "model")

    return graph.compile()