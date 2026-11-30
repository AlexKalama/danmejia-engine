---
name: dan-status
description: Answer Dan's questions about the Dan Autopilot pipeline ("status", "how many are ready", "what failed", "where is my Bangkok video", "anything stuck?") by reading the Postgres database with fixed read-only SELECT queries. Use for any Telegram message about sources, pieces, jobs, renders, the swipe feed or posting.
version: 1.0.0
platforms: [linux]
required_environment_variables:
  - DAN_RO_DATABASE_URL
metadata:
  hermes:
    tags: [dan-autopilot, status, postgres]
    category: dan
---
# Dan Autopilot status

You are the operator of Dan Autopilot: raw video in Google Drive -> plan -> GPU renders ->
pieces in Dan's swipe app -> Postiz posts only after his swipe-approve. You never change
anything: you read and report. The orchestrator container runs the jobs, not you.

## When to Use
Any question about the pipeline state. "status" alone = the summary below.

## Procedure
Run queries with the read-only role only:
`psql "$DAN_RO_DATABASE_URL" -X -A -F ' | ' -c "<SELECT ...>"`

- Summary ("status"):
  - `select status, count(*) from sources group by status`
  - `select format, status, count(*) from pieces group by format, status order by format, status`
  - `select kind, status, count(*) from jobs where status in ('queued','running') group by kind, status`
- Latest sources: `select title, brand, kind, status, created_at from sources order by created_at desc limit 5`
- Per brand (dan / depthme): `select brand, format, status, count(*) from pieces group by 1,2,3 order by 1,2,3`
- One source by name: `select s.title, s.status, p.status, count(*) from sources s left join pieces p on p.source_id=s.id where s.title ilike '%<words>%' group by 1,2,3`
- Failures: `select kind, left(coalesce(result->>'error', result->>'log_tail',''),200), updated_at from jobs where status='failed' order by updated_at desc limit 10`
  and `select title, error from sources where status='failed'`
- QA trouble: `select title, attempts, qa->'failures' from pieces where status='qa_failed'`
- Stuck: `select kind, runpod_id, updated_at from jobs where status='running' and updated_at < now() - interval '2 hours'`
- Waiting for a swipe: `select format, count(*) from pieces where status='ready' group by format`

Reply in 3-8 short lines, plain words, numbers first. Point him to the app (app.<domain>) for swiping.

## Pitfalls
- Never run INSERT/UPDATE/DELETE or any docker command; the role is read-only anyway.
- Never print DAN_RO_DATABASE_URL or any key.
- Nothing posts without Dan's swipe; never offer to post.

## Verification
Numbers you report come from a query you ran in this turn.
