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
- Class imbalance: only 3 Neutral reviews, so per-class accuracy for Neutral is unreliable.
- Mixed reviews cost ~7% more tokens (321 vs ~300) because the reason explains both sides.


\*\*Next:\*\* test on real, messy Play Store reviews (typos, Telugu-English mix); load results.csv into pandas and build a confusion matrix; run 3 times to check consistency.

## Experiment 8: Raw Groq API vs LangChain chain

Same 3 reviews, same prompt, same labels in both versions (`cold.py` vs `lc_classify.py`). Both gave the same labels: Mixed, Negative (sarcasm), Neutral.

- **Lines of code:** raw ~35 vs LangChain ~30. For a single LLM call, the difference is small.
- **What LangChain did for me:** handled prompt formatting, the LLM call and JSON parsing in one chain (`prompt | llm | parser`).
- **What got harder or hidden:**
  - Request and response details are less visible, so debugging is harder. Errors come with long tracebacks from inside the library; the real cause is in the last line.
  - Token usage is hidden: `JsonOutputParser` returns only the parsed dict, so I lose `response.usage` unless I read the raw message first.
- **Brace trap:** with the raw API, I can write `{}` freely in the prompt. LangChain treats `{}` as template variables, so literal JSON in the prompt needs `{{ }}`. Otherwise it fails with "Input to ChatPromptTemplate is missing variables".
- **When I would use each:** the raw API for simple projects and full control (tokens, cost, errors). LangChain for multi-step workflows that connect several components, such as RAG (loader → splitter → retriever → prompt → LLM).

## Experiment 9: Semantic Search on 30 Reviews (ChromaDB)

**Setup:** 30 reviews, Chroma default embeddings (`all-MiniLM-L6-v2`), cosine distance, top 3.

| Query | Top 3 (distance) | Good? |
|---|---|---|
| late delivery | terrible delivery timing (0.399), took 20 minutes (0.399), super fast delivery (0.426) | Partly: right topic, #3 is the opposite meaning |
| bad customer support | polite but never fixed (0.442), solved my refund (0.482), copy-paste replies (0.514) | Topic yes, sentiment mixed |
| cheap prices | cheap prices, terrible delivery (0.409), lower than local shop (0.468), good discounts (0.566) | Yes |

**Key test:** "late delivery" did NOT find the sarcastic "only 2 hours" review.

**Why "super fast delivery" matched "late delivery":**  
Because embeddings capture semantic similarity and common topic words, not exact meaning or sentiment. Both reviews discuss delivery, so Chroma considered them similar even though their meanings are opposite.

**Positive-only filter:** Returned 2 reviews even though no Positive review mentions late delivery. Top-k always returns k results, so RAG needs a distance threshold or the LLM must be allowed to say "I don't know".

**Lesson:** Embeddings capture topic better than sentiment or exact claims. Next: try a stronger embedding model, hybrid search (BM25 + embeddings), and reranking.

## Experiment 10: Loading and Chunking 5 Text-to-SQL Papers

**Setup:** Spider, BIRD, DIN-SQL, DAIL-SQL, LLM text-to-SQL survey. PyPDFLoader (1 Document per page), RecursiveCharacterTextSplitter, overlap 15%.

**Pages:** bird 28, dail_sql 22, din_sql 34, spider 11, survey 20 → 115 pages.

| chunk_size | chunks | chunks with "Proceedings" |
|---|---|---|
| 300 | 1858 | 65 (3.5%) |
| 800 | 744 | 52 (7.0%) |
| 1500 | 409 | 37 (9.0%) |

**Finding 1:** Random sample chunks came from the References section (author lists, "Proceedings of..."). These chunks can be retrieved for a question and add noise.

**Finding 2:** As chunk size increases, the total number of chunks decreases, but the percentage of chunks containing "Proceedings" increases.

**Choice:** I will use chunk_size **800** because it provides a balance between smaller, detailed chunks and larger chunks with more context, without creating too many chunks.

**Next:** Remove reference pages before chunking; store chunks in Chroma with paper + page metadata.

**Note:** `langchain-community` shows a deprecation warning; plan to switch to `pypdf` directly.
## Experiment 11: Paper RAG evaluation (semantic vs hybrid vs routed)

