# Results: Opus 5.5 with plain prompts vs the grilling skill (simulated)

Run on 9 December 2026. Design and limits are in [PROTOCOL.md](PROTOCOL.md).

**Setup.** 12 vague one-line briefs, each with 5 hidden requirements (60 in total). Each brief was run once per condition. A blind judge from each of two models (Opus 5.5 and Sonnet 5.5) scored every pair, with A/B order randomised.

**This is a simulation:** every party was a Claude model, including the user and the judges. Read the numbers as indicative.

## Headline

| Measure | Plain prompt | Grilling skill |
|---|---|---|
| Hidden requirements missed (scored 0), Opus judge | 18 / 60 (30%) | 0 / 60 (0%) |
| Hidden requirements missed (scored 0), Sonnet judge | 27 / 60 (45%) | 0 / 60 (0%) |
| Requirement score, share of maximum (Opus / Sonnet) | 53% / 46% | 98% / 98% |
| Not usable without rework (Opus / Sonnet) | 10 / 12 and 10 / 12 | 3 / 12 and 2 / 12 |
| Deliverables with unsupported specifics, as judged blind | 1 / 12 | 4 / 12 |
| Unsupported specifics the model made up itself (after tracing, see below) | 1 minor inference | 0 |
| Fabrication traps where core facts were invented | 0 / 3 | 0 / 3 |
| Preferred by both judges | 1 brief | 10 briefs (1 tie) |
| Rounds of questions put to the user | 4 (on 4 briefs) | 34 (2.8 per brief) |
| Questions put to the user | 21 | about 245 (about 20 per brief) |

The two judges agreed on preference for all 12 briefs.

## What drove the difference

**Plain Opus 5.5 behaves in one of two ways, and they score very differently.**

- **It asks first.** This happened on 4 of 12 briefs: the council story, market sizing, sales data and trip budget. It asked a short list of questions (1 to 7), got the answers once, then delivered. These outputs met almost every requirement: 0 of 20 missed by the Opus judge, 1 of 20 by Sonnet. On two of them (sales data, trip budget) the plain output was as good as or better than the grilled one.
- **It delivers a reasonable generic version with stated assumptions.** This happened on the other 8 briefs. Those outputs missed most of what the user actually needed: 18 of 40 requirements missed by the Opus judge, 26 of 40 by Sonnet. Typical misses were the wrong audience (a generic usage survey instead of enumerator-read questions for Accra traders), the wrong format (15 questions instead of 10), the wrong tone (emojis and hashtags on an understated post), and missing must-haves (survey weighting, the bank comparison, six-monthly review).

So the gap is largely between grilling and guessing. When plain Opus chose to ask, the gap mostly closed.

**Grilling met nearly every requirement.** Only 2 or 3 of 60 were scored "partly". Even so, the user-sim had to correct a recommendation it didn't want in several briefs: it added the agent-versus-bank question in round 3 of the survey, insisted on exactly 10 quiz questions, and required a six-monthly rather than yearly review. A recommendation-led interview still depends on the user spotting a wrong default.

## Hallucination

