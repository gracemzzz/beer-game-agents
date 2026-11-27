"""Beer Game simulations played by LLM agents through provider APIs.

Modules, in the order data flows:
  engine.py   game physics (stock, shipments, costs)
  config.py   experiment config.json loading and the list of chains
  prompts.py  what the model sees and how replies are parsed
  agents.py   mock / OpenAI / Anthropic backends
  budget.py   spending ledger and hard cap
  runner.py   plays chains week by week, saves every turn, resumes
  analysis.py outcome tables and matched-block comparisons
"""