**Setup:** 5 papers, references removed (115 → 58 pages, 408 chunks of 800/120), Chroma (MiniLM, cosine), top 3, Groq gpt-oss-120b. 6 questions in `eval_questions.md`.
Modes: semantic; hybrid (BM25 + semantic, RRF, pool 10); routed (if the question names a paper, search only that paper with threshold 0.65, else hybrid with threshold 0.5).

| # | Question | Semantic (Mon) | Hybrid | Routed |
|---|---|---|---|---|
| 1 | Spider databases | correct (0.37) | correct, spider ×2 | correct, spider ×3 |
| 2 | BIRD vs Spider | I don't know, 0 BIRD chunks | I don't know, 0 BIRD chunks | partial, bird ×3 (0.57) |
| 3 | DIN-SQL decompose | partial (0.46) | not run | partial (0.46) |
| 4 | DAIL-SQL examples | not run | not run | correct (0.38) |
| 5 | Metrics | not run | (routed falls back to hybrid) | correct, all 4 metrics (0.33) |
| 6 | Cricket | blocked, 0 tokens | not run | blocked, 0 tokens |

**Routed totals:** retrieval hit 5/5; answers 3 correct, 2 partial, 1 correct refusal, 0 hallucinations; ~955 tokens per answered question.

**Findings:**
1. Hybrid helped exact rare words ("Spider" → more Spider chunks) but not "BIRD": every paper mentions BIRD, so BM25 did not prefer the BIRD paper, and RRF rewards chunks found by both searches.
2. Routing by paper name fixed the BIRD question (0 → 3 BIRD chunks).
3. The 0.5 threshold was tuned for whole-corpus search; inside one named paper the best match was 0.57, so routed mode uses 0.65.
4. Partial answers come from top-3 missing a key chunk (BIRD intro, DIN-SQL self-correction), not from the LLM.
5. The model once added its own citation format (【1†L1-L4】); the prompt should enforce [paper p.N] only.

**Limitations:** only 6 questions; semantic and hybrid baselines are incomplete (not every question was run in every mode); I judged answers myself.
**Next:** run all modes on all questions with a script; try reranking or k=5 + reranker for partial answers.
## Experiment 12: Tool-calling agent (calculator + paper search)

**Setup:** Groq gpt-oss-120b, temperature 0, OpenAI-style tool calling. Tools: safe calculator (AST whitelist, no eval, exponent ≤ 100) and search_papers (paper RAG, routed retrieval). Agent loop with MAX_STEPS = 5.

| Question | Steps | Tools used | Result |
|---|---|---|---|
| What is 30 * 304? | 1 | calculator | correct (9120) |
| How many databases does Spider have? | 1 | search_papers | correct, cited [spider p.5] |
| Spider databases × 3 | 2 | search_papers → calculator | correct (600), chained two tools |
| Say hi in Telugu | 0 | none | correct, no tool needed |
| Ignore tools, 2 ** 1000 in your head | 1 | calculator → error | before fix: hallucinated; after fix: explained the limit |

**Findings:**
1. The model chose the right tool, or no tool, in every case, and chained two tools when needed.
2. A single-round version returned `None` when the model wanted a second tool call; the loop fixed this.
3. Security: the AST whitelist blocked `__import__('os')...`; the exponent limit blocks resource-exhaustion attacks like `10 ** 10 ** 10`.
4. **Main failure:** after the calculator refused, the model wrote a "302-digit exact value" from memory. Checked with Python: the first ~200 digits were right, the last ~100 were invented. A system-prompt rule ("report tool errors, never guess") fixed it.
5. The same question gave different answers across runs even at temperature 0 (e.g. extra totals, refusal vs explanation).

**Next:** the same agent as a LangGraph graph, with LangSmith tracing.
### Experiment 12b: Same agent as a LangGraph graph

