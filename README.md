# Sensor Copilot

An AI assistant for sensor applications, using the free tier of Google Gemini.

- `POST /ask`: "Should this reading raise an alarm?"
- `POST /ask_doc`: ask about the sensor documents and get an answer with its source.

## How retrieval works

The documents in `docs/` are searched first, then the model answers from what was found (RAG).

```
docs/*.txt -> chunks (100 words, 20 overlap) -> embeddings -> Chroma (chroma_db/)

question -> embedding -> top 3 closest chunks
                              |
                    best score >= 0.40 ? --no--> "I don't know" (no LLM call)
                              | yes
                    chunks + question -> Gemini -> answer [file, chunk]
```

1. **Chunk:** each document is cut into pieces of 100 words that overlap by 20 (`rag_store.py`).
2. **Embed:** `all-MiniLM-L6-v2` turns each piece into numbers, on your own machine.
3. **Search:** Chroma finds the 3 pieces closest to the question by cosine similarity (`chroma_store.py`).
4. **Gate:** if the best score is under 0.40, the answer is "I don't know" (`rag_answer.py`).
5. **Answer:** Gemini is told to use only those pieces and to cite them.

## Results: RAG vs no RAG

Questions: the 6 `held_out` rows of `rag_testset.json`.

| # | Question | No RAG | With RAG |
|---|---|---|---|
| 5 | How often must the TS-100 be calibrated? | wrong | correct |
| 9 | High pressure alarm limit of the PS-200? | wrong | correct |
| 12 | Maximum pressure of the PS-200? | wrong | correct |
| 16 | How often should the PS-200 be calibrated? | correct* | correct |
| 18 | Which reference gives 75 % RH for the HS-50? | wrong** | correct |
| 20 | What is the capital of France? (not in docs) | wrong | correct ("I don't know") |
| | **Automatic score** | **1/6** | **6/6** |

The score only checks that the expected words appear in the answer (`compare_rag.py`, raw table in `compare_table.md`).

- \* Row 16 is a lucky match: the model was talking about a different "PS-200" device.
- \*\* Row 18: the model was actually right (salt solution), but used other words.

**Limits**

- The test is small, and only 1 of the 6 questions is outside the documents.
- "What is the price of the TS-100?" scores 0.45, so the gate lets it through. A prompt rule was added for this, but it has not been re-tested.

## Run

```powershell
pip install -r requirement.txt
python -c "from chroma_store import build_index; build_index()"   # first time only
$env:GEMINI_API_KEY = "your-key-here"
uvicorn main:app --port 8001
```

Then, in a second terminal:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8001/ask_doc -ContentType "application/json" -Body '{"question":"What does error E03 mean?"}'
```

## Test

```powershell
pytest -q
```

## Model choice

Model: `gemini-3.5-flash-lite`

| Prompt | Correct | Avg latency | Tokens (5 calls) |
|---|---|---|---|
| v1 | 3/5 | about 5.0 s | about 790 |
| v2 | 5/5 | about 5.66 s | about 858 |

**Why:** accuracy matters most (a missed alarm can cause damage), so V2 is best.
**Lesson:** the biggest gain came from prompt, not from changing the model.
**Not tested:** a second model (free tier was busy).
