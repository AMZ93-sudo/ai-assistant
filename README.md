# Sensor Copilot

Copilot AI assistant for any sensor applications,usin free tier Gemini
LLM modules

## Run
```powershell
pip install -r requirement.txt
$env:GEMINI_API_KEY = "GEMINI_API_KEY"
uvicorn main:app --port 8001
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
| v2 | 5/5 | about 5.66s| about 858

**Why:** accuracy matters most (a missed alarm can cause damage), so V2 is best.
**Lesson:** the biggest gain came from prompt, not from changing the model.
**Not tested:** a second model (free tier was busy).