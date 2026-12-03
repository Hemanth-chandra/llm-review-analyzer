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

