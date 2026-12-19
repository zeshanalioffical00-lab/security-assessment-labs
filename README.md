# Security assessment labs

Four offline Python projects follow a fictional report-sharing service from access design through evidence review. Each can run independently. All identities, policies and observations are synthetic.

| Project | Decision | Inspect the output |
| --- | --- | --- |
| [01 · API authorization](access.py) | Who can edit or approve a report? | [192 decisions](matrix.json) |
| [02 · Session lifecycle](sessions.py) | Which sessions survive a reset? | [Event trace](trace.json) |
| [03 · Cloud storage release gate](storage.py) | Does the design meet storage policy? | [12 decisions](decisions.json) |
| [04 · Control evidence review](evidence.py) | Which claims have current support? | [Review queue](coverage.json) |

## Run the labs

Use Python 3.10+ in this directory. No dependencies, credentials or network access are needed.

```sh
python -m unittest -v test_labs
python access.py
python sessions.py
python evidence.py review.json
python storage.py design.json
```

The final command intentionally exits with status 1 for the blocked example. The [22 automated tests](test_labs.py) check policy decisions and reproduce all four saved outputs. Run one group with, for example, `python -m unittest test_labs.Sessions`.

## 01 · API authorization matrix

**Policy.** A report belongs to one tenant. Authors can read their own reports and edit drafts. Reviewers can read reports within their tenant and approve another person's draft. Locked reports are read-only. A disabled account has no access.

**Method.** Combine three roles, two tenants, two identities, two account states, two lock states and four actions. Compare every result with an independently written list of permitted combinations.

**Result.** Eight combinations are allowed and 184 denied. A reviewer named Jo can read Jo's own draft but cannot approve it. The same name in another tenant grants no rights. These counts describe the model, not measured API traffic.

## 02 · Session lifecycle

The model uses integer minutes and sequential labels for reproducible unit tests. These labels must never be used as real credentials. Idle expiry is 10 minutes and maximum lifetime is 30 minutes, including across rotation.

At minute 3 the original label stops working. A reset at minute 5 ends both of Jo's sessions while Lee stays signed in. At minute 15 Lee reaches the exact idle limit. The test suite also checks logout, clock reversal and absolute expiry.

## 03 · Cloud storage release gate

[Input design](design.json) uses a vendor-neutral schema. Each resource needs a unique name and four Boolean fields. The gate requires private reads, encryption, access logging and version history. Missing or mistyped values are unknown. Unknown and failed controls block release. An exception needs an owner, a reason and an inclusive expiry date.

**Decision at 19 December 2026.** Nine checks pass. Restrict public reads on receipts and provide evidence for audit logging. Archive version history has a temporary exception through 22 December. It becomes a failure on 23 December unless resolved. The tool reads declarations only and cannot establish deployed cloud state.

**Reproduce a clean run.** Copy design.json to clean.json. Set public to false and audit to true on receipts. Set versioned to true on archive and remove its exceptions. Run `python storage.py clean.json` and expect 12 passes with exit status 0.

## 04 · Control evidence review

[Input catalog and observations](review.json) use local identifiers. Latest observations take precedence. Same-day disagreements require review. Old passing evidence expires, while unresolved failures remain visible.

| Control | Disposition | Reviewer action |
| --- | --- | --- |
| ACCESS | Supported | Retain A1 |
| SESSION | Stale | Request a fresh observation |
| STORAGE | Failed | Obtain a new result after remediation |
| LOGGING | Conflict | Reconcile L1 and L2 before sign-off |
| RECOVERY | Missing | Assign a recovery exercise |

The [Gemara audit model](https://gemara.openssf.org/model/07.4-Layer-7) informed the distinction between an observation and a review decision. This exercise uses a custom schema and does not claim Gemara compatibility or certification. The fixture is independent of the other three outputs.

## Scope and authorship

AI-assisted portfolio exercises. The models do not test live applications or prove deployed security. For an example of tracking fixes across two assessment exports, see the separate [Pentest Retest Tracker](https://github.com/zeshanalioffical00-lab/pentest-retest-tracker).
