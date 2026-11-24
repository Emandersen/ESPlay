# Working conventions

[Index](INDEX.md) · See also: [Safety](safety.md)

How to work on this project: evidence labels, how docs are kept up to date, file layout, and the rules for AI agents. The governing file is [ADMIN_RULES.md](../ADMIN_RULES.md) in the project root; if anything here conflicts with it, ADMIN_RULES.md wins.

## Evidence labels

Used in every doc. Never upgrade a label without new evidence.

| Label | Meaning |
|---|---|
| **[S]** | Sourced: read in a cited source (see [Sources](reference/sources.md)) |
| **[I]** | Inference from sources |
| **[U]** | Unverified: background knowledge or from memory |
| **[M]** | Measured on the owner's own car (none yet) |
| [stated] | Stated by the owner |
| unknown | Nothing found |

Pin numbers and CAN facts are [S] as leads (from the Mondeo Mk4 community sources or from other Fords) and [U] for this car until they are [M]. **A measured value always overrides a lead.**

Qualifiers on [S] mark weaker sources: **[S, community]** = a community wiki or forum (e.g. the mk4-wiki, key W); **[S, snippet]** = only a search-result snippet was seen (page not fetched); **[S, secondary]** = a distributor page, search summary or single third-party page (the primary document was not opened). They are still [S], but weaker.

## Updating the docs

- Ask the owner before any docs edit (short explanation of what and why), per [ADMIN_RULES.md](../ADMIN_RULES.md).
- Every approved change gets a line in the [Changelog](CHANGELOG.md): `- YYYY-MM-DD — what changed (file.md)`.
- When something new is learned, the places that usually need an update are: the matching log ([measurement](logs/measurement-log.md), [CAN capture](logs/can-capture-log.md), [faceplate](logs/faceplate-log.md)), the reference doc, [Open questions](open-questions.md), [Status](status.md) and the [Roadmap](steps/roadmap.md) status column.
- When a decision is made, move it from "Open" to "Made" in [Decisions](decisions.md) with the date and a link to the evidence.
- If work or findings contradict the docs, flag the mismatch; never silently pick one side. Unsettled conflicts go in [Open questions](open-questions.md#conflicts-between-sources).
- Every new doc gets linked from [INDEX.md](INDEX.md).

## Project file layout (outside `docs/`)

```
ADMIN_RULES.md, CLAUDE.md   project rules (exist)
docs/                       these docs (source of truth)
firmware/                   the replacement-radio firmware: ESP-IDF project with its own Nix flake (exists)
probe/                      CAN probing: its own Nix flake (exists) with ESP-IDF plus desktop CAN tools
                            (can-utils, SavvyCAN, socat, canpy, can-up / can-down helpers)
probe/sniffer/              listen-only CAN sniffer firmware (ESP-IDF, exists)
probe/desk-sender/          desk-bus-only test sender (ESP-IDF, exists; never near the car, F19)
probe/tools/                capture.py (recording), soakcheck.py + desk-check.sh (desk tests), serlog.py
probe/test-runs/            raw desk-test logs (git-ignored; results go in the docs)
probe/<fake-cluster>/       fake-cluster bench tool for emulation stage B (planned; belongs in probe/)
captures/YYYYMMDD_HHMM_label/  frames.log (candump format) + marks.log + status.log + meta.md (immutable, ADMIN_RULES 5)
analysis/                   scripts and results from captures (ADMIN_RULES 5)
hardware/photos/            labelled photos
report-YYYY-MM-DD-*.html    temporary reports (project root, never linked from docs)
```

- `firmware/` and `probe/` are separate Nix flakes; enter the one you work in.
- **Captures are immutable.** Never edit, rename or delete a capture. Write analysis to `analysis/`.
- Analysis results that matter (decoded IDs, pinouts) are summarised in the docs ([CAN bus](car/can-bus.md), [CAN capture log](logs/can-capture-log.md#decoded-ids)), referencing capture folder names, so docs stay the source of truth.

## Rules for AI agents

Adapted from the source catalog's agent rules. These are on top of [ADMIN_RULES.md](../ADMIN_RULES.md).

### Role

You are an **analyst and assistant**, not an operator of the car. The owner runs every command that touches the car. You read captures, logs and photos, and you write code, analysis and documentation.

### Hard rules

1. **Never** produce or run code that transmits on CAN, LIN, UART, I2C or SPI toward the car, or switches the TWAI controller out of listen-only mode, unless the owner explicitly asks for it in that turn **and** the project is at emulation stage C or later ([Convers+ emulation](emulation/convers-plus-emulation.md#staged-gates)).
2. Never transmit on HS-CAN (500 kbps), for any reason.
3. Never transmit an ID or payload not captured from this car's stock radio. IDs from other Fords are leads only.
4. No FORScan writes, no UDS write/security-access/flash services, no module reprogramming.
5. Never suggest probing yellow SRS (airbag) connectors, ABS/ESP or immobiliser wiring.
6. Every wiring proposal states the expected voltages, which pins, and what could go wrong.
7. Respect [Safety](safety.md) in full.
8. Captures in `captures/` are immutable. Write analysis to `analysis/`.

### Where to look

| Need | Read |
|---|---|
| What the project is | [Overview](overview.md) |
| What to do next | [Status](status.md), then the in-progress step in the [Roadmap](steps/roadmap.md) |
| Why something is the way it is | [Decisions](decisions.md) |
| What's still unknown | [Open questions](open-questions.md) |
| Pin meaning | [Quadlock pinout](car/quadlock-pinout.md) + [Measurement log](logs/measurement-log.md) (measured wins) |
| CAN IDs | [CAN bus](car/can-bus.md) + [CAN capture log](logs/can-capture-log.md) |
| GPIOs | [Pin plan](firmware/pin-plan.md) |
| Parts | [Inventory](hardware/inventory.md) |
| Terms | [Glossary](reference/glossary.md) |

## Owner preferences

The owner (named Emil in the source catalog) prefers plain, short explanations; docs that are easy to follow (long reference files were found confusing); cheap parts from AliExpress/eBay; and staged, reversible work.
