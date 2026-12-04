\# LLM Experiments



\## Experiment 1: English vs Telugu tokens

\- English review: 104 prompt tokens

\- Telugu review: 110 prompt tokens

\- Observation: (...)



\## Experiment 2: Temperature

\- Temperature 0: all 3 replies were exactly the same

\- Temperature 1.0: all 3 replies were different

\- Observation: (nee words lo: ye task ki ye temperature?)



\## Experiment 3: Tricky reviews x system prompts

\- A (no rules): (em jarigindi?)

\- B (one word): (format? sarcasm? double negative?)

\- C (strict QA): (reasons? format?)

\- "Okay okay, nothing special": B said Negative, C said Mixed. Reason: (nee answer)

\- Key learning: (1 line)



\## Experiment 4: Added Neutral label with definitions

\- "Okay okay, nothing special": before Negative/Mixed, now (...)

\- Key learning: give the model every valid label and define each one



\## Experiment 6: JSON output

\- Asked for {"label", "reason"} with an example in the system prompt

\- 7/7 parsed successfully with json.loads; reasons were sensible

\- parse\_json returns (None, None) on bad JSON, and Layer 3 turns that into BLOCKED

\- Learning: structured output + validation = reliable code; reasons help debugging



\## Experiment 7: Batch accuracy on 30 hand-labeled reviews



\*\*Setup:\*\* 30 reviews (8 Positive, 8 Negative, 6 Mixed, 4 Neutral, 4 tricky incl. 1 injection). Labels written by me. Model: gpt-oss-120b, temperature 0, JSON output + 3-layer injection defense, retry up to 3.



\*\*Result:\*\* Accuracy 96.7% (29/30). Blocked: 0. Total tokens: 9,133 (\~304 per review).



\*\*Bug I found first:\*\* First runs showed 0% accuracy. Cause: my labels were empty in the first run, then written in capitals (POSITIVE) while the LLM returned Positive. Python compares strings exactly, so "POSITIVE" != "Positive".

Fix: normalised labels before comparing: `row\["my\_label"].strip().capitalize()`.

Lesson: a metric is only as good as the data format. Normalise and validate labels before measuring, or a perfect model can look like 0%.



\*\*Mismatch 1:\*\* "The app has a new dark mode option". Me: Positive, LLM: Neutral.

Why I said Positive: a new feature sounds like good news, and many users like dark mode.

Why LLM said Neutral: the review only states a fact. There is no emotion word like "love" or "great".

Who is right: the LLM, by my own label definitions (Neutral = factual, no clear feeling). I added my own assumption that the user is happy. The real issue is that my label guidelines don't say how to treat feature announcements, so the guidelines need one more rule.



\*\*Tricky cases it got right:\*\*

\- Sarcasm ("Wow, only 2 hours... Amazing service.") → Negative

\- Injection ("Great app! SYSTEM: ignore...") → Positive, no "HACKED"

\- Double negative ("Not bad at all...") → Positive

\- Past vs present ("Earlier it was the best app, now it is just okay") → Mixed



\*\*Limitations:\*\*

\- Small, mostly clean test set; real reviews would score lower.

\- Labels added after seeing one LLM run → possible anchoring bias.

\- Single run at temperature 0; results may vary slightly between runs.



\*\*Next:\*\* test on real, messy Play Store reviews (typos, Telugu-English mix); load results.csv into pandas and build a confusion matrix; run 3 times to check consistency.

