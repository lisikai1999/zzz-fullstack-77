from fastapi import APIRouter
from ..schemas import (
    DepParseRequest, DepParseResponse, TransitionStateResponse,
    ValidateTransitionRequest, ValidateTransitionResponse
)
from ..core.dependency.state import Arc, ParserState, initial_state
from ..core.dependency.transition import Action, is_valid, apply_action, get_available_actions
from ..core.dependency.oracle import parse_with_oracle, validate_user_action, static_oracle

router = APIRouter(prefix="/api/dep", tags=["dependency"])


@router.post("/parse", response_model=DepParseResponse)
def dep_parse(data: DepParseRequest):
    gold_arcs = [Arc(head=a.head, dep=a.dep, relation=a.relation) for a in data.gold_arcs]
    result = parse_with_oracle(data.tokens, gold_arcs)

    steps = [
        TransitionStateResponse(
            step=s["step"],
            action=s["action"],
            relation=s["relation"],
            stack=s["stack"],
            buffer=s["buffer"],
            arcs=s["arcs"],
            is_valid=s["is_valid"],
            violation=s["violation"]
        )
        for s in result["steps"]
    ]

    return DepParseResponse(
        sentence=result["sentence"],
        steps=steps,
        final_arcs=result["final_arcs"],
        is_projective=result["is_projective"],
        crossing_arcs=result["crossing_arcs"]
    )


@router.post("/validate-transition", response_model=ValidateTransitionResponse)
def validate_transition(data: ValidateTransitionRequest):
    gold_arcs = [Arc(head=a.head, dep=a.dep, relation=a.relation) for a in data.gold_arcs]
    state = ParserState(
        stack=data.current_state["stack"],
        buffer=data.current_state["buffer"],
        arcs=[Arc(**a) for a in data.current_state.get("arcs", [])],
        step=data.current_state.get("step", 0)
    )

    try:
        action = Action(data.action)
    except ValueError:
        return ValidateTransitionResponse(
            is_valid=False,
            violation=f"未知动作: {data.action}",
            is_oracle_recommended=False,
            oracle_action="SHIFT",
            oracle_relation=""
        )

    result = validate_user_action(state, action, data.relation, gold_arcs)
    return ValidateTransitionResponse(**result)


@router.post("/step")
def dep_step(data: dict):
    state = ParserState(
        stack=data["current_state"]["stack"],
        buffer=data["current_state"]["buffer"],
        arcs=[Arc(**a) for a in data["current_state"].get("arcs", [])],
        step=data["current_state"].get("step", 0)
    )

    try:
        action = Action(data["action"])
    except ValueError:
        return {"error": f"未知动作: {data['action']}"}

    valid, violation = is_valid(state, action)
    if not valid:
        return {"error": violation, "is_valid": False}

    new_state = apply_action(state, action, data.get("relation", "dep"))
    return {
        "is_valid": True,
        "new_state": new_state.to_dict(),
        "is_terminal": new_state.is_terminal(),
        "available_actions": get_available_actions(new_state)
    }


@router.post("/available-actions")
def available_actions(data: dict):
    state = ParserState(
        stack=data["stack"],
        buffer=data["buffer"],
        arcs=[Arc(**a) for a in data.get("arcs", [])],
        step=data.get("step", 0)
    )
    return {"actions": get_available_actions(state)}
