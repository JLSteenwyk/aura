# Brand memory

This is a local file convention. It works across sessions when the project is available and a skill reads it. It does not install a background service or send private work elsewhere.

Use a client's existing system where one exists. For a new reusable brand, keep **one subject per folder**. The optional interchange record below supports a precise chain from source through choice to applied value. Short interviews and one-off assets can use plain language. Do not fill a form for its own sake.

## Resume or revise

1. Read `brand.json`, the human brief, prior decisions, active assets and the actual request. Check that the subject and edition match. If a generated summary disagrees, inspect the record and the underlying authority. Do not merge unrelated brands.
2. Preserve the prior edition before a change. Capture the request and its scope. Mark ideas still under discussion as proposals. A yes to a direction does not automatically approve every type size or a release. Do not record silence, an agent recommendation, a stakeholder hypothesis or sample data as a user decision.
3. When the owner explicitly approves exact choices, append the decision with its date, source and scope. Bind only the relevant values. Retire an invalidated approval in the next edition and preserve what it used to cover. Record any surviving values in a new entry with genuine supporting evidence. Never silently rewrite approved snapshots to make validation pass.
4. Compare editions, identify dependent applications, regenerate the requested outputs, inspect them and report the changes. Keep earlier versions out of live token files and rejected routes out of the active artwork.

## Record format

Start with `python scripts/aura.py init /path/to/project --id foldline --name Foldline` from the main skill folder. Use a new location. [A complete fictional record](../assets/example.json) shows the actual shape, including one scoped approval. [Commands](tools.md) describe the workflow. Tools require Python 3.10 or later.

Top-level `format` is `aura/1`. Keep `id` stable across editions. Use lowercase ASCII with internal hyphens and numbers, beginning with a letter. Use strings for `name` and `edition`. Dates are calendar dates formatted YYYY-MM-DD.

| Field | Contents |
| --- | --- |
| `brief` | Optional strings `audience`, `encounter`, `promise`, `proof`. Optional text lists `constraints`, `avoid`, `applications`, `questions`. Leave unknowns open. |
| `sources` | Named objects with `kind`, `locator`, `date` and optional `note`. Use `owner`, `guide`, `website`, `asset`, `study`, `reference` or `hypothesis`. Include the real page, scope or file location. `reference` is inspiration only. |
| `tokens` | Current values keyed by dotted path. Every entry needs `type`, `value`, `origin`, `source` ID and `use`. Describe its actual placement. Origins are `published`, `supplied`, `observed`, `inferred` and `proposed`. Keep origin unchanged after approval. |
| `decisions` | List of entries with `id`, `source` ID, `scope`, `on` date, `state`, `note` and optional `values`. The note says what changed, who decided and why. Use `pending`, `approved`, `declined` or `retired`. Approval and rejection need owner evidence. |
| `pairs` | List of intended simultaneous color uses. Each needs `id`, `fg` and `bg` token paths, `role` of `text`, `large` or `graphic` and `use`. Omit untested image-based or composited states and identify them elsewhere. |
| `assets` | Map names to `source` ID, `location`, `usage` and `sharing` of `include`, `link` or `restricted`. For inclusion, use a path inside the project and a lower-case `sha256` digest. Only mark for inclusion with permission. Inclusion validates local identity, it does not distribute the file. |

**Scoped decisions.** The special scope `project` applies everywhere. A scope such as `counter` adds choices only for that context. It does not override or subtract project choices. Give variants distinct role paths. An approval's `values` maps each chosen path to an exact raw snapshot with `type` and `value`. An empty map binds no tokens. A declined snapshot may remain in history but not active with the same value. Check the owner's intent independently. This is a local consistency check, not proof of consent.

```json
{
  "id": "counter-rule",
  "source": "desk",
  "on": "2026-12-11",
  "scope": "counter",
  "state": "approved",
  "note": "The fictional studio chose pine for numbered pickup labels.",
  "values": {
    "counter.badge": {"type":"color","value":"{role.ink}"}
  }
}
```

## Token subset

A literal color is opaque sRGB `#RRGGBB`. A dimension is an object such as `{"value":8,"unit":"px"}` using px or rem. A duration uses ms or s. A `number` is unitless. A numeric `fontWeight` spans 1 through 1000. A `fontFamily` is one family or an ordered array of separate family names. A whole typed value can alias another token with `"{role.ink}"`. Use lowercase dotted names and avoid collisions after converting dots to hyphens.

The export is a limited [DTCG 2025.10](https://www.designtokens.org/tr/2025.10/format/) style output with [sRGB color objects](https://www.designtokens.org/tr/2025.10/color/) and CSS properties. It is not a general DTCG importer, resolver or full validator. It does not support arbitrary expressions, composite types, automatic environment switching, alpha or print conversions. Preserve richer project data in its native format.

**Review** contains all active values, including candidates. Its internal notes can include private source locations. **Approved** includes only values bound to an explicit owner decision for the effective scope, including all alias dependencies. It rejects a failing declared pair among included tokens. Pairs outside that subset are excluded and counted. Never treat an empty list of checks as a pass. Inspect any omissions before delivery. Check the output against the rendered artifact and review the approved descriptions for private details.
