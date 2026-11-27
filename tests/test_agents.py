"""API backends tested with fake clients: no network, no keys, no cost."""
from types import SimpleNamespace

from beergame.agents import AnthropicAgent, OpenAIAgent
from beergame.budget import call_cost
from beergame.prompts import ORDER_SCHEMA

ANSWER = '{"retailer": 4, "wholesaler": 5, "distributor": 6, "factory": 7}'


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def model_dump(self, mode):
        return self.data


def fake_client(namespace, method, data, calls):
    def create(**kwargs):
        calls.append(kwargs)
        return FakeResponse(data)
    return SimpleNamespace(**{namespace: SimpleNamespace(**{method: create})})


def test_openai_request_and_usage():
    calls = []
    data = {"model": "gpt-x-2026", "status": "completed",
            "output": [{"type": "reasoning"}, {"type": "message", "content": [{"type": "output_text", "text": ANSWER}]}],
            "usage": {"input_tokens": 1000, "input_tokens_details": {"cached_tokens": 600},
                      "output_tokens": 300, "output_tokens_details": {"reasoning_tokens": 200}}}
    agent = OpenAIAgent(dict(model="gpt-x", max_output_tokens=500, options={"reasoning": {"effort": "low"}}),
                        client=fake_client("responses", "create", data, calls))
    reply = agent.reply("SYSTEM", [{"role": "user", "content": "hi"}], ORDER_SCHEMA, "orders")
    sent = calls[0]
    assert sent["instructions"] == "SYSTEM" and sent["store"] is False and sent["max_output_tokens"] == 500
    assert sent["reasoning"] == {"effort": "low"}
    assert sent["text"]["format"]["schema"] == ORDER_SCHEMA and sent["text"]["format"]["strict"] is True
    assert reply.text == ANSWER and reply.model == "gpt-x-2026"
    assert reply.usage["cached_input_tokens"] == 600 and reply.usage["reasoning_tokens"] == 200
    prices = dict(input=1.0, cached_input=0.1, output=10.0)
    assert abs(call_cost(reply.usage, prices) - (400 * 1 + 600 * 0.1 + 300 * 10) / 1e6) < 1e-12


def test_anthropic_request_and_usage():
    calls = []
    data = {"model": "claude-x", "stop_reason": "end_turn",
            "content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": ANSWER}],
            "usage": {"input_tokens": 100, "cache_read_input_tokens": 800, "cache_creation_input_tokens": 50,
                      "output_tokens": 300}}
    agent = AnthropicAgent(dict(model="claude-x", max_output_tokens=500,
                                options={"output_config": {"effort": "low"}}),
                           client=fake_client("messages", "create", data, calls))
    reply = agent.reply("SYSTEM", [{"role": "user", "content": "hi"}], ORDER_SCHEMA, "orders")
    sent = calls[0]
    assert sent["system"] == "SYSTEM" and sent["max_tokens"] == 500
    assert sent["output_config"] == {"effort": "low", "format": {"type": "json_schema", "schema": ORDER_SCHEMA}}
    assert reply.text == ANSWER
    assert reply.usage == dict(input_tokens=950, cached_input_tokens=800, cache_write_tokens=50,
                               output_tokens=300, reasoning_tokens=0)
    prices = dict(input=1.0, cached_input=0.1, output=10.0)
    expected = (100 * 1 + 800 * 0.1 + 50 * 1.25 + 300 * 10) / 1e6
    assert abs(call_cost(reply.usage, prices) - expected) < 1e-12
