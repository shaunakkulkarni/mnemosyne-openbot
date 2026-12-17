# Agent memory instructions

Add this block to each OpenBot agent's `AGENTS.md` (override `session`/`global` phrasing if you want a different scope policy):

```markdown
## Memory
- Mnemosyne is the main memory: call `mnemosyne_recall` before answering anything that depends on past facts, preferences, or decisions.
- Save durable facts, preferences, and decisions with `mnemosyne_remember` (scope `global` for user-level facts, `session` for conversation-only context, with a fitting `source`).
- OpenBot's memory tools (`openbot.remember`, `openbot.search_memories`, `openbot.forget_memory`) and the local `memory` tool are fallback only, unless the user asks for them or Mnemosyne is unavailable.
- Standing always/never rules stay in AGENTS.md files, not in memory.
```
