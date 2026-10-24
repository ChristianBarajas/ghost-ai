from typing import Any, Dict, Optional


FAILURE_TYPES = {
    "bad_input",
    "executor_failure",
    "verification_failure",
    "external_change",
    "skill_design_issue",
    "unknown",
}


def diagnose_task_failure(
    *,
    status: str,
    success: Optional[bool],
    verified: Optional[bool],
    skill: Optional[str],
    result: Optional[Dict[str, Any]],
    error: Optional[str],
) -> Dict[str, Any]:
    """
    Diagnose why a GHOST execution failed.

    This is intentionally conservative.

    The goal is not to pretend GHOST understands
    every failure perfectly. The goal is to turn
    raw task outcomes into a useful first-level
    explanation that later self-improvement logic
    can reason about.
    """

    # --------------------------------------------------
    # SUCCESSFUL EXECUTION
    # --------------------------------------------------

    if (
        status == "completed"
        and success is True
        and verified is not False
    ):
        return {
            "failure_type": None,
            "failure_reason": None,
            "should_revise_skill": False,
        }

    normalized_error = (
        error.lower()
        if error
        else ""
    )

    # --------------------------------------------------
    # BAD INPUT
    # --------------------------------------------------

    bad_input_markers = (
        "missing variable",
        "missing input",
        "required variable",
        "required input",
        "invalid input",
        "invalid path",
        "path does not exist",
        "file not found",
        "directory not found",
        "no such file",
    )

    if any(
        marker in normalized_error
        for marker in bad_input_markers
    ):
        return {
            "failure_type": "bad_input",
            "failure_reason": (
                "The skill could not execute because "
                "one or more required inputs were "
                "missing or invalid."
            ),
            "should_revise_skill": False,
        }

    # --------------------------------------------------
    # SKILL DESIGN ISSUE
    # --------------------------------------------------

    skill_design_markers = (
        "unsupported action",
        "unknown action",
        "unsupported target",
        "unknown target",
        "undeclared variable",
        "invalid skill",
        "invalid workflow",
        "template variable",
        "not supported by this executor",
    )

    if any(
        marker in normalized_error
        for marker in skill_design_markers
    ):
        return {
            "failure_type": "skill_design_issue",
            "failure_reason": (
                "The skill definition appears to "
                "contain behavior that GHOST's "
                "current executors cannot correctly "
                "interpret or perform."
            ),
            "should_revise_skill": True,
        }

    # --------------------------------------------------
    # EXTERNAL CHANGE / ENVIRONMENT
    # --------------------------------------------------

    external_markers = (
        "timeout",
        "timed out",
        "connection refused",
        "connection reset",
        "dns",
        "network",
        "net::",
        "http 404",
        "http 403",
        "http 500",
        "navigation failed",
        "page closed",
        "selector",
        "element not found",
    )

    if any(
        marker in normalized_error
        for marker in external_markers
    ):
        return {
            "failure_type": "external_change",
            "failure_reason": (
                "The workflow appears to have been "
                "blocked by an external system, "
                "website, network condition, or "
                "changed page behavior."
            ),
            "should_revise_skill": False,
        }

    # --------------------------------------------------
    # EXECUTOR FAILURE
    # --------------------------------------------------

    if error:
        return {
            "failure_type": "executor_failure",
            "failure_reason": (
                "GHOST encountered an exception while "
                "executing the selected skill."
            ),
            "should_revise_skill": False,
        }

    # --------------------------------------------------
    # VERIFICATION FAILURE
    # --------------------------------------------------

    if verified is False:
        return {
            "failure_type": "verification_failure",
            "failure_reason": (
                "The workflow executed, but GHOST "
                "could not verify that the expected "
                "outcome was successfully produced."
            ),
            "should_revise_skill": False,
        }

    # --------------------------------------------------
    # UNKNOWN
    # --------------------------------------------------

    if (
        status == "failed"
        or success is False
    ):
        return {
            "failure_type": "unknown",
            "failure_reason": (
                "The execution failed, but the "
                "available task data is not sufficient "
                "to determine a specific cause."
            ),
            "should_revise_skill": False,
        }

    return {
        "failure_type": None,
        "failure_reason": None,
        "should_revise_skill": False,
    }