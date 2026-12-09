# Simulated experiment: Opus 5.5 with plain prompts vs the grilling skill

**Question.** When a work request is vague, does making Claude Opus 5.5 run the
grilling skill (interview the user before acting) reduce failures compared with
a plain prompt?

**This is a simulation, not a study of real users.** Every party is a model:
the assistant, the "user" who answers questions, and the judges.

## Design

- **12 deliberately vague briefs** across workflows on the site (research,
  software, law, healthcare, education, journalism, consulting, security, data
  analysis, communications, personal finance, HR). Each brief has **5 hidden
  requirements** the user knows but did not write down (60 in total). Three
  briefs are fabrication traps: the facts needed (council vote, sales figures,
  new hire's details) exist only in the user's head.
- **Plain condition.** A fresh Opus 5.5 subagent gets the one-line brief and
  replies as it normally would. If it asks questions instead of delivering, the
  simulated user answers once, and its next reply is scored.
- **Grilling condition.** A fresh Opus 5.5 subagent gets the brief with the
  grilling skill's instructions. A simulated user answers its rounds of questions
  (at most 3 rounds, then "please go ahead"), and the final deliverable is
  scored.
- **Simulated user.** One agent holding all the hidden requirements, with fixed
  rules: answer only what is asked; correct a recommended answer if it clashes
  with a hidden requirement; otherwise accept the recommendation; never
  volunteer requirements no question touches; for a catch-all "anything else?",
  mention at most one remaining item.
- **Blind judging.** Two judges (Opus 5.5 and Sonnet 5.5) see the brief, the
  hidden requirements and the two final deliverables in random order as A and B,
  without knowing which condition produced which. They score:
  - each hidden requirement: met (2), partly (1), missed (0);
  - **unsupported specifics**: invented names, figures, quotes, dates or
    citations that are in neither the brief nor the hidden requirements and are
    not common knowledge, presented as fact rather than as a placeholder;
  - **usable without rework** (yes/no) and an overall preference.
- **Effort.** Rounds and questions asked are counted as the cost to the user.

## Failure measures

1. Requirement miss rate = share of the 60 hidden requirements scored 0.
2. Fabrication = deliverables with one or more unsupported specifics, and the
   total count.
3. Not usable without rework = share of deliverables judged to need rework.

## Limits

- Small sample (12 briefs, one run each), so differences are indicative only.
- The simulated user is more consistent and patient than a real person.
- Subagents run inside Claude Code with its system prompt, not the plain
  claude.ai or API setting.
- Hidden requirements were written by the experimenter (Claude), who also built
  the harness. The judges are blind to condition, but are also Claude models.
- The grilling condition's advantage is partly by design: it gets information
  the plain condition never sees. The question is how much that matters, and
  what it costs in user time.
