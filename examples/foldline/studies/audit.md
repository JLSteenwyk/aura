# Counter audit • Foldline

**One change before proofing.** The collection number 018 on the pickup slip uses coral `#FC5B42`. Change only the number to the counter role `counter.badge`, which resolves to pine `#0C3F32`. Keep the stock and measurements unchanged. View the [counter kit](../handoff/index.html) and the correction on page 07 of the [manual](../manual.html).

The [project record](../brand.json) simulates the owner's decisions for this exercise. The scope is `counter`, edition 2. All four [sample observations](../counter.json) are test inputs. No customer files were examined.

| Observation | Basis | Decision |
| --- | --- | --- |
| Pickup number in coral | An exact source value contradicts the `pickup` decision, which uses the approved primary ink. | **Change** to pine. The screen pairing against oat rises from 2.89 to 1 to 10.93 to 1. Recheck on the actual stock. |
| Oat stock | Source value `#FFF5DF` matches `role.surface` selected in `identity`. | **Keep.** The digital value is confirmed for this example. |
| Pine sample in a JPEG | Approximate `#0D3E34` differs slightly from the master. Compression and color handling can change pixels. | **Unverified.** Obtain the source value before claiming drift. |
| Old announcement in blue | The observed value matches the archive record but has no approval for this use. | **Unverified.** Keep blue out of the contractor files. |

The counter inherits 14 project values and adds one local choice. The audit samples three of those approved roles, one approximately. The other 12 approved roles were outside the sample. The [full report](findings.json) lists them. This is not a verdict on the whole identity.

## Reproduce

From the Aura root, use a fresh destination. The first command deliberately exits 1 with the findings above. The build uses the same record, with approved decisions only.

```sh
python3 skills/aura/scripts/aura.py audit examples/foldline/brand.json examples/foldline/counter.json --scope counter
python3 skills/aura/scripts/aura.py build examples/foldline/brand.json --mode approved --scope counter --out counter-proof
```

[Counter kit archive](../delivery/kit.zip) · [File inventory](../delivery/files.json) · [Placement guide](../handoff/index.html)

The digital proof uses the counter decision. Before a real print run, confirm the identifier length, read the longest number at the pickup distance and inspect the paper.
