# Completed: two deck-analysis workflows

Start at the [README quickstart](README.md#try-the-two-examples-first). The analyses use the [skill at `6945599`](https://github.com/ZisIsNotZis/ydkskill/tree/69455991d7fd49e8a253a7e2a10f2084758e3c19) as their methodological baseline; the example runners are provided in this revision.

| Workflow | Checkable result | Evidence boundary |
| --- | --- | --- |
| [Synthetic opening-hand comparison](examples/opening-swap/README.md) | One swap is the only tested option that meets ≥80% starter visibility and keeps ≥9 interaction slots. No swaps fail the first threshold; two swaps fail the second. | Exact enumeration of 658,008 five-card hands per candidate checks the formula for a synthetic 40-card list. Labels are not playable cards; the thresholds are study assumptions, not rules. |
| [KONAMI SD47 deck analysis](examples/sd47/README.md) | Official list: 40 Main, 10 Extra, 0 Side for the fixed boxed deck, excluding the five-card random pack. With Maiden already available, Sage can spend the same search on Effect Veiler instead; Prayers also needs a discard. | The count checker independently fetches the live publisher page; the reviewed snapshot hash is a comparison, not a claim that the page never changes. Read the linked card details for the analysis. No archived HTML or card assets are distributed. |

In the pre-publication check, both README commands exited 0, the zero- and two-swap controls exited 1 for their respective thresholds, and the live SD47 response matched the reviewed SHA-256. The links above describe how to repeat and interpret the checks.

Both paths use only Python's standard library. The source-dependent SD47 check requires working HTTPS to KONAMI. No tournament legality or banlist was certified, no optimal build or metagame conclusion was tested, and the full YGOPro-backed workflow was not exercised. [`ygoskill` Combo validation](https://github.com/ZisIsNotZis/ygoskill/blob/1208980/ygo/card/combo/validate/SKILL.md) evaluates a specified sequence, including materials, costs, timing and chains; these examples address which cards and roles to put in a deck and the resource tradeoffs that follow.
