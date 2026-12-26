"""LangGraph workflow: Profile -> Role Match -> Skill Gap -> Planning -> Coach.
Quiz results feed back in by running the graph again (evaluate and adapt)."""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from .agents import coach_agent, planning_agent, profile_agent, role_match_agent, skill_gap_agent


class AgentState(TypedDict):
    student: dict


def _build():
    graph = StateGraph(AgentState)
    steps = [("profile", profile_agent), ("role_match", role_match_agent),
             ("skill_gap", skill_gap_agent), ("planning", planning_agent), ("coach", coach_agent)]
    previous = START
    for name, agent in steps:
        graph.add_node(name, agent.run)
        graph.add_edge(previous, name)
        previous = name
    graph.add_edge(previous, END)
    return graph.compile()


_GRAPH = _build()


def run_agent(student: dict) -> dict:
    return _GRAPH.invoke({"student": student})["student"]
