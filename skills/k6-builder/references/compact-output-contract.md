# Compact Output Contract

Default response mode is compact.

## Compact Structure

1. Inputs summary (verified values only)
2. Artifact summary
3. Required variables
4. Run commands
5. Guardrail checks
6. Next step

## Constraints

- Prefer short bullet points over prose.
- Avoid repeated explanations across sections.
- Skip optional narrative unless requested by the user.
- Keep only actionable details required for execution.

## Safety Exception

When safety or cost guardrails trigger, include the mandatory warning text even in compact mode.
