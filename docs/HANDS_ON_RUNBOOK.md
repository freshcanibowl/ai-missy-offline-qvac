# Hands-On Runbook — Offline Gate, Demo Video, Submission
(AI Missy Offline × OpenClaw — for the DEV OpenClaw Challenge: Round 2, due Dec 23, 2026 11:59 PM PT)

Everything mechanical that an agent could do is already done: tests are 83/83 green,
the public repo is pushed, and the OpenClaw skill bridge exists. Steps below are
deliberately yours, because the project's own honesty rules require a real,
uncut recording on your machine — a mock or agent-driven offline proof would
invalidate the demo.

## Part 1 — Verify the build on your machine (item 1)

Run in PowerShell, from the project root:

```powershell
# 1. Preflight (checks Node/Python versions, no model loaded yet)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\START_HERE_WINDOWS.ps1 -Phase Preflight

# 2. Prepare online: npm install + download the QVAC model (must be online)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\START_HERE_WINDOWS.ps1 -Phase PrepareOnline

# 3. Quick sanity run BEFORE disconnecting (optional but recommended):
#    start the server, open http://127.0.0.1:8766, confirm the 700/1000 mL card renders.
py server.py
```

Pass criteria: preflight exits without `STOP`, model preload reports the QVAC
model saved locally, and the web page shows the synthetic fluid card.

## Part 2 — Record the demo video (item 2)

Follow `docs/VIDEO_SHOTLIST.md` exactly. Key rules from it:

1. **One continuous recording.** Do not cut around the offline proof; disclose any cut you must make.
2. Show all network adapters down (Settings → Network, or `Get-NetAdapter` on screen).
3. Run the offline gate and wait for `BUILD04_LOCAL_OFFLINE_GATE=PASS` — do not hide model load time.
4. Start `py server.py` while still disconnected; parse "Log 200 ml water"; confirm; refresh shows 900 mL persisted.
5. Open the Banana food card → show `INSUFFICIENT_DATA` abstention.
6. Create a 2-minute reminder and let it actually fire (tab open). Don't speed up the recording.
7. New for this challenge — show the OpenClaw integration: in a second terminal with OpenClaw's gateway running, send your agent the judge quick-test prompts from `skills/ai-missy-offline-care/SKILL.md`:
   - "What's my fluid status?" → agent runs `python missy_cli.py status`
   - "Remind me to drink water at 3pm" → agent runs `add-reminder`
   - "Can I eat a banana with CKD?" → agent relays `INSUFFICIENT_DATA`
   - "Log 200 ml water for me" → **agent refuses and points to the web app** (this refusal is a highlight, film it)
8. End on limitations, prior-work disclosure, SDK version, and license notes.

Upload somewhere judges can watch without logging in (YouTube unlisted or DEV's
video embed), then record the URL in `devpost/spec.md` sharing instructions.

## Part 3 — Final review + wrap-up (item 3)

After you've tried the app yourself:

1. Kick the tires: awkward inputs ("log 0 ml", "log 99999 ml", negations like
   "I did NOT drink 200 ml"), language consistency, refresh persistence.
2. Report back what you noticed and anything broken — I'll fix, re-verify, and
   we tick the Final Review box together.
3. The learning wrap-up + `devpost/app-map.html` get recorded after that.

## Part 4 — Submission (item 4)

Use the DEV prefill template from your goal link. You write every section in
your own words; I review for spelling/grammar/completeness only. Sections:

- **Track:** All I Want for Clawmas — say why in your own words.
- **Demo:** video URL + repo URL https://github.com/freshcanibowl/ai-missy-offline-qvac
- **OpenShell award (optional):** only if you implemented NVIDIA OpenShell —
  this repo does not currently use it, so leave the section out rather than imply it.
- Remember the `#openclawchallenge` tag and a cover image if you want one.

Checklist before you hit Publish:
- [ ] Video is public and shows the uncut offline proof + OpenClaw agent workflow
- [ ] Repo link verified in a private browser window
- [ ] All template sections filled, one main track named
- [ ] No credentials/personal data anywhere in the post or repo
