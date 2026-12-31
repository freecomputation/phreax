# Trinity: Conversional Processing and the Preservation of Computational Identity Through Total Operating System Replacement

**by Free Computation**

*The Living System, Volume I* / Study 01, *The Handoff* / December 2026

[Download the book](the-living-system.pdf) · [Read with source listings](the-living-system.md) · [Read the manuscript](manuscript.md) · [Extract the kit](unpack.py)

Can every layer supporting one computation change while that particular execution continues? The [Ship of Theseus experiment](manuscript.md#the-ship-of-theseus-experiment) asks for a single physical machine, no conventional reboot, no application restart, no migration away and an independent record of useful progress. This working dissertation sets out the test. Whole-system replacement remains open.

## Further experiments

[Study 02 / The retiring service](retirement/README.md) tests process retirement, an unlinked input descriptor and recovery on either side of a completed append. Its seven Linux guest recordings are separate from the first volume. Check them with `make retirement`.

## Scope of the Volume I evidence

| Claim | Result | Inspect |
| --- | --- | --- |
| Does matching output prove identity? | One continuing execution and seven simulated restarts produced the same 32 replies at the same stipulated ticks. | [Histories and 12 controls](identity.json) |
| How far back must the fixed Trinity decision policy look? | Twenty complete input frames suffice for the full response at the cut. Nineteen can produce a 60-second scheduling error. | [Proof](manuscript.md#the-twenty-frame-bound) and [separating histories](manuscript.md#why-nineteen-can-fail) |
| Can the publisher reject a faulty replacement? | In memory, 30 cuts under four conditions produced all 3,840 expected positions. The original stayed current. | [Evidence](evidence.json) and [model](study01.py) |
| Does another implementation agree? | A separate binary evaluator checked 1,572,864 pairs of histories with one earlier bit. Four pairs differed at width 19. All agreed at width 20. | [Direct enumeration](audit.js) |
| What was unmeasured in Volume I? | Native worker timings, the full Linux procedure, live service retirement, application and kernel continuity on the X200. | [Field protocol](manuscript.md#the-next-physical-experiment) |

The first three objectives are [historical project reports](manuscript.md#what-the-earlier-experiments-establish). They concern guest preservation, bidirectional worker computation and a Linux guest replacement. The report includes two interrupted guest trials. This edition records no independent hardware reproduction, peer review or historical priority claim.

## Research objectives

- [01-07 / Computational continuity](manuscript.md#objectives-01-07--computational-continuity)
- [08-13 / Heterogeneous kernels](manuscript.md#objectives-08-13--heterogeneous-kernels)
- [14-19 / The proposed King kernel](manuscript.md#objectives-14-19--the-king-kernel)
- [20-25 / Recovery and integrity](manuscript.md#objectives-20-25--recovery-and-integrity)
- [26-30 / Continuous evolution](manuscript.md#objectives-26-30--continuous-evolution)
- [31-37 / Scientific verification](manuscript.md#objectives-31-37--scientific-verification)

## Reproduce the findings

Use an ordinary account at the repository root. The model requires Python 3.8 or later. The direct enumeration is an additional check using Node.js. Neither needs a running Trinity service, network access, a guest image or a graphical session.

```sh
make research
node research/audit.js
make book
```

`make research` runs the Python tests and compares the recomputed evidence and identity records against the two frozen JSON files. The authors used an in-memory Python interpreter and V8 for this edition. To repeat the Python model using a separately supplied Skulpt installation, run `node research/replay.js` from the root. That optional driver checks the handoff evidence only. See the [interpreter asset digests](manuscript.md#rebuilding-the-edition).

## Run the separate Linux experiment

```sh
./trinityctl convert
./trinityctl convert trial --fault wrong-delay
make handoff
```

The first command displays the plan. The second starts two disposable evaluators and changes one proposed delay. The original should supply output 26. The last command checks transport and all four interventions. To retain a machine-readable native result, use `python3 -I -B research/reproduce.py --native --json`. Timing data belong to the new run. Keep the original evidence files unchanged.

Only `./trinityctl convert observe` reads host conditions. It samples 32 times with five seconds between readings. No trial changes installed services, the desktop, boot entries or the kernel. The [Core guide](../docs/core.md#conversion-research) explains the limits of fallback.

## Rebuild from the PDF

Save the PDF and [unpack.py](unpack.py) in a new working directory. Review their provenance independently. Use a fresh destination.

```sh
python3 -I -B unpack.py --book the-living-system.pdf --into study
cd study
python3 -I -B research/reproduce.py
node research/audit.js
node research/book.js
node research/book.js --check
python3 -I -B research/unpack.py --check
```

The book embeds all 20 files needed for the research kit, including the 15 annotated listings. The extractor verifies file names, lengths and digests and never executes the extracted material. The Markdown edition contains uninterrupted source listings for manual review. The kit covers this study. It excludes the rest of Trinity, historical guest disks, the interpreter and the operating system.

## Record a reproduction

Identify the exact edition and source revision, environment, interpreter versions, commands, workload, observer and deviations. Retain failed and interrupted trials. Report the measured unit, the complete timing sequence and any gaps in observation. Separate an inconclusive result from a measured violation. Remove user data and machine identifiers from any shared record.

The [source notes](notes.json) explain what each named structure does and why it is present. When the source changes, update the relevant notes and rerun the experiments. Keep earlier evidence retrievable by revision. The builder refuses unannotated definitions. It never generates new expected results.
