# Decisions: Assignment 5

Name:
Roll:
Repository URL:

## My card

```
Roll 1505
  Client:          partner_http
                   Another university's agent, over HTTP. Needs a bearer token, read-only, rate-limited.
  Constraint:      read_only
                   No tool may change any data. Not even for faculty.
  Token budget:    600 tokens per tool result
  Rate limit:      10 calls per minute (HTTP only)
  Personal notice: IIT-2026-205  (your server must be able to find it)
```

## Decisions (one page at most)

Write three to five. Each one: the options you considered, your choice, what it costs, and what would make you change it. Tie each to your card.

### 1. Tool list

**Options:**
**Choice:** (list your tools: name, one-line purpose)
**Cost:**
**I would change it if:**

### 2.

### 3.

## Security policy

| Caller | May call | May not call | How it is enforced |
|--------|----------|--------------|--------------------|
| | | | |

What my server does with the club notice IIT-2026-155:

## Change request (from 13 December)

What changed, how old callers keep working, and the test that proves it:

## Audit of `community/`

| Problem | File and line | Version | Why it is dangerous |
|---------|---------------|---------|---------------------|
| | | | |

**Connect it? Yes / No, because:**

## Agent log

| What I asked the agent for | What I checked first | What I checked after |
|----------------------------|----------------------|----------------------|
| | | |