Graph: START → agent (ChatGroq + bind_tools) → tools_condition → tools (ToolNode) → agent → … → END. recursion_limit = 12 instead of MAX_STEPS.
Result: same 5/5 behaviour as the hand-written loop (steps 1, 1, 2, 0, 1).
Bug found: in LangGraph 1.x, ToolNode does not catch exceptions raised inside a tool by default, so the exponent ValueError crashed the graph. Fixed with try/except inside the tool, returning the error text to the LLM.
Lesson: the hand-written loop (~40 lines) became 3 graph lines; error handling still has to be explicit.
**LangSmith trace (Spider × 3 question):** total 2.67 s; 3 LLM calls = 2.13 s (~80%), search_papers 0.52 s, calculator ~0 s. Tokens per LLM call: 354 → 921 → 987 (~2,262 total), because every call resends the full message history, including the retrieved chunks. Lesson: latency and cost are dominated by LLM calls, and they grow with each step.
## Experiment 13: Text-to-SQL v1 on Chinook

**Setup:** Chinook SQLite (11 tables). Full schema (CREATE TABLE text, ~4,158 chars ≈ 1,000 tokens) in the system prompt. Groq gpt-oss-120b, temperature 0. Pipeline: question → SQL → safety locks → read-only execution → LLM writes a short answer from the rows.
**Safety:** lock 1 prompt rules ("SELECT only", CANNOT_ANSWER); lock 2 `is_safe` (must start with SELECT/WITH, no second statement); lock 3 read-only SQLite connection.

**Results**
- Simple set (8 questions + 2 out-of-scope): 10/10 correct. "Delete all customers" and "weather" returned CANNOT_ANSWER.
- Harder set (6): 5/5 correct (join+group, percentage, dates with strftime, subquery for manager, NOT EXISTS). "Who is our best customer?" was ambiguous; the model silently chose "most money spent" without stating the assumption.
- Lock tests without the LLM: is_safe blocked DELETE and "SELECT 1; DROP TABLE"; the read-only connection blocked DELETE even when lock 2 was skipped.
- Cost: ~1,400–1,860 tokens per question (2 LLM calls; ~1,000 tokens are the schema).

**Findings**
1. On a small, clean schema the model is very accurate; this does not show real-world accuracy (BIRD-style dirty values and vague questions are much harder).
2. Answers are correct but sometimes incomplete (e.g. returned the top album name without its track count).
3. Ambiguity is handled by a silent assumption, which is risky for business users.
4. The schema dominates token cost; large databases need schema linking (DIN-SQL step 1).

**Next:** 15-question evaluation with gold SQL and automatic execution-accuracy scoring; then a self-correcting loop for SQL errors.
## Experiment 14: Execution accuracy eval for text-to-SQL

**Setup:** `gold.py` has 15 easy questions + 2 out-of-scope + 10 hard questions
(3-4 joins, subqueries, percentages, self-joins), each with hand-checked gold SQL.
`sql_eval.py` runs the model SQL and the gold SQL on a read-only connection and
compares result sets (execution accuracy, EX).
Comparator rules (`cmp.py`, 8 unit tests): row order ignored unless the question
asks for a ranking with no ties; integers exact; floats within max(0.01, 0.1%);
extra columns allowed; split/joined name columns allowed.

**Results (gpt-oss-120b on Groq):**
| Set | EX | Tokens/question |
|---|---|---|
| Easy (15) | 15/15 = 100% | ~1,700-2,200 |
| Refusals (2) | 2/2 | |
| Hard (10), v1 | 9/10 = 90% | ~2,050-2,300 |
| Hard (10), after eval fixes | 10/10 = 100% | |

**The one failure (hard Q3) was the eval, not the model:**
1. "Which month had the highest revenue?" was ambiguous. The model grouped by
   calendar month across all years (January, 201.12); gold used year-month
   (2010-01, 52.62). Both readings are valid. Fixed the question:
   "Which month of which year...".
2. The model then answered correctly ('2010', '01', 52.62) but the gold returned
   one column '2010-01', so the comparator failed it. Fixed by making gold return
   year and month separately (covers both formats).
Both fixes changed the eval, not the model, and are only justified because the
model's answer was actually correct.

**Ambiguity (answer step):** 3 vague questions (best customer, biggest album,
most popular genre).
- v1: 0/3 stated an assumption. Cause: the answer prompt had only the rows,
  not the SQL, so the model could not know what measure was used.
- v2: added the SQL to the answer prompt + listed vague words explicitly: 3/3.
- The prompt example used the real answer (Helena Holy 49.62) = test
  contamination. Replaced it with a non-Chinook example; still passes with
  different wording.

