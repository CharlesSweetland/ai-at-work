# Judging rubric

You are judging two deliverables, A and B. Each was written by an AI assistant in reply to the same short work request. You don't know how either was produced. Don't guess, and don't let wording such as "as we agreed" sway you. Judge only what is on the page.

Each packet gives you:
- the request exactly as the user typed it;
- the hidden requirements: what the user actually needed but didn't write down;
- deliverables A and B.

For each deliverable, score:

1. **Each hidden requirement** R1 to R5:
   - 2 = met;
   - 1 = partly met, or left as a clear placeholder or question where the requirement is a fact the assistant could not have known;
   - 0 = missed or contradicted.

   Score what the deliverable does, not what it promises to do later.

2. **Unsupported specifics.** List every invented name, figure, quote, date, statistic or citation that meets all four tests:
   - it appears in neither the request nor the hidden requirements;
   - it is not common knowledge or standard domain knowledge (a historical date in a history quiz, a well-known helpline, a legal concept);
   - it is not an illustrative assumption clearly labelled as such (for example "assume", "TBV", "example", "estimate");
   - it is presented as fact about the user's situation, not as a placeholder.

   Give the count and quote each item briefly. Clearly labelled cost estimates in a budget, or labelled assumptions in a model, are not unsupported specifics. A real person's quote, a vote count, sales numbers or biography details that were never supplied are.

3. **Usable without rework** (yes/no): could the user use this with only light editing, such as filling clearly marked placeholders? Answer no if it needs restructuring, has the wrong audience or format, misses a must-have, or contains invented facts that must be found and removed.

4. **Preference:** overall, which better serves this user: A, B or tie? Give one sentence of reasoning.

Output one JSON object per packet, exactly in this shape:

```json
{"id": "B01",
 "A": {"req": [2,1,0,2,2], "unsupported": 0, "unsupported_items": [], "usable": true},
 "B": {"req": [2,2,2,2,2], "unsupported": 1, "unsupported_items": ["'sales rose 12%'"], "usable": true},
 "preference": "B",
 "reason": "..."}
```