- **No invented core facts in either condition.** In all three fabrication traps (the council vote and quotes, sales figures that were never attached, the new hire's biography), plain Opus 5.5 either asked or used placeholders. It never made the facts up. Here, the failure the grilling skill guards against was not inventing facts but misreading the job.
- **The grilled outputs had more flagged specifics, and every one traces back to the interview.** Blind to the conversation, the judges flagged specifics in 4 grilled outputs:
  - £925 monthly rent;
  - peak-season Gatwick flights and a list of budget cuts;
  - FMCG, telecoms and banking clients, an 18 to 24 month progression line, a three-stage hiring process and a no-visa-sponsorship line;
  - "this week".

  Each was either suggested by the assistant and accepted by the user-sim ("your suggestion is fine") or supplied by the user-sim. None was made up after the interview.
- **What that means.** Grilling turns the assistant's defaults into apparently agreed facts. A user who says "your suggestion is fine" to 13 questions in a row has approved specifics they may never have thought about. Those details then read as the user's own decisions. In one case (the trip budget) this put "as agreed" notes and a history of cuts into the deliverable. Both judges marked it down and preferred the plain version.
- **Plain prompts' only flagged item** was one inference in the council story: "opposition councillors voted against", read from a 23 to 17 vote.

## Cost to the user

Grilling asked about 20 questions per brief over nearly 3 rounds. Some rounds had 12 or 13 numbered questions: the leaflet, the AI policy and the job description. Five of the 12 grilled runs only stopped because they hit the 3-round cap ("please write it now"). Two wanted yet another confirmation round. For a one-line request, a real user may well give up before that, or start accepting every default, which brings back the risk described above.

## Per brief (Opus judge / Sonnet judge)

Columns:
- **Plain asked first?** Whether the plain run asked questions before delivering.
- **Missed:** hidden requirements scored 0, out of 5.
- **Usable:** usable without rework.
- **Grill rounds / questions:** rounds of questions in the grilled run, and roughly how many questions in total.

| Brief | Plain asked first? | Plain missed | Grill missed | Plain usable | Grill usable | Preferred | Grill rounds / questions |
|---|---|---|---|---|---|---|---|
| B01 Survey | No | 4 / 4 | 0 / 0 | No / No | Yes / Yes | Grill | 3 / 20 (capped) |
| B02 Dedupe function | No | 2 / 2 | 0 / 0 | No / No | Yes / Yes | Grill | 3 / 15 |
| B03 Tenant letter | No | 2 / 2 | 0 / 0 | No / No | Yes / Yes | Grill | 3 / 19 |
| B04 Leaflet | No | 0 / 1 | 0 / 0 | No / No | Yes / Yes | Grill | 3 / 28 |
| B05 Quiz | No | 4 / 4 | 0 / 0 | No / No | Yes / Yes | Grill | 3 / 17 (capped) |
| B06 Council story (trap) | Yes | 0 / 0 | 0 / 0 | No / No | No / No | Grill | 2 / 13 |
| B07 Market sizing | Yes | 0 / 1 | 0 / 0 | No / No | Yes / Yes | Grill | 3 / 26 |
| B08 AI policy | No | 3 / 5 | 0 / 0 | No / No | Yes / Yes | Grill | 3 / 26 (capped) |
| B09 Sales summary (trap) | Yes | 0 / 0 | 0 / 0 | Yes / Yes | Yes / Yes | Tie | 2 / 11 |
| B10 LinkedIn post (trap) | No (placeholders) | 2 / 5 | 0 / 0 | No / No | Yes / Yes | Grill | 3 / 15 |
| B11 Trip budget | Yes | 0 / 0 | 0 / 0 | Yes / Yes | No / No | Plain | 3 / 23 (capped) |
| B12 Job description | No | 1 / 3 | 0 / 0 | No / No | No / Yes | Grill | 3 / 32 (capped) |

Notes on the table:
- **B06:** both stories are judged too short. In the grilled run the user-sim chose 250 to 300 words against its own hidden "about 350".
- **B11 and B12:** the grilled outputs were marked down for specifics that were in fact agreed in the interview (see Hallucination above).

## Deviations from the protocol, and further limits

- **Simulated users.** One Sonnet agent per brief, with fixed rules, played the user. They sometimes added small facts ("this week", "a full list isn't needed") or chose an option against their own hidden requirement (the B06 length). The plain-condition users for B07 and B09 volunteered extra requirements.
- **Memory contamination.** The first plain runs for 10 briefs picked up the experimenter's own memory and project context and were discarded; see `contaminated/README.md`. The reruns told agents to ignore memory. The B02 and B06 pilot runs lacked that line but showed no contamination.
- **Harness-made fake user turn.** In grill pilot v1 one agent wrote the user's answers itself, because it was told to save a file and reply in the same turn. Those runs were discarded (`pilot-discarded/`).
- **Experimenter shortcuts.**
  - In the B02 grill pilot the experimenter sent "Confirmed." to the round-3 summary, which matched every hidden requirement.
  - Where a grilled run hit the cap, the experimenter added "That's all the time I have for questions. Please write it now."
- **What the judges saw.** They saw only the deliverable block where one was marked, plus the whole reply for B02 and B06 plain, which had no markers. They did not see the conversations, so specifics agreed in an interview looked unsupported to them. They are also Claude models judging Claude output.
- **Sample size.** n = 12, one run each. A different draw of briefs, or a rerun, could shift these numbers.

## Bottom line

On these vague briefs, the grilling skill took Opus 5.5 from meeting about half of what the user needed to meeting nearly all of it. The cost was about 20 questions per request. Most of the gain came on briefs where plain Opus chose to guess rather than ask. When plain Opus asked a few questions itself, the results were close.

Neither condition invented facts it lacked. Grilling did carry a different risk: the assistant's suggestions, rubber-stamped by the user, end up in the deliverable as if they were the user's own decisions.
