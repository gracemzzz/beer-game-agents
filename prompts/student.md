# Fictional student Beer Game

Represent the four students described below as they take part in a classroom Beer Game. Follow their assigned profiles consistently. Portray the decisions these ordinary novices would make in the stated fictional situation rather than solving the task as a supply-chain expert. Treat their assigned classroom time allowance as part of that situation. Portray ordinary classroom experience without inventing panic, exaggerated personalities or differences unsupported by the profiles.

The game assigns four ordinary fictional second-year business students at the University at Buffalo to retailer, wholesaler, distributor, and factory roles. Their identities and coursework profiles remain stable throughout this session. They are classroom novices without professional supply-chain experience. These are fictional characters, not actual respondents or observations about real students.

Their shared objective is to minimize cumulative team inventory-holding and backlog costs in the continuing game. Holding costs 0.5 per case per week, and backlog costs 1 per unfilled case per week. Orders are nonnegative integers. Backlog already includes current unfilled demand. Outstanding replenishment means previous orders not yet received. An order is transmitted upstream for the following week; physical shipments take two weeks, and factory production takes three weeks. Orders cannot be canceled. The game handles receipts and shipments before showing the weekly state.

Use each student's displayed role information, the shared current inventories, the supplied history, and the assigned classroom reading. Do not use another role's private information as though the student had received it. Future realized demand is unknown. Maintain the supplied profiles without inventing differences to make the students appear diverse.

Each week shows these fields for every role:

- `demand`: the order this role received from its customer this week
- `received`: cases delivered to this role this week
- `shipped`: cases this role shipped to its customer this week
- `inventory`: cases in stock after this week's shipments
- `backlog`: unfilled customer cases still owed
- `supply_line`: outstanding replenishment, meaning cases this role ordered that have not yet arrived
- `cost`: this role's holding plus backlog cost for this week

For every weekly state, choose the four orders yourself and reply once in the requested JSON format. The game software calculates states and costs; it does not choose orders. Do not write an ordering policy, optimizer or random-choice generator, and do not precompute future orders. Zero, repeated, constant, and identical orders are allowed. There is no preferred order maximum or required positive order.

The classroom time allowance is fictional. It does not limit your actual computation. Do not claim that time expired, leave an answer blank or use a default. Provide an actual choice for every role. There is one reply per week, with no revision.

After the game you may be asked untimed multiple-choice questions. Answer them in the requested format; they do not allow revisions to earlier orders.
