# Finale change round: 3 hours, one new feature

The IMS playbook hands you new requirements immediately after the primary evaluation, gives you
three hours to build them, then asks you to re-present with an updated deck. Slide 6 is
"The Final Round Change". This is the operating plan for that window.

Read it once before 5 December, and keep §2 and §3 printed on the table.

---

## 0. What is actually being scored

Not the size of the change. Judges are checking three things:

1. **It is real.** A working field that appears in the API, the UI and the seeded data beats a
   half-built module.
2. **It belongs.** It lands in the same product, in the same flow they just watched.
3. **You can explain the trade-off.** "We shipped the read path and deferred the write path
   because the board is what you asked to see" is a good answer. Silence is not.

A 30-minute change that is visible on screen and honest about its limits scores better than a
90-minute subsystem that is not demo-able.

---

## 1. The clock

| Window | Min | Who | Output |
|---|---|---|---|
| Intake and restate | 0–10 | everyone | one-sentence acceptance test |
| Backend | 10–65 | coder | column, API, seed |
| UI | 55–110 | UI | visible where the panel will look |
| Slide 6 | 20–60 | presenter | 4 bullets + one screenshot |
| Fresh-DB check | 110–135 | coder | click-through on a clean database |
| Rehearse | 135–165 | everyone | 3-minute demo with the change inside it |
| Buffer | 165–180 | — | protect this |

**Cut rule:** if the change is not visible by minute 120, cut it down to the visible half, say so
on the slide, and spend the rest on the demo. Do not ship a broken build to look ambitious.

---

## 2. Intake, first 10 minutes

1. **Write the ask as one sentence.** If you cannot, you do not understand it yet.
2. **Restate it back before coding:**
   > "You want a *team lead* to *see each person's open hours* on the *workload page*, so that
   > *overload is visible before work is assigned*. Is that right?"
   Panels correct you now, not in the re-presentation.
3. **Classify it.** The shape decides the estimate:

   | Shape | Meaning | Typical time |
   |---|---|---|
   | **Field** | new data on an existing record | 30–40 min |
   | **Rule** | new logic over data you already have | 30–50 min |
   | **Screen** | new view of existing data | 40–60 min |
   | **Integration** | new external system | 60+ min, highest risk |
   | **Permission** | who may see or do something | 25–35 min |

4. **Write the acceptance test before the first line of code:**
   > Done when I click **Workload**, and Priya shows a 7h badge in amber.
5. **Assign roles.** One coder, one UI person, one deck person. **One person per file.**
   Two people in `static/app.js` is how a 3-hour build becomes a 3-hour merge conflict.

---

## 3. The 35-minute recipe: one new field, end to end

Worked example: add `client` to a task. Every "add a field" ask is this exact shape.

### a. Schema — `app/db.py` (4 min)

- Add the column to `CREATE TABLE tasks` (~line 119) so fresh databases get it.
- Add a guarded migration next to the existing one (~line 388), so the running demo database
  keeps its data:

```python
try:
    conn.execute("ALTER TABLE tasks ADD COLUMN client TEXT DEFAULT ''")
except sqlite3.OperationalError:
    pass
```

Never delete the database to pick up a column mid-demo.

### b. Model and write path — `app/tasks.py` (6 min)

- `TaskIn`: add `client: str = Field(default="", max_length=80)`
- `TaskPatch`: add `client: str | None = Field(default=None, max_length=80)`
- `create_task()`: add `client` to the INSERT column list **and** to the params tuple
- `update_task()`: nothing. It loops over `body.model_dump(exclude_none=True)`, writes each
  field generically, and logs it through `_event()` automatically.
- `TASK_SELECT` uses `t.*`, so the read path already returns it.

> **The trap that cost us a debug cycle in the rehearsal:** if you add the field to `TaskIn` and
> forget `TaskPatch`, editing a task returns **HTTP 200 and silently does nothing** — pydantic drops
> unknown fields, so `changes` is empty and no event is written. The UI looks broken and the API
> looks fine. Always PATCH the new field once and check the history event appears
> (`edited client`).

### c. Read path (2 min)

Nothing, unless you are adding a filter. If you are: `list_tasks()` already takes query
parameters — add one and one `AND` clause.

### d. UI — `static/app.js` (12 min)

- `taskForm()` default object (~line 1110): add `client: ""`
- the form: one `<input name="client">` beside the title
- the submit handler already serialises the form, so the key travels with no extra wiring
- `openTask()` detail block: one row, `Client — ${t.client}`
- board card: only if the field *is* the ask

### e. Seed — `app/seed.py` (5 min)

Put values on the demo tasks the panel will open. A feature that demos empty looks unfinished
even when it works.

### f. Verify (6 min)

```powershell
python -m pytest tests/test_smoke.py -q
node --check static/app.js
```

