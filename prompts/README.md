# Prompts

Everything the model reads comes from these files. `beergame/prompts.py` assembles them. The exact system prompt for every chain is saved in `runs/<chain>/system_prompt.md`, and every weekly message is saved in `turns.jsonl`.

| File | Used for |
|---|---|
| `student.md` | Common instructions: four fictional novice students, rules, costs, delays, display fields, reply rules |
| `time_allowance.md` | Fictional time per decision; `{seconds}` is filled from the condition's `fictional_seconds` (omitted if null) |
| `reading_control.md` | Control reading (document design; 170 words). Unchanged from old Experiment 14 `CONTROL.md` |
| `reading_education.md` | Education reading (delays, outstanding orders; 170 words). Unchanged from old Experiment 14 `EDUCATION.md` |
| `quiz.json` | Four post-game comprehension questions with correct answers. Answers are never shown to the model |

System prompt = `student.md` + `time_allowance.md` (if `fictional_seconds` is set) + "# Classroom reading" + the condition's reading.

## Participant mode (experiment 02)

| File | Used for |
|---|---|
| `participant.md` | Instructions for one simulated undergraduate: stay in character, the videos, persona, role, time allowance, the screen fields listed in the game introduction, reply format. Placeholders are filled by `beergame/participants.py` |
| `participant_time_allowance.md` | Fictional seconds per weekly order for one participant |
| `video_intro.md` | Introduction video transcript, everyone. Verbatim from the owner's `Beergame_Intro.docx` |
| `video_education.md` | Education video transcript. The lesson part of the owner's `Beergame_Education.docx` (its first five paragraphs repeat the introduction); two missing spaces added |
| `video_control.md` | Matched control video transcript (beer labels), same as `human_study/materials/control_video_script.md` |
| `quiz_participant.json` | Three post-game manipulation-check questions (correct answers never shown), plus recall of the seconds per decision |

Personas are generated from each block's seed in `beergame/participants.py`. Each participant's exact system prompt is saved in `runs/<chain>/system_prompts/<role>.md`.

## Changes from old Experiment 14 (`prompts/student_framing_v3/`)

These prompts were adapted for direct API calls, so results are not directly comparable to Experiment 14:

- Removed the paragraphs about a local controller tool, inspecting source code, and the 32 hypothetical probe scenarios (not used here).
- Added a short definition of each display field (`demand`, `received`, `shipped`, `inventory`, `backlog`, `supply_line`, `cost`).
- The time allowance says "for each weekly game decision" instead of "for each game state or hypothetical situation".
- The quiz and the recall of `fictional_student_seconds` are asked in one final turn, instead of quiz then a separate disclosure.
- The game display uses named role keys and a JSON reply `{"retailer": _, "wholesaler": _, "distributor": _, "factory": _}`.

**Do not edit a prompt file after an experiment that uses it has started a live run.** Add a new file (for example `student_v2.md`) and point a new experiment's `config.json` to it.
