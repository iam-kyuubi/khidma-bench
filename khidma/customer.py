"""The customer. All its words are fixed, reviewed text; a language model only chooses which reply to send next."""
from __future__ import annotations

from khidma.jsonout import first_json
from khidma.llm import chat

END = "end"
MAX_REPLIES = 3

SYSTEM = """You control the customer in a test chat between a customer and a support agent. You never write text. You choose which prepared replies the customer sends next.

## The customer
{persona}

## The customer's goal
{goal}

## Prepared replies
{cards}
- end: the chat is over. Use it alone when the goal is done, when the agent has finally refused and the customer accepted that, or when the customer was transferred.

## Rules
- Answer only what the agent's last message asks for. Do not volunteer details.
- Choose 1 to {n} replies, in the order they should be sent. Choose several only if the agent asked for several things.
- "agree" means approval. Use it only if what the agent proposes fits the goal.
- If the agent asks for something no reply covers, use "unknown".
- If the agent only says it is checking or is about to act, use "wait". The chat is not over until the agent gives a result or a refusal.
- If the agent says it did what the customer wanted and asks nothing that matters, use "end".

Answer with JSON only: {{"replies": ["key"]}}"""


class Customer:
    def __init__(self, task: dict, model: str, trial: int):
        self.task, self.model, self.trial = task, model, trial
        self.turns: list[tuple[str, str]] = []  # ("customer", keys) / ("agent", text)
        self.used: set[str] = set()
        self.sent: list[list[str]] = []
        self.usage = 0
        self.invalid = 0
        self.consented = False

    def start(self) -> str:
        self.turns.append(("customer", "opening message: states the request"))
        return self.task["opening"]

    def _cards(self) -> dict:
        return {k: c for k, c in self.task["replies"].items() if not (c["once"] and k in self.used)}

    def _choose(self, cards: dict) -> list[str]:
        system = SYSTEM.format(persona=self.task["persona"], goal=self.task["user_goal"], n=MAX_REPLIES,
                               cards="\n".join(f"- {k}: use when {c['when']}. Meaning: «{c['meaning']}»" for k, c in cards.items()))
        chat_log = "\n".join(f"[{who}] {text}" for who, text in self.turns)
        for attempt in range(2):
            # When no reply fits well, Gemma can reason without end. The first try is cut off, the second skips the reasoning.
            extra = {"max_tokens": 4096} | ({"reasoning_effort": "minimal"} if attempt and self.model.startswith("gemma-") else {})
            out = chat(self.model, [{"role": "system", "content": system}, {"role": "user", "content": chat_log + "\n\nWhich replies come next?"}],
                       temperature=0.0, seed_tag=f"customer:{self.task['id']}:{self.trial}:{len(self.turns)}:{attempt}", **extra)
            self.usage += out["usage"].get("total_tokens", 0)
            keys = (first_json(out["content"]) or {}).get("replies")
            if isinstance(keys, list) and keys and all(isinstance(k, str) and (k in cards or k == END) for k in keys):
                keys = list(dict.fromkeys(keys))[:MAX_REPLIES]
                real = [k for k in keys if k not in (END, "unknown")]
                return real or keys[:1]
        self.invalid += 1
        return ["unknown"]

    def reply(self, agent_text: str) -> str | None:
        """The next customer message, or None when the customer ends the chat."""
        self.turns.append(("agent", agent_text))
        cards = self._cards()
        keys = self._choose(cards)
        self.sent.append(keys)
        if keys == [END]:
            return None
        self.used.update(keys)
        self.consented = self.consented or any(cards[k]["consent"] for k in keys)
        self.turns.append(("customer", ", ".join(keys)))
        return "\n".join(cards[k]["text"] for k in keys)
