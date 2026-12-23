---
name: evaluate-feedback
description: Investigate engineering feedback, assess the concern independently of the proposed solution, and recommend whether to address, clarify, or respectfully challenge it.
disable-model-invocation: true
---

# Feedback

Investigate read-only. Leave code, tests, Git state, project records, and external systems unchanged.

1. Read the feedback and relevant discussion. Separate each concern from its proposed solution. Identify the applicable revision, expected behavior, and approved requirements.
2. Compare expected behavior with the actual code path and available observations. Seek evidence supporting and challenging the claim. Evaluate the proposed solution on its own merits, including its trade-offs. A reviewer's seniority does not settle whether the claim or the fix is right.
3. For each concern, recommend whether to **address**, **clarify**, or **respectfully challenge** it. Cite the evidence that drove the recommendation. Say what kind of feedback it is when that clarifies the decision, such as a defect, an optional improvement, a requirements change, a misunderstanding, or something already handled. If evidence is insufficient, state what would resolve the question.
4. Recommend one next step and stop. Suggest `debug` when the cause is still unknown, `interview-me` when requirements are unsettled, or `agentic-planning` when the approach still needs agreement. When the work is clear and approved, suggest `implement` for the agent to write it or `incremental` for the user to write it.

Run relevant checks when authorized and safe. Failing to reproduce a problem does not prove it is absent. Potentially unsafe target-code execution requires explicit authorization and appropriate OS-enforced isolation. If safe execution is unavailable, use static inspection and disclose the verification gap.
