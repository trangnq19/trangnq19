# 4. User Insight Hub

Turns interviews and surveys into a searchable library of structured, sourced insights.

## Interviews: long audio under serverless limits

**Goal:** a one-hour interview becomes a speaker-separated transcript without anyone typing it.

**Constraint:** the API runs as a serverless function with a request body limit of a few megabytes and an execution limit of a few minutes. A one-hour recording is tens of megabytes and takes longer than that to transcribe.

```mermaid
flowchart LR
    A[Browser] -- 1. upload directly --> B[(Object storage)]
    A -- 2. measure duration --> C{Short?}
    C -- yes --> T1[Transcribe in one call]
    C -- no --> S[3. Split function<br/>ffmpeg: mono · 16 kHz · fixed-length segments]
    S --> B
    B -- 4. signed link, 1 h expiry --> T[Transcription API<br/>with speaker diarization]
    T --> W[5. Two workers in parallel<br/>save a draft after each segment]
    W --> R[Transcript editor]
```

| Step | Why |
|---|---|
| Upload straight to object storage | The file never goes through the API body limit |
| Split into fixed-length segments | Each segment finishes well inside the function time limit |
| Mono, 16 kHz | Speech recognition does not need stereo or high sample rates; files shrink several times |
| Signed link with short expiry | The transcription service can fetch the audio; nobody else can |
| Save after every segment | A dropped connection loses one segment, not the interview |
| Delete audio after a retention window | Recordings are personal data; the transcript is what is kept |

## Findings: quotes, not summaries

A finding must point to the participant's own words in the transcript. An AI summary may suggest candidates, but the evidence stored is the quote. A manager approves a finding before it becomes an insight.

## The insight record

Every insight has the same shape, so it can be searched, filtered and challenged:

| Field | Purpose |
|---|---|
| Statement | One sentence, a conclusion, not a topic |
| Evidence | Numbers or quotes that support it |
| Source | Interview, survey or analysis it came from, with a link |
| Confidence | How strong the evidence is |
| Validated by | Who reviewed it, and when |

## Surveys

A question bank stores reusable questions, so successive survey waves ask the same thing the same way and can be compared. Results export to the format of the company's survey tool.

## Asking an LLM, with the asker's permissions

An MCP server exposes a handful of read tools (search insights, read an insight, query a metric). It calls the same API as the web app **with the asker's own token**, so an assistant can never see more than the person asking could see in the app.
