# ASSN1 — Secure Development Journal

**Name:** …  
**Admin No.:** …  
**LU-Group:** IT2128-0_  
**Assigned variation:** …

## How to use this journal

Record significant decisions and reviews as your work progresses. Complete each milestone as you reach the corresponding stage of development. Do not leave the journal until the end of the assignment. Explain your reasoning in your own words, using short paragraphs or bullet points. Refer to files, functions, Git commits and verification case IDs rather than copying code or test results into this journal. Keep detailed verification evidence in `docs/verification_record.md`.

Use the relevant secure development practices from Topic 3.2, including concepts from the NIST Secure Software Development Framework (SSDF), when explaining your decisions. You do not need a separate SSDF compliance report.

The milestone dates below are recommended progress targets, not separate submission deadlines. At each milestone, commit and push your work to your assigned GitLab project using the milestone commit message specified below. Start at version 1 for each milestone. If you revise a completed milestone, increase its version number by 1 (e.g. `[M01-1] Design readiness` becomes `[M01-2] Design readiness`). Keep previous commits and use each versioned milestone message only once. For other commits, use meaningful descriptive messages. Refer to milestone commits by their full versioned messages; you do not need to record commit IDs. There is one formal coursework deadline: **Sunday, 24 January 2027**.

The checkpoints are your own reviews; lecturer approval is not required. Explain your judgement, including any remaining issues and actions. There is no required number of journal entries or word count.

## M01 — Requirements and design

*Recommended: 3 January 2027 (Week 11). Initial milestone commit message: `[M01-1] Design readiness`.*

Complete this section after reviewing the requirements and familiarising yourself with the starter application, but before making implementation changes.

**Date completed:** …  
**Milestone commit message(s):** …

### Requirements and proposed approach

- What security and business requirements must your common application and assigned module satisfy? Identify the important rules, interactions and risks, using requirement IDs or brief section references where useful.
- What existing controls and functionality should be retained? What areas need investigation or change?
- What technical approach and change boundaries do you propose? Explain significant choices and why they suit the requirements.
- How will you verify your proposed approach, including legitimate behaviour, rejected operations, important boundary conditions and regression risks? Identify what the supplied tests may not establish.

**Response:** …

### CP01 — Design readiness

Are you ready to begin implementation? Explain your judgement, remaining uncertainties and next actions. Refer to your proposed design and verification plan.

**Judgement and next actions:** …

## M02 — Common implementation

*Recommended: 10 January 2027 (Week 12). Initial milestone commit message: `[M02-1] Common implementation`.*

Update this section as you work on CT01 and CT02. Complete it at the end of this stage of development.

**Date completed:** …  
**Milestone commit message(s):** …

Record significant decisions and security-focused code review findings from common application security (CT01) and confidential data protection (CT02). Explain how your approach evolved from M01, where applicable. Use the entry format below; repeat as needed.

### Decision / review entry

**Requirement or issue:** …

**Decision and reasoning:** …

**Review and action:** What did you examine, discover, retain, change or decide not to change? …

**Evidence reference:** Relevant file/function, commit message or verification case ID. …

## M03 — Assigned module implementation

*Recommended: 17 January 2027 (Week 13). Initial milestone commit message: `[M03-1] Assigned module implementation`.*

Update this section as you work on CT03. Complete it at the end of this stage of development.

**Date completed:** …  
**Milestone commit message(s):** …

Record significant decisions and review findings for the existing workflow and its extension (CT03). Consider interacting rules, integration with common controls and the maintainability of changes. Use the same entry format as M02; repeat as needed.

### Decision / review entry

**Requirement or issue:** …

**Decision and reasoning:** …

**Review and action:** …

**Evidence reference:** …

### CP02 — Implementation review

Review the common and assigned-module changes against your requirements and design. What did your review establish about the controls, business rules, code quality and preservation of existing behaviour? What findings have you addressed, and what remains to be corrected or verified? Refer to relevant entries, code or verification evidence.

**Judgement and next actions:** …

## M04 — Final verification and release readiness

*Formal coursework deadline: Sunday, 24 January 2027 (Week 14). Initial milestone commit message: `[M04-1] Final release readiness`.*

Complete this section after reviewing your final verification results and before submitting your assignment.

**Date completed:** …  
**Milestone commit message(s):** …

### Verification checkpoint

Review the final supplied-test results and your own verification cases. Explain what the evidence establishes, important gaps and any actions taken in response to findings. Refer to Sections B–D of the verification record instead of repeating test results.

**Evaluation:** …

### Defect escape and process improvement

Choose a real issue that was not detected at an earlier development stage, or a clearly labelled realistic potential issue. Explain:

- What the issue was (or could have been) and its security or business impact.
- At which earlier stage it could have been detected, and how.
- What practical improvement to your development or review process would help prevent a recurrence. Relate this to a relevant secure development practice from Topic 3.2.

**Analysis:** …

### CP03 — Release readiness

**Recommendation:** Ready / Conditional / Not ready

Explain why your recommendation follows from your implementation, review and verification evidence. Identify unresolved issues, limitations, risks and any conditions or actions required before release. A well-supported not-ready recommendation is appropriate when the evidence does not support release.

**Reasoning and evidence references:** …

## AI declaration

**Did you use AI assistance for this coursework?** Yes / No

If yes, identify the relevant tools, purposes and affected work. Explain how you evaluated suggestions, accepted, modified or rejected them, and verified the resulting work. Refer to relevant journal entries and verification cases; you do not need to repeat those entries.

If no, state that no AI assistance was used. Your journal entries should explain your own reasoning, reviews and verification decisions.

Follow any final institutional declaration instructions provided by your lecturer.

**Declaration:** …

## Example — using this journal (AMS, not ResourceHub)

This illustrative example shows the level of detail expected in a significant decision entry. It is not a required entry for your assignment.

- **Requirement or issue:** An attendance correction should be decided only once. A form displayed earlier may no longer reflect the current record state.
- **Decision and reasoning:** Review the current state at the point of the update, rather than treating the displayed form as proof that the operation is still valid. This addresses the risk of overwriting an earlier decision.
- **Review and action:** Examine how the decision operation checks the current record and handles a rejected update. Review whether the earlier decision remains intact after rejection.
- **Evidence reference:** Refer to the relevant decision function and the verification case covering a stale form (e.g. VC-01 in the AMS example in the verification template).

Use the example as a guide to the structure, not as a list of changes to make in ResourceHub.