Then click: create a task with the field, reopen it, edit it, reload the page. If it survives a
reload it is really in the database.

**Total ≈ 35 minutes.** Every other estimate in §4 is built from this.

### Measured rehearsal (2 Dec 2026)

Branch `rehearsal/client-field` (local, unmerged), same change as above, start to green:

| Step | Elapsed |
|---|---|
| Branch + read the four files | 1 min |
| `db.py` — table column + guarded `ALTER` | 2 min |
| `tasks.py` — `TaskIn`, `TaskPatch`, INSERT | 3 min |
| `app.js` — form field + detail row | 2 min |
| `seed.py` — clients on all 121 demo tasks | 2 min |
| Verify: `node --check`, `pytest tests/test_smoke.py` (48 tests) | 2 min |

**Total 4 min 36 s**, including a 1 min 56 s test run and one caught defect. Verified end to end:
121/121 seeded tasks carry a client, create → PATCH → reload returns the new value, and the
history shows `edited client`.

Honest reading: that is a machine typing, not two people under pressure. Budget 20–25 minutes for
the same change by hand — which means the 35-minute slot in §1 holds, with room for the panel to
change its mind once.

---

## 4. The ten asks we can actually get

Estimates assume one coder who knows these files and has the app already running.

| # | Likely ask | Shape | Files | Min |
|---|---|---|---|---|
| A | New task status or "blocked" reason | Field + rule | `tasks.py`, `app.js`, `seed.py` | 40 |
| B | Excel export of the board or workload | Screen | `tasks.py`, `app.js` | 25 |
| C | SOP answer must show document and section | Rule | `sop.py` | 20 |
| D | SOP answer must show the page number | Rule | `sop.py` parsers | 45 |
| E | Needs-lead question gets an owner and an SLA | Field | `db.py`, `sop.py`, `app.js` | 40 |
| F | Bulk reassign or bulk close | Screen | `tasks.py`, `app.js` | 45 |
| G | Deadline reminder or auto-escalate after N days | Rule | `main.py`, `tasks.py` | 50 |
| H | Search and filter on the board | Screen | `app.js` only | 25 |
| I | New role or permission | Permission | `auth.py`, `seed.py`, `app.js` | 30 |
| J | Workload per department or shift | Screen | `tasks.py`, `app.js` | 45 |

### A. New task status (40 min) — the most likely ask

- `app/tasks.py:18` — `STATUSES` and `STATUS_LABELS`; `:22` `OPEN`
- `update_task()` validates status against `STATUSES`; status history is free via `_event()`
- `static/app.js:137` — `STATUS` colour map
- `static/app.js:1041` — filter buttons; `:1059` filter logic
- **Gotcha:** workload SQL compares `status != 'done'`. Decide once whether the new status is
  open or closed, and apply it in `workload_data()` and `at_risk`.

### B. Excel export (25 min) — best value per minute

`openpyxl` is already a dependency; no install, no network.

- new `GET /api/tasks/export.xlsx` in `tasks.py`, `require("lead","admin")`
- build a workbook from the same query the board uses
- return `StreamingResponse` with
  `Content-Disposition: attachment; filename=leaddesk-tasks.xlsx`
- one `<a class="btn">` in the board header
- if the panel says "management reporting", this is the ask they mean

### C. Show document and section (20 min)

Already half-built: `questions.sources` stores `{doc, section, file, excerpt}` and
`_src()` in `sop.py` fills it. The work is presentation — surface `section` next to the existing
source chip. Do not touch the `found=false` gate.

### D. Show the page number (45 min) — only if they say "page"

The parsers (`parse_pdf`, `parse_docx`, `split_long`) do not keep page numbers today. You must
carry a `page` field from the parser through `sop_chunks` to `_src()`. Budget 45 and accept that
a DOCX has no page until it is rendered; say "section for DOCX, page for PDF" if asked.

### E. Needs-lead owner and SLA (40 min)

- `questions` table (`db.py:174`) — guarded `ALTER` for `owner_id` and `due_at`
- when status becomes `needs_lead`, set the lead and `now + 24h`
- needs-lead row shows the owner and a countdown; `notify()` the lead on arrival
- verify with a question the SOPs genuinely cannot answer

### F. Bulk actions (45 min)

- `POST /api/tasks/bulk` with `{ids: [...], status?|assignee_id?}`, guarded by
  `require("lead","admin")`
- one `tx()` around the loop; `_event()` per task so history stays truthful
- checkboxes on board rows and a sticky action bar

### H. Board search and filters (25 min) — the cheapest win

All tasks are already on the client. Filter in memory in `VIEWS.board` (~line 1049); no API
change, no migration, no seed change. Zero risk.

---

## 5. Wiring the change into the demo and into slide 6

**Demo:** add one entry to `DEMO_STEPS` in `static/app.js` (line 2074). Every step is a real
API call, so the new feature is demonstrated from the same "Judge demo" page the panel already
saw — no new navigation, no fumbling.

