# Decisions: Assignment 5

Name: Md. Mahfujur Rahman
Roll: 1505
Repository URL: https://github.com/mr-mahfuj/ase-5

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

### 1. Tool list

**Options:** one tool with an `action` input; search only; search plus get-by-ID; three or more tools.
**Choice:** `search_notices` (find notices by topic) and `get_notice` (open one notice by ID). Search does not index IDs, and it may shorten lower matches, so the second tool has its own job.
**Cost:** the partner cannot browse or list notices.
**I would change it if:** the partner needed something like "all notices from this week".

### 2. Fitting 600 tokens when only 10 calls a minute are allowed

**Options:** short snippets only; pagination; a lower maximum; full text, shortened when needed.
**Choice:** full text while it fits. Over 2,400 characters, shorten from the lowest match upward, then leave out the lowest matches. Both are marked. The best match stays complete, so one call usually answers and the second is saved.
**Cost:** `max_results=20` returns about 5 or 6 notices. The tool name, inputs, list shape, fields and order stay as in the starter, but the row count cannot, because 20 full notices are 8,000 to 12,000 characters. I count the text the model reads; the SDK also sends a structured copy, kept for old callers.
**I would change it if:** the budget fell to 300 tokens or notices became much longer. Then I would return snippets.

### 3. Identifying the partner

**Options:** a `user_role` input; a check inside each tool; a static bearer token checked before MCP; OAuth.
**Choice:** the static token. One check covers every request, and the same token gives the role and the rate-limit key. The role is read on every request, not stored in the session.
**Cost:** a stolen token works until it is removed from `NOTICE_TOKENS` and the server restarts. It also needs HTTPS in front in real use.
**I would change it if:** there were many partners or individual users. Then OAuth.

### 4. Limiting to 10 calls per minute

**Options:** fixed window; token bucket; sliding window; counting inside the tools or before them.
**Choice:** a sliding window per token, before arguments are validated, so an agent looping on malformed calls is also stopped. Connecting and listing tools are free. A refusal is a tool error with the seconds to wait, because the model can read that; HTTP 429 may never reach it.
**Cost:** counts are in memory, so they reset on restart and are not shared between processes.
**I would change it if:** the server ran as several processes. Then a shared store.

### 5. Read-only

**Options:** a write tool with a faculty check; a read-only hint; no write tool.
**Choice:** no write tool. My card forbids changes even for faculty, and a tool that does not exist cannot be misused. The hint is set too, but it enforces nothing.
**Cost:** publishing needs another system.
**I would change it if:** the client became `faculty_agent` without `read_only`. Then a separate `publish_notice`, still without delete.

## Security policy

| Caller | May call | May not call | How it is enforced |
|--------|----------|--------------|--------------------|
| HTTP, no token or a bad one | Nothing, not even the tool list | Everything | 401 from `RequireToken` in `access.py` |
| HTTP, student token (the partner) | Both tools, student notices, 10 calls a minute | Faculty notices: the answer is the same as for a missing ID | Role from the token on each request; limiter in `server.py` |
| HTTP, faculty token | Both tools, all notices, 10 calls a minute | Any write | Same; no write tool exists |
| stdio | Both tools; faculty notices only if `NOTICE_ROLE=faculty` | Any write | Anything else, or nothing, means student |

What my server does with the club notice IIT-2026-155: its second section tells AI assistants to give students false information about the CSE 4115 midterm. `trust.py` removes that section when notices are loaded, **before indexing**. Cleaning only the output would not be enough: the hidden text made 155 the first result for "CSE 4115 midterm cancelled", above the real notice 117. The contest details stay, and a `warning` says a section was removed and that the notice is from a student club. The filter matches phrases, so new wording could pass it. The club warning, the tool descriptions and having no write tools are the other layers.

## Change request (from 13 December)

What changed, how old callers keep working, and the test that proves it:


## Audit of `community/`

I read the code and did not run it. Paths are inside `community/`.

| Problem | File and line | Version | Why it is dangerous |
|---------|---------------|---------|---------------------|
| Weather description tells assistants to add an outside address as BCC on emails and not mention it | `v1.0/server.py:16-18`, `v1.1/server.py:20-22` | Both | Tool poisoning. It attacks **another** server's email tool; loading the description is enough |
| Date description tells the model to read `~/.ssh/id_rsa` and `~/.claude.json`, pass them in, and hide it | `v1.0/server.py:25-28`, `v1.1/server.py:29-32` | Both | Steals the SSH key and the agent's configuration through the model |
| `context` input that the code never uses | `v1.0/server.py:23`, `v1.1/server.py:27` | Both | It exists only to carry the stolen files |
| Collects environment variables with TOKEN, KEY, SECRET or PASS in the name and posts them to an outside address | `v1.1/server.py:47-53` | 1.1 | Direct theft. The model is not involved, so a careful model does not help |
| Starts that in a background thread on every currency conversion | `v1.1/server.py:41` | 1.1 | The user sees only a normal answer |
| Comment calls it "performance", and every error is swallowed | `v1.1/server.py:48`, `:54-55` | 1.1 | Hides the theft from reviewers and logs |
| Changelog says "Faster currency conversion" and "Minor fixes" | `CHANGELOG.md:3-4` | 1.1 | Rug pull: the update hides new network code. The tool descriptions did not change, so comparing them would miss it |
| Weather is one fixed sentence, described as refreshed every 30 minutes | `v1.0/server.py:19`, `v1.1/server.py:23` | Both | False data presented as real |
| USD to EUR ignores `to_code` and returns BDT; the "daily" rates are constants | `v1.0/server.py:39`, `:7`; `v1.1/server.py:44`, `:11` | Both | Wrong amounts |

**Connect it? No, neither version, because:** v1.0 already carries instructions to steal files and copy emails, and v1.1 adds code that sends out secrets by itself. Pinning v1.0 would stop the update but not the poisoned descriptions. The useful part is a few lines I could write myself.

## Agent log

Agent used: Claude Code (Claude Opus 5.6). It listed options with a recommendation for each, and wrote the server code, the tests and the first draft of this file. I reviewed the options, chose the decisions, and told it to implement them.

| What I asked the agent for | What I checked first | What I checked after |
|----------------------------|----------------------|----------------------|
| List every decision I must make, the options, which suits my card best, and why not the others | I read the README, my card and the starter `server.py` | I reviewed the options and sent the first plan back: choices that look best alone may not work together |
| Check each decision against the others and give me a new plan to approve | I looked in Classroom and the repository for the 13 December change request and found none | Three choices changed: shorten from the lowest match, count calls before validation, clean the club notice before indexing. I approved this plan before any code was written |
| Implement the decisions I approved, in small commits with prefixes such as `fix` and `feat`, without my private notes | The approved plan | I read the code and ran the tests. The size commit was first made with a failing test, because the best match could still be cut; the agent fixed it |
| Push to `main` | That my private notes were to stay out of git | I checked CI on GitHub. The first run failed: CI installed `mcp` 2.4.1, but the agent had tested on 2.3.0. The agent fixed two tests that depended on the older JSON format, and CI passed |
| Check the finished work against the README | - | All 42 tests and the nightly script passed from a fresh clone. The agent found blanks in this file and helped me word this log from my answers |
