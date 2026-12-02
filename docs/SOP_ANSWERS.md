# SOP answers: what good looks like, and what was tuned

The assistant's answer is the part a judge reads. These rules are now enforced in the prompt and
verified by `scripts/eval_answers.py`.

## The answer contract

1. **Numbered points, one action or fact per line.** No paragraphs, no preamble, no closing summary.
2. **Every step, not the first one.** If the SOP gives four actions for the situation, the answer has
   four points, in SOP order, with the template, form, code and deadline that belong to each.
3. **The right row of a threshold table.** "Who approves a refund above ₹10,000?" must answer
   Operations Manager, not the ₹2,001–10,000 row.
4. **Exact wording for codes, amounts, forms, roles and times** — MSG-04, DP-07, ₹1,00,000, 6:00 PM IST.
5. **Sources** are the excerpt numbers actually used; the UI shows the document and section.
6. **`found=false`** when the excerpts do not answer it, which sends the question to the lead instead
   of guessing.

## Measured

`python scripts/eval_sop.py` (the shipped score) and `python scripts/eval_answers.py` (answer text
only), both against the seeded SOPs, model warm:

| | before | after |
|---|---|---|
| Shipped eval, `qwen2.5:3b` | 4/5 answerable | **5/5** |
| Shipped eval, `qwen3.5:4b` | 5/5 | 5/5 |
| Answer bench (`eval_answers.py`), 4B | not measured, see below | **9/9** |
| Signature question | "Do not process the claim." (1 of 4 steps) | 4 points: don't process, Pending – Docs, send MSG-04, follow up in 2 working days |
| Error 402 | sometimes 1 point, sometimes 5 | 5 points, every time |
| Gujarati "refund above ₹10,000" | **Team Lead** (wrong row) | Operations Manager |
| Hindi 402 | 1 point | 5 points, correct |

The shipped eval counts the retrieved excerpt as evidence, so it passed answers that were thin or
wrong. `eval_answers.py` reads the answer text (and its English original for Hindi/Gujarati) and
fails a missing code, a missing step, or the wrong approval row.

## Two real bugs behind the bad answers

**1. The lexicon translation was winning a tie.** For a Gujarati question, the model translated it
correctly ("Who approves a refund above ₹10,000?"), but the word-bag lexicon scored exactly the same
(0.387 both). The old code took the higher score and kept the first, so the model was fed
`₹10,000 above refund who approve is ?` and answered the neighbouring tier — Team Lead instead of
Operations Manager. The model's translation now wins whenever it clears the gate; the lexicon stays
as the offline fallback. Regression test: `tests/test_sop_answer.py`.

**2. Correct short answers were being thrown away.** The guard that rejects an empty answer measured
the raw string, so `"1. DP-07"` was 8 characters and failed the `> 8` test — a correct answer became
"Needs lead". The guard now strips list markers and only rejects an answer that is nothing but a
marker or punctuation.

## What did not work

Adding "each point is a complete sentence that stands on its own" made the model stop after one step
(signature 1 point, duplicate procedure 1 point). Likewise "a tracking instruction is a step too"
pulled the Gujarati answer off the right row. Both were reverted: with a 4B, prompt rules are not
free, and every one is measured before it stays.

## Re-run after any change

```powershell
python scripts/eval_sop.py        # routing, sources, refusals
python scripts/eval_answers.py    # answer text, steps, codes, threshold rows
```

Both take about a minute on the 4050. Run them after a prompt edit, a model change, or a new SOP
upload — that is the whole regression suite for answer quality.