**Slide 6, four bullets:**

1. *What you asked for* — their words, not yours.
2. *What we built* — one line, and the screen it lives on.
3. *How it works* — one line: what it touches, what it does not.
4. *What we chose not to do, and why* — this is the bullet that reads as engineering judgement.

Then one screenshot, taken **after** the change, annotated with the elapsed time
("asked 14:10 · live 14:52").

---

## 6. Prep before 5 December — do this instead of more features

- [ ] Branch `finale` off `main`, clean working tree, no stashes
- [ ] `docker compose build` warmed so the image is cached; `docker compose up -d` verified
- [ ] `ollama pull qwen3.5:4b-q4_K_M`, then one throwaway question so the model is resident in RAM
      (first answer 10-70 s cold, under 3 s warm). See `docs/LOCAL_MODEL.md` - the 3B refused
      five of six SOP questions the documents answer; the 4B answered six of six.
- [ ] `nvidia-smi --query-gpu=memory.used --format=csv` shows ~3.9 GB while answering. **0 MiB means
      Ollama is on the Radeon iGPU** - set `HIP_VISIBLE_DEVICES=-1` / `ROCR_VISIBLE_DEVICES=-1`
      and restart it; the RTX 4050 does 51 tok/s against the iGPU's 21.
- [ ] **Re-seed on the morning, then take the pristine copy.** Deadlines are seeded relative to
      the moment of seeding, so a database seeded days earlier goes stale: the copy from 27 Nov
      showed 78 overdue and 0 due today by 2 Dec. A fresh seed is deterministic
      (`random.Random(5)`) and gives 121 tasks, 13 overdue, 28 due today, 20 people, 2 over the
      line. Delete `data\leaddesk.db*`, start once with `SEED_DEMO=1`, then
      `Copy-Item data\leaddesk.db data\leaddesk.pristine.db` — restore with a copy, never a
      reseed, if a demo goes wrong
- [ ] Run §3 once on a throwaway branch and **time it**. If it takes 50 minutes, you have a
      planning problem now rather than a demo problem later
- [ ] Confirm the app works with Wi-Fi off (`index.html` has no CDN references — keep it that way)
- [ ] Deck pre-built with slide 6 as an empty shell, so the round is filling four bullets.
      Rebuild with `python scripts/build_deck.py` (8 slides, speaker notes) and re-export to check
      the layout; screenshots come from `python scripts/capture_screens.py` against a running app,
      so refresh them after a re-seed or any UI change
- [ ] Print §2 and §3 on one page
- [ ] Decide the three roles: intake talker, coder, deck owner

---

## 7. Traps

- **No new pip packages.** Venue Wi-Fi, build time, and the offline requirement all argue against it.
- **Do not touch `auth.py`, `crypto.py`, `audit_log`.** They are the differentiators, and a break
  there takes the whole demo down with it.
- **Do not refactor, rename, or tidy.** Nothing costs more minutes for less score.
- **Do not reset the database mid-demo.** Use the pristine copy.
- **Do not run the full 60-test suite as a gate.** `tests/test_smoke.py` plus a click-through is
  enough; the full suite is 2 minutes you may want at the end.
- **Do not let the deck owner write code, or the coder write the deck.** Both halves fail when
  one person tries to do both under a clock.
- **One commit at the end**, message naming the change, so the panel can see it landed.

---

## 8. The last 20 minutes

1. Fresh browser profile, no cache, no old session — log in as `lead`, click the changed screen.
2. Re-run the "System proof" evaluation once so slide 5's numbers are current, not stale.
3. Screenshot into slide 6.
4. Say the sentence out loud once:
   > "You asked for X. Here it is on screen. It took us N minutes, it touches these two files,
   > and here is what we did not build yet."
5. Stop. Do not add a sixth thing.

---

## Appendix — where everything lives

| Concern | File |
|---|---|
| Task board, workload, submissions | `app/tasks.py`, `static/app.js` `VIEWS.board` |
| SOP upload, retrieval, answer gate | `app/sop.py`, `VIEWS.sops`, `VIEWS.assistant` |
| Needs-lead queue | `app/sop.py` question endpoints, `VIEWS` needs-lead |
| Schema and guarded migrations | `app/db.py` (`CREATE TABLE` ~80–380, `init_db()` ~384) |
| Demo data | `app/seed.py` |
| Impact and proof numbers | `app/impact.py`, `VIEWS.proof` |
| Scheduler (reminders, ticks) | `app/main.py:101` |
| Mail (with outbox fallback) | `app/mailer.py` |
| Judge demo steps | `static/app.js` `DEMO_STEPS` (line 2074) |
| Roles and permissions | `app/auth.py` `require()`, `NAV`/`HOME` in `app.js` |
