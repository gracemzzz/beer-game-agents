"""Model backends. Each one turns (system prompt, conversation, JSON schema) into a Reply.

- MockAgent      offline, free, deterministic. SYNTHETIC: for testing the pipeline only.
- OpenAIAgent    OpenAI Responses API     (needs OPENAI_API_KEY)
- AnthropicAgent Anthropic Messages API   (needs ANTHROPIC_API_KEY)

API keys are read from environment variables by the official SDKs. Never put
keys in config files, code, notebooks or logs.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field


@dataclass
class Reply:
    text: str                      # the model's visible answer
    usage: dict                    # token counts, see empty_usage()
    model: str                     # model name reported by the provider
    stop_reason: str               # e.g. "completed", "end_turn", "max_tokens", "refusal"
    raw: dict = field(default_factory=dict)  # full provider response, saved for audit


def empty_usage() -> dict:
    return dict(input_tokens=0, cached_input_tokens=0, cache_write_tokens=0,
                output_tokens=0, reasoning_tokens=0)


def make_agent(agent_config: dict, live: bool):
    """live=False always gives the mock agent, whatever the config says."""
    if not live:
        return MockAgent()
    provider = agent_config["provider"]
    if provider == "openai":
        return OpenAIAgent(agent_config)
    if provider == "anthropic":
        return AnthropicAgent(agent_config)
    raise ValueError("agent.provider must be 'openai' or 'anthropic'")


class MockAgent:
    """Deterministic stand-in so everything runs without keys or money.

    Uses the same simple stock-adjustment rule in every condition, so mock results
    must show zero treatment differences. Its numbers are never research data.
    """
    provider = "mock"
    model = "mock-rule-v1"

    def reply(self, system: str, messages: list, schema: dict, schema_name: str) -> Reply:
        display = json.loads(messages[-1]["content"])
        if "customer_orders" in display:  # one participant's screen (participant mode)
            net = display["inventory"] - display["backorders"]
            answer = {"order": max(0, round(display["customer_orders"] + 0.3 * (12 - net)))}
        elif "roles" in display:
            answer = {}
            for s in display["roles"]:
                net = s["inventory"] - s["backlog"]
                q = s["demand"] + 0.3 * (12 - net) + 0.1 * (3 * s["demand"] - s["supply_line"])
                answer[s["role"]] = max(0, round(q))
        else:  # quiz
            answer = {q["question_id"]: sorted(q["choices"])[0] for q in display["questions"]}
            for key in ("fictional_student_seconds", "seconds_per_decision"):
                if key in schema["properties"]:
                    answer[key] = 0
        return Reply(text=json.dumps(answer), usage=empty_usage(), model=self.model,
                     stop_reason="mock")


class OpenAIAgent:
    provider = "openai"

    def __init__(self, cfg: dict, client=None):
        self.model = cfg["model"]
        self.max_output_tokens = cfg["max_output_tokens"]
        self.options = dict(cfg.get("options") or {})
        if client is None:
            import openai  # imported here so offline use needs no SDK
            client = openai.OpenAI(max_retries=5)
        self.client = client

    def reply(self, system: str, messages: list, schema: dict, schema_name: str) -> Reply:
        options = dict(self.options)
        text_options = dict(options.pop("text", {}))
        text_options["format"] = {"type": "json_schema", "name": schema_name,
                                  "strict": True, "schema": schema}
        response = self.client.responses.create(
            model=self.model, instructions=system, input=messages,
            max_output_tokens=self.max_output_tokens, store=False,
            text=text_options, **options)
        raw = response.model_dump(mode="json")
        text = "".join(part.get("text", "") for item in raw.get("output") or []
                       if item.get("type") == "message"
                       for part in item.get("content") or [] if part.get("type") == "output_text")
        u = raw.get("usage") or {}
        usage = empty_usage()
        usage.update(input_tokens=u.get("input_tokens", 0),
                     cached_input_tokens=(u.get("input_tokens_details") or {}).get("cached_tokens", 0),
                     output_tokens=u.get("output_tokens", 0),
                     reasoning_tokens=(u.get("output_tokens_details") or {}).get("reasoning_tokens", 0))
        stop = raw.get("status") or ""
        if (raw.get("incomplete_details") or {}).get("reason"):
            stop += ":" + raw["incomplete_details"]["reason"]
        return Reply(text=text, usage=usage, model=raw.get("model", self.model),
                     stop_reason=stop, raw=raw)


class AnthropicAgent:
    provider = "anthropic"

    def __init__(self, cfg: dict, client=None):
        self.model = cfg["model"]
        self.max_output_tokens = cfg["max_output_tokens"]
        self.options = dict(cfg.get("options") or {})
        if client is None:
            import anthropic  # imported here so offline use needs no SDK
            client = anthropic.Anthropic(max_retries=5)
        self.client = client

    def reply(self, system: str, messages: list, schema: dict, schema_name: str) -> Reply:
        options = dict(self.options)
        output_config = dict(options.pop("output_config", {}))
        output_config["format"] = {"type": "json_schema", "schema": schema}
        response = self.client.messages.create(
            model=self.model, system=system, messages=messages,
            max_tokens=self.max_output_tokens, output_config=output_config, **options)
        raw = response.model_dump(mode="json")
        text = "".join(block.get("text", "") for block in raw.get("content") or []
                       if block.get("type") == "text")
        u = raw.get("usage") or {}
        usage = empty_usage()
        # Anthropic reports uncached input separately from cache reads and cache writes.
        usage.update(input_tokens=(u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0)
                     + (u.get("cache_creation_input_tokens") or 0),
                     cached_input_tokens=u.get("cache_read_input_tokens") or 0,
                     cache_write_tokens=u.get("cache_creation_input_tokens") or 0,
                     output_tokens=u.get("output_tokens") or 0)
        return Reply(text=text, usage=usage, model=raw.get("model", self.model),
                     stop_reason=raw.get("stop_reason") or "", raw=raw)
