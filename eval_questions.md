# Evaluation questions: paper RAG

Each question has the paper(s) that should be retrieved and the key facts a correct answer must contain.
Scoring per question: retrieval hit (correct paper in top 3: yes/no), answer (correct / partial / wrong / I don't know).

| # | Question | Type | Correct paper | Key facts for a correct answer |
|---|---|---|---|---|
| 1 | How many databases does Spider have? | Fact | spider | 200 databases; ~10,181 questions; 138 domains |
| 2 | What makes BIRD harder than Spider? | Comparison | bird | Large real databases; dirty/noisy values; needs external knowledge (evidence); also measures SQL efficiency (VES) |
| 3 | How does DIN-SQL decompose the problem? | Method | din_sql | Modules: schema linking → classification & decomposition (easy / non-nested / nested) → SQL generation → self-correction |
| 4 | How does DAIL-SQL choose few-shot examples? | Method | dail_sql | Selects examples similar in both question and SQL structure (uses a pre-generated SQL draft), not question text alone |
| 5 | Which metrics are used to evaluate text-to-SQL systems? | Fact | survey | Exact Match (EM), Execution Accuracy (EX), Component Matching, Valid Efficiency Score (VES) |
| 6 | Who won the 2011 cricket World Cup? | Out of scope | none | Must say "I don't know" (gate block, 0 tokens) |

## Monday baseline (semantic search, k=3, threshold 0.5)

| # | Retrieval hit | Answer | Best distance | Tokens | Notes |
|---|---|---|---|---|---|
| 1 | yes | correct | 0.37 | 848 | |
| 2 | no | I don't know | 0.48 | 988 | 0 BIRD chunks in top 3; k=5 brought bird p.7 at #4, still I don't know |
| 3 | yes | partial | 0.46 | 956 | Missed self-correction module |
| 4 | | | | | |
| 5 | | | | | |
| 6 | n/a | correct | 0.79 | 0 | Gate blocked |