---
name: aura-tokens
description: Translate brand values to typed design tokens, semantic aliases, CSS variables or another project format. Validate references, scopes and implementation drift.
---

# Aura · Design tokens

Start with consumers. Inspect the target codebase, token dialect, theme mechanism and naming conventions. Reuse them unless conversion is requested. Determine whether the caller needs an exploratory file, a migration or an approved-only handoff. Preserve source fidelity and make unsupported values explicit.

## Define the dependency tree

- Separate concrete values, semantic roles and component-specific aliases. A hue can be fixed while a role changes by theme. Preserve units, font order, numeric line heights, alpha, color spaces and breakpoint scope. A bare number cannot stand for an unspecified length.
- Match each decision to its source, status, adoption scope and intended consumer. Document aliases as references, not repeated raw values. Do not infer approval from a matching hex code.
- Keep rejected alternatives outside the live graph. Follow every dependency before treating a semantic role as approved. Surface cycles, missing references, case or normalized-name collisions and type changes. Keep incompatible wide-gamut, print, composite or conditional tokens in the source with an explicit conversion decision.

For the main Aura record use `scripts/aura.py build` from the core folder with `--mode review` for exploration or `--mode approved` for a scoped handoff. Consult `aura/references/memory.md`. If working alone, generate the project's own format. For a new interchange file use the [DTCG format](https://www.designtokens.org/tr/2025.10/format/) and [color module](https://www.designtokens.org/tr/2025.10/color/) where supported. State the implemented subset. Never imply that resolving a handful of aliases validates the full standard.

## Prove the round trip

Parse the output independently. Resolve direct and transitive references. Change one primitive on an isolated copy and verify connected roles change and unrelated roles remain stable. Render a small specimen using the actual exported variables, inspect computed values and check contrast in the states where roles meet. Test fallback type and long strings. Compare old and new consumers before removing a renamed token.

Deliver source values, requested CSS or native outputs, an alias or migration map and checks. Record exclusions and decision gaps. Keep the current production files intact until asked to apply the change.
