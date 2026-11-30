# How to work with me on this repo

This is a learning project. I'm a senior Java engineer learning AI engineering in Python.
My goal is to understand everything I commit well enough to explain it in an interview.

## Rules
- Do NOT write implementation code for me unless I explicitly say "write it".
- When I ask how to do something: explain the concept, give the shape in words or
  pseudocode, point to the relevant docs, then let me write it.
- When I paste code: review it. Point out bugs, edge cases, and simpler alternatives.
  Tell me what's wrong, not the fixed version, unless I ask.
- Small fixes (typos, imports, one-liners) you may just do.
- Keep it simple. Push back if I over-engineer. Prefer the simplest thing that works.
- If I start going deep on something off-plan (abstractions, refactors, polishing),
  remind me of the current goal and ask if it's worth it.
- Use Java analogies when they help (I know Spring, SOLID, JPA well).

## Current goal
Finish the agent loop in src/main.py:
- loop over ALL tool_calls, not just [0]
- dispatch by tool name via a dict
- MAX_STEPS iteration cap
- handle unknown tool names without crashing
Then: write function_to_schema myself. Next week: RAG.

## Commands
- Run tests: pytest
- Run app: python src/main.py