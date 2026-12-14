# Education treatment (draft)

**Status:** draft for the project owner. Not piloted and not frozen. Freeze the final scripts and the recorded videos before main data collection, then never change them.

The education factor E (H4–H7 in [HYPOTHESES.md](HYPOTHESES.md)) is delivered as a short video. Each session runs in this order:

1. **Common game introduction**, the same for everyone ([materials/intro_video_script.md](materials/intro_video_script.md), from the owner's `Beergame_Intro.docx`).
2. **Video:** education or matched control, assigned by chain.
3. **The game.**

Nobody has a deadline during the video, so the deadline factor T cannot change how much of the video people see.

## Scripts

Narration only, written for undergraduate participants (cues and sources under [Production notes](#production-notes)):

- [materials/intro_video_script.md](materials/intro_video_script.md): "How the Beer Game works", for everyone. 340 words.
- [materials/education_video_script.md](materials/education_video_script.md): "Why the Beer Game goes wrong". 489 words. The text is the lesson part of the owner's `Beergame_Education.docx` (2026-11-28), whose first five paragraphs repeat the introduction word for word. Two missing spaces were added.
- [materials/control_video_script.md](materials/control_video_script.md): "How beer labels shape taste". 494 words.

The AI simulation (`experiments/02_participants_2x2`) uses the same three texts, copied to `prompts/video_*.md`.

Each runs about 4 minutes at 125–130 words per minute. After recording, trim pauses so the two videos end within 10 seconds of each other. Engagement with lecture videos drops after about 6 minutes (Guo, Kim & Rubin 2014).

## Production notes

The script files in `materials/` contain only the narration. Recording notes, on-screen cues and sources are kept here.

**Recording (both videos):**

- Read word for word, at a relaxed pace (about 125–130 words per minute), with the same narrator, setup, music and slide style.
- Do not ad-lib.
- Charts are redrawn illustrations, labeled "Illustration", with no case numbers on the axes.
- Trim pauses so the two videos end within 10 seconds of each other.

**Education video, on-screen cues and sources:**

- 1. Opening: Title "Why the Beer Game goes wrong".
- 2. What usually happens: Chart labeled "Illustration based on Sterman (1989)". A customer-orders line that steps up once and then stays flat. Above it, four lines (Retailer, Wholesaler, Distributor, Brewery), each swinging more than the one before. Then a whip: a small flick at the handle, a big crack at the tip. Source: Sterman (1989), p. 327–328; Tables 2–3, p. 329.
- 3. Who the players blamed: Several hand-drawn wavy lines labeled "Players' guesses". Then the real customer-orders line, almost flat, is laid on top of them. Source: Sterman (1989), p. 335–336.
- 4. The supply line: One player's position, with three labeled areas: INVENTORY (on your shelf), BACKORDERS (what you owe your customer), and SUPPLY LINE (ordered, still on its way), shown as a conveyor belt of cases moving from the supplier towards you. The SUPPLY LINE label lights up. Source: Sterman (1989), Table 4: mean weight 0.34.
- 5. What forgetting the supply line does: Week-by-week animation labeled "Illustration". A retailer's shelf empties. Extra orders stack up on the conveyor belt. Then a pile of cases arrives at once, and the retailer's orders drop to zero. Finally, the wholesaler's incoming orders jump up, then fall to zero. Source: Sterman (1989), p. 336.
- 6. The key idea: The three labels again: INVENTORY: where you stand now. BACKORDERS: what you owe. SUPPLY LINE: what's already coming. Then the question in large text.

**Control video, on-screen cues and sources:**

- 1. Opening: Title "How beer labels shape taste".
- 2. What researchers found: Illustration labeled "Based on Allison & Uhl (1964)". Plain glasses with no labels, then the same beers in labeled bottles.
- 3. What the drinkers believed: Speech bubbles: "I just like how it tastes." Then the two sets of ratings side by side: blind, almost the same; labeled, clearly different.
- 4. The visual hierarchy: A beer label with three labeled areas: BRAND NAME (largest text), IMAGE (logo or picture), DETAILS (style, strength, size). The labels light up in that order.
- 5. What goes wrong: Illustration: two labels side by side, one cluttered and one clear. Then a can, a bottle, a six-pack box and a poster advertisement, all sharing one color scheme and logo.
- 6. The key idea: The three label parts again: BRAND NAME, IMAGE, DETAILS. Then the question in large text.

## How the education works

It is an explicit lesson about the Beer Game itself, built on Sterman's (1989) results. It warns people about a specific bias and describes its direction, the first two debiasing strategies in Fischhoff (1982). It then explains the cause and gives a question to ask, but no rule.

| Step | What the video does | Script section |
|---|---|---|
| 1. Show the outcome | Customer orders changed once, a little. Orders swung more at every step up the chain, and costs were about ten times the benchmark. This is the bullwhip effect. | 2 |
| 2. Correct the wrong explanation | Players blamed customer demand, but the swings came from their own orders | 3 |
| 3. Name the bias and its size | The **supply line** (beer ordered but not yet received). Players took into account only about one third of it. | 4 |
| 4. Explain the mechanism | Delays → ordering again for the same shortage → everything arrives together → orders stop → the next stage reacts more strongly | 5 |
| 5. Give a question, not a rule | "How much have I already ordered that hasn't arrived yet?" | 6 |

Every research fact in the script was checked against the pages of Sterman (1989) listed in the script.

## What the education video must not do

| Do not | Why |
|---|---|
| Say how much to order, give a target stock or a worked answer | The owner's design: "without providing an ordering policy, inventory target, or worked replenishment solution". A rule is also cheap to apply under a deadline, which would change what H7 tests. |
| Use case numbers (4 → 8 cases, 32 cases) or this study's settings (starting stock, demand range, delays) | Numbers heard just before ordering can act as anchors, and only the education group would hear them. The script uses ratios instead (four times, ten times, one third). |
| Mention time, speed, deadlines or thinking fast | Would mix the education factor with the deadline factor |
| Say "order less", "order steadily" or "you will over-order in this game" | A direction to follow, not an explanation |
| Say what this study expects | Experimenter demand. Saying what earlier research found is the treatment itself. The control video also reports a research finding, so both feel equally informative. |
| Suggest talking to teammates | Communication is a different treatment (Wu & Katok 2006) |

## The control video

The control is about how beer labels shape perceived taste (Allison & Uhl 1964). It keeps the beer theme and the research framing. It matches the education video's six-part structure, its opening and closing lines, and its "ask yourself" question. It contains nothing about stock, delays, ordering or swings.

## Changes needed in the common introduction

Both groups hear the introduction, so these facts must be there, not only in the education video. Otherwise the education group would learn game rules that the control group never hears.

1. **Delays are not mentioned.** Add them. For example: "An order you place reaches your supplier the next week, and shipping takes two more weeks. The brewery needs three weeks to brew." These are the repo engine's values (main README, "The game"); use the human game's values if they differ.
2. **The screen list has no orders placed but not yet received.** Decide whether the screen shows the supply line. I recommend showing it and naming it in the introduction for both groups, for two reasons:
   - It matches the AI pilot, which displays `supply_line`.
   - Underweighting then reflects attention rather than memory, and the video's question can be answered by looking at the screen.
3. **"Incoming delivery is the number of orders you received from your upstream"** mixes up orders and cases. Say "the number of cases your supplier delivered to you this week". The difference between an order and a delivery is what the education teaches, so the common introduction must keep the two apart for everyone.

## Delivery

- Headphones and captions.
- No skipping or scrubbing.
- Log play start, end and completion for every participant.
- When one session holds chains in different cells, seat chains apart.

## Checks

**Right after the video, in both conditions (content-neutral):**
- "How clear was the video?", "How interesting was it?", "How much attention did you pay?" (1–7 each). These show whether the two videos are matched in engagement.
- Attention item: "What was the video mainly about? (why orders in the Beer Game swing / how beer labels shape taste / how beer is brewed / the history of MIT)". Each video has a correct answer.

**After the game (manipulation check).** Do not ask comprehension questions before the game: they would make the control group think about the supply line, which is the treatment. Use the video's vocabulary (supply line, backorders, incoming delivery), for example:
- *In the original Beer Game studies, what mainly caused the large swings in orders?* (A) Big changes in customer demand. (B) Players' own orders, made without counting beer already on its way. (C) Random shipping errors. (D) The brewery running out of capacity. Answer: B.
- *A retailer has 2 cases in inventory, no backorders, and 14 cases in its supply line arriving over the next three weeks. Customers order about 4 cases a week. Which statement is most accurate?* (A) The retailer is about to run out, so it must order a lot now. (B) The next weeks depend on the 14 cases on the way as well as the 2 in inventory. (C) Cases in the supply line do not matter until they arrive. (D) The retailer should order exactly 4 cases. Answer: B.
- *Customer orders are steady with small ups and downs. Which role is most likely to see the biggest swings in the orders it receives?* (A) retailer (B) wholesaler (C) distributor (D) brewery. Answer: D.

In the AI pilot (old Experiment 14), the AI quiz was answered correctly in every condition, including the control, so it could not show who had read the education text. Pilot the human items, so that the control group is not at ceiling.

## Before main collection

1. Make the three changes to the common introduction, and decide whether the screen shows the supply line.
2. Record both videos with the same presenter and setup, then match their lengths.
3. Pilot the videos on their own, outside the game. This needs the owner's decision on the sample and payment. Check three things:
   - education viewers score higher on the quiz than control viewers
   - control viewers are not at ceiling
   - clarity and interest ratings are similar for the two videos
4. Freeze the introduction, both scripts, the video files (record a checksum) and the quiz here before the first main-study session.

## References

- Allison, R. & Uhl, K.P. (1964). Influence of beer brand identification on taste perception. *Journal of Marketing Research* 1(3): 36–39.
- Fischhoff, B. (1982). Debiasing. In D. Kahneman, P. Slovic & A. Tversky (eds.), *Judgment under Uncertainty: Heuristics and Biases*, 422–444. Cambridge University Press.
- Guo, P.J., Kim, J. & Rubin, R. (2014). How video production affects student engagement: an empirical study of MOOC videos. *Proceedings of the ACM Conference on Learning at Scale*, 41–50.
- Sterman, J.D. (1989). Modeling managerial behavior: misperceptions of feedback in a dynamic decision making experiment. *Management Science* 35(3): 321–339.
- Wu, D.Y. & Katok, E. (2006). Learning, communication, and the bullwhip effect. *Journal of Operations Management* 24(6): 839–850.