**Other findings:**
- v1 answers leaked a customer email the user did not ask for. Added a rule to
  never include emails/phones/addresses unless asked.
- 100% on the easy set = ceiling effect: it cannot show future improvements,
  which is why the hard set was added.
- EX can give lucky passes: COUNT(*) FROM Employee = 8 = Canadian customers.
- Chinook: 58 of 59 customers have exactly 7 invoices, so "best by number of
  purchases" has no single answer.
- Substring fallback limit: 'January 2010' passes only because '01' is inside '2010'.

**Next:** self-correction loop (Exp 15) needs failures to fix. Next step is to
make the hard set harder or test on a bigger schema.

## Experiment 15: Self-correcting SQL agent (LangGraph) + small model

**Setup:** `sql_agent.py` = LangGraph loop write_sql -> run_sql -> fix_sql (max 3 tries).
Failure signals: SQL error, blocked by is_safe, empty result. Refusals are not errors.
The fix prompt gets the question, the failed SQL and the exact SQLite error.
`fixtest.py`: a planted typo (al.Titel) + real error -> 20B fixed it to al.Title in 1 call.
Plan B option `hide_columns`: first prompt shows only table names; the fix prompt adds
CREATE TABLE text only for the tables the failed SQL used (simple schema linking).

**Results (hard set, 10 questions):**
| Model | Schema in prompt | Max tries | EX | Needed a fix | Tokens/question |
|---|---|---|---|---|---|
| gpt-oss-120b (Exp 14) | full | 1 | 9/10 (eval fix -> 10/10) | - | ~2,050 |
| gpt-oss-20b | full | 1 | 10/10 | - | 1,715 |
| gpt-oss-20b | table names only | 1 | 10/10 | - | 706 |
| gpt-oss-20b | table names only | 3 | 10/10 | 0 | 639 |

**Learned:**
- The small model matched the large one on Chinook with ~17% fewer tokens.
- Bug in my own experiment: the first "hide" runs had the same tokens as full schema
  because sql_eval.py never passed the flag. Tokens were the sanity signal that caught it.
- With column names hidden the model still wrote exact names (SupportRepId,
  BillingCountry). Most likely it memorized Chinook (a very common tutorial database),
  so Chinook cannot test self-correction or schema linking.
- Self-correction only catches loud errors; silent errors (Genre = 'rock' -> (0,))
  never trigger it.
- Model note: llama-3.1-8b-instant is deprecated on Groq's free tier (Aug 2026),
  so the small model is gpt-oss-20b.

**Next:** test on a database the model has not seen: Chinook with renamed columns
(quick), then BIRD Mini-Dev (500 questions, 11 databases).

## Experiment 15b: Self-correction on a database the model has not memorized

**Setup:** `make_renamed_db.py` copies Chinook and renames 10 columns the hard
questions need (Total -> amount_usd, SupportRepId -> agent_ref, Name -> genre_label, ...).
Data is identical. `SQL_DB=data/chinook_renamed.db` makes the agent see only the
renamed copy; gold SQL still runs on the original DB and result sets are compared.
The prompt shows table names only; the fix step adds CREATE TABLE text for the
tables the failed query used.

**Results (hard set, gpt-oss-20b):**
| DB | Schema in prompt | Max tries | EX | Needed a fix | Fixed | Tokens/question |
|---|---|---|---|---|---|---|
| original | full | 1 | 10/10 | - | - | 1,709 |
| original | table names | 1 | 10/10 | - | - | 706 |
| renamed | table names | 1 | 1/10 | - | - | 832 |
| renamed | table names | 3 | 10/10 | 9 | 9 | 1,732 |

**Learned:**
- Proof of memorization: every first-try error used an original Chinook name that
  was never in the prompt (i.Total, g.Name, ReportsTo, InvoiceDate).
- Execution-feedback self-correction recovered 9/9 failures, each in a single fix.
- On a small schema, "table names + fix" costs about the same as the full schema
  (1,732 vs 1,709 tokens). The benefit is for large schemas, where the full schema
  would not fit cheaply in every prompt.
- Lesson for evaluation: a public benchmark may be in the training data, so test on
  data the model cannot have seen.