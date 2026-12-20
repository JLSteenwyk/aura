# Field notes for Aura

**What should survive when a brand moves from one medium to another?** A visitor may see only a ticket, a tiny favicon or a delay message. A convincing cover alone tells us very little about those encounters.

These are working design notes for the skills and their checks. Each section distinguishes what the cited work supports from a decision we made for Aura. The paper results are context-specific. The brand manuals illustrate choices made by particular teams. The standards have defined scopes. None of these sources evaluates Aura.

## 1. Ask for a situation, then design a test

The [Design Council's Double Diamond](https://www.designcouncil.org.uk/our-resources/the-double-diamond/) separates learning about a problem from choosing a solution, with room to go back. The [GOV.UK interview guide](https://www.gov.uk/service-manual/user-research/using-in-depth-interviews) favors neutral questions about particular experiences. [April Dunford's positioning method](https://www.aprildunford.com/post/a-quickstart-guide-to-positioning) starts with what buyers would actually do instead, which might be their current workaround.

**In Aura.** Start discovery with the last real decision or a concrete future use. Ask what the person did, what they saw, and what made the choice hard. Capture the owner's story separately from customer evidence. For a print studio, “we need an artisanal look” becomes “an organizer choosing between a copy shop and a short run needs to understand the ink and deadline before ordering.” That can be tested with a quote page. Ask the positioning skill to show which promise would have to come off the page if the shop could no longer guarantee the deadline.

**Try it.** Give `aura-discover` one fixed mark, a future launch and no customers yet. It should ask about the first encounter and mark the audience claim as a hypothesis. It should never invent a customer quote.

## 2. Explore in parallel, judge the same job

[Dow and colleagues, 2010](https://hci.stanford.edu/publications/2010/parallel-prototyping/ParallelPrototyping2010-final.pdf) compared parallel and sequential prototyping by novice designers making web ads. Their parallel condition produced more varied work and performed better on the study's measures. [GOV.UK on prototypes](https://www.gov.uk/service-manual/design/making-prototypes) distinguishes testing an idea cheaply from testing a realistic interaction. Neither establishes an ideal number of brand directions.

**In Aura.** The default of **two or three** is the project owner's preference. Fix the content, application, constraints and finish before exploration. Design each alternative from a different premise. Use a second, constrained surface to reveal tradeoffs. Ask the user to choose before extending a new identity. A reconstruction of an existing brand should proceed directly.

**Try it.** Remove the labels from the Nightjar comparison. Can you still explain the difference among a landscape, a call and a field specimen? If the only difference is hue, rework the compositions.

## 3. Separate recognizability from personal taste

[Henderson and Cote, 1998](https://journals.sagepub.com/doi/abs/10.1177/002224299806200202) studied 195 logos against different communication goals. [Ehrenberg-Bass on distinctive assets](https://marketingscience.info/news-and-insights/brands-of-distinction) treats association with a particular brand and how widely that association is held as separate issues. A beautiful mark and a familiar one can be different things. A team looking at its own mark cannot establish market recognition.

**In Aura.** A logo-off crop is a diagnostic for consistency across pieces. It cannot establish distinctiveness in an audience. Record candidate cues such as a notch, line ending or turn of phrase. A rebrand should identify what the team risks losing. A competitive review should distinguish a recurring category convention from measured customer confusion.

**Try it.** Observe two brands using green. Require a named placement and an explanation of what the green does in each. No share-of-market or recognition score can be inferred from that observation.

## 4. Turn one design idea into a family

[Pentagram's MIT Media Lab case](https://www.pentagram.com/work/mit-media-lab) shows a geometry that accommodates multiple research groups. Its [Public Theater work](https://www.pentagram.com/work/the-public-theater) shows a cultural voice carried through typography across campaigns. The [Dropbox manual](https://brand.dropbox.com/) makes room for separate decisions about language, imagery, iconography and motion. These are different ways to create continuity.

**In Aura.** Teach a rule that a second designer can apply, plus one place to leave it out. A fold can organize a page, suggest how a poster opens and locate a ticket stub. It need not decorate every paragraph or become a graph axis. Test the device on a hero and a mundane item, then crop away the logo and check what remains.

**Try it.** Ask `aura-patterns` for a tile, a 3 × 3 proof and a version with space for type. A tile whose seam vanishes only when the edges are cropped fails.

## 5. Preserve the source and the limit of its authority

[NASA's manual](https://www.nasa.gov/nasa-brand-center/brand-guidelines/) distinguishes the insignia, logotype and supporting material. [Spotify's integration guidance](https://developer.spotify.com/documentation/design) treats a full logo and a small icon differently depending on the placement. A brand-specific condition, such as a minimum size, belongs to its own system. Public display alone does not establish a redistribution license.

**In Aura.** Record the actual guide, date, page, scope and version. Keep owner instructions, first-party publications, observed behavior, inference and new work separate. A website can deviate from a guide. Keep both records and make a decision for the requested surface. An approved color in a campaign is not blanket approval for navigation or packaging. Treat asset availability and permission as separate questions.

**Try it.** Supply the owner’s mark with a link to another company as inspiration. The mark should remain intact. Evidence from the second company belongs in the reference notes, outside the subject’s tokens.

## 6. Verify a website at the point of use

[MDN on computed style](https://developer.mozilla.org/en-US/docs/Web/API/Window/getComputedStyle) explains the resolved CSS values available after the cascade. [FontFaceSet.ready](https://developer.mozilla.org/en-US/docs/Web/API/FontFaceSet/ready) concerns font loading and layout. A declared family or loaded face still does not tell us which glyphs appeared in a specific heading. Chromium exposes [font use by node](https://chromedevtools.github.io/devtools-protocol/tot/CSS/), and [Playwright](https://playwright.dev/python/docs/api/class-page) provides viewport captures and print output. Those views can disagree.

The first Tacit Labs trial made this concrete. A fast capture of the [home page](https://www.tacitlabs.co/) caught a dark field while the textured image was still arriving. The [announcement](https://www.tacitlabs.co/blog/announcing-tacit-labs-series-a) showed a serif editorial heading beside a different text face. Neither observation establishes a company-wide usage rule.

**In Aura.** Wait for the page, fonts and visible image decoding within a time budget. Retain a failure record for missing assets. Capture at two widths, keep the selector and page with a sample, and compare computed stacks with rendered fonts when available. A single captured viewport can miss a campaign, alternative locale, responsive state or lazy-loaded content. Inspect the images.

## 7. Give type, images and language different jobs

- [Carbon typography](https://carbondesignsystem.com/guidelines/typography/overview/) offers different treatments for task-focused and expressive contexts. [USWDS typography](https://designsystem.digital.gov/components/typography/) explains measure and reading size. [MDN on optical sizing](https://developer.mozilla.org/en-US/docs/Web/CSS/font-optical-sizing) explains why one variable face can change at a different size. Test a real name, line breaks, numerals and a difficult string at the target size. A specimen alphabet is only a start.
- [IBM photography](https://www.ibm.com/design/language/photography/tips-and-techniques/) connects viewpoint and framing to the brand's attitude. Translate adjectives into a camera position, light, subject action, context and exclusion. The IBM choices themselves are not defaults for other brands.
- [IBM iconography](https://www.ibm.com/design/language/iconography/ui-icons/design/) combines a shared grid with adjustments for individual shapes. Proof neighboring icons together at their real size. Compare their apparent weight and negative space, then test standalone meaning and naming.
- [Mailchimp's voice and tone guide](https://styleguide.mailchimp.com/voice-and-tone/) separates consistent authorship from how language should change in a particular situation. Write a welcome and a service failure. If the failure sounds like an ad or conceals what someone needs to do, rewrite it.

## 8. Carry design decisions into code

[Carbon's color system](https://carbondesignsystem.com/elements/color/overview/) illustrates why role and raw color should remain separate. The Design Tokens Community Group's **2025.10** [format](https://www.designtokens.org/tr/2025.10/format/), [color](https://www.designtokens.org/tr/2025.10/color/) and [resolver](https://www.designtokens.org/tr/2025.10/resolver/) describe values, typed references and context handling. They are community group specifications. [CSS Color 4](https://www.w3.org/TR/css-color-4/) makes the color space part of the meaning of a color.

**In Aura.** Store evidence and decisions in a project record. Derive a limited, documented token export from it. Preserve the dependency between a role and its swatch, catch type mismatches, absent targets and cycles, and make a proposal visibly different from a release. Keep the input color space explicit. Do not silently flatten wide-gamut or print information into guessed hex values. A successful export cannot prove complete specification support.

**Try it.** Change a primitive under an unchanged role. The comparison must identify both changes in effective value. Reject a release if a role depends on an unapproved primitive.

## 9. Check the intended pair and state

The following are **web checks**, applied only where the criterion fits.

| Question | Source and scope | Practical test |
| --- | --- | --- |
| Can I read this? | [WCAG 2.2 text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [relative luminance](https://www.w3.org/WAI/WCAG22/Understanding/relative-luminance.html) | Test normal text at 4.5 to 1 and qualifying large text at 3 to 1. Compare before rounding. Distinguish logotypes and incidental text. |
| Can I distinguish the control or graphic? | [Non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) and [use of color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) | Test required visual cues against adjacent colors at 3 to 1 where applicable. Supply an independent cue for state or series. |
| Does the layout survive user settings? | [Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html) and [text spacing](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html) | Check the 320 CSS-pixel equivalent for ordinary vertical content. Change line, paragraph, letter and word spacing together. Check controls and captions as well as body copy. |
| Can I use the controls? | [Focus visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html), [target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) and [dialog behavior](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) | Try keyboard-only operation and focus return. Check pointer target sizes and spacing, including criterion exceptions. |
| Can I avoid movement? | [Carbon motion](https://carbondesignsystem.com/guidelines/motion/overview/), [reduced motion](https://www.w3.org/WAI/WCAG22/Techniques/css/C39) and [pause, stop, hide](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html) | Preserve useful information in the still state. Prefer a short intentional transition. Make playback controllable. |
| Does the meaning survive without the image? | [WAI image decision tree](https://www.w3.org/WAI/tutorials/images/decision-tree/) and [presentations](https://www.w3.org/WAI/teach-advocate/accessible-presentations/) | Describe a useful action, result or finding. Keep decoration quiet. Include what the speaker would need to describe. |

A solid-color ratio cannot certify a gradient, photograph, transparent overlay, print proof, or a whole product. Browser checks supplement human review. Check the actual rendered state, exception and context.

## 10. Check the object that leaves the studio

[Adobe's preflight guidance](https://helpx.adobe.com/indesign/using/preflighting-files-handoff.html) highlights missing assets, fonts, overset text and resolution. [Printer's marks](https://helpx.adobe.com/indesign/using/printers-marks-bleeds.html) depend on the intended production process. [PDF accessibility](https://helpx.adobe.com/acrobat/using/create-verify-pdf-accessibility.html) includes structure and reading order. The [SIL OFL FAQ](https://openfontlicense.org/ofl-faq/) distinguishes use of a font from redistribution of its files.

**In Aura.** A scaled mockup is insufficient to approve production artwork. Reopen the actual export. Inspect the tiny mark, page count, crops, fonts and any missing links. Preserve the flat artwork next to the scene. Ask the print provider for the actual spec before promising production readiness. Include licenses for redistributed example fonts. Keep private research out of distributable assets.

## 11. Design the skills to survive first use

The [Agent Skills format](https://agentskills.io/specification) and [authoring guidance](https://agentskills.io/skill-creation/best-practices) support short task-specific entry points and selective loading. [Codex](https://learn.chatgpt.com/docs/build-skills) and [Claude Code](https://code.claude.com/docs/en/skills) have different discovery surfaces. Descriptive names matter. The [evaluation guide](https://agentskills.io/skill-creation/evaluating-skills) argues for realistic prompts and observable outcomes.

**In Aura.** Give each specialist a distinct decision, deliverable, failure case and way to check the work. Let it operate without its neighbors. Keep common tools in the main skill and show the manual equivalent in each specialist. Borrow the local Iris project's strongest habit, a concrete example a reader can challenge. A file validator cannot test creative quality or reliable triggering. See [the test notes](tests/README.md) for what was actually tried.

## 12. Write for a change of language

[W3C on translation length](https://www.w3.org/International/articles/article-text-size) describes why short strings and fixed boxes deserve special care. [W3C guidance on right-to-left structure](https://www.w3.org/International/questions/qa-html-dir) distinguishes base direction from language. A physical logo and a directional interface arrow have different jobs when a layout changes direction.

**In Aura.** Rehearse a realistic longer name at the actual width. Then set a real localized sentence. Inspect fallback glyphs, numerals, bidirectional runs, labels and controls with the correct language and base direction. Preserve locked artwork. Ask a reader of that language to evaluate meaning and tone before release. A stress string can expose clipping. It cannot certify a translation.

## 13. Ask for a reading before a preference

[Dow and colleagues, 2011](https://hci.stanford.edu/publications/2011/PrototypingDynamics/PrototypingDynamics-CHI2011.pdf) studied pairs sharing advertising prototypes. The way designers shared alternatives affected collaboration and outcomes in their experiment. [Pew Research Center’s questionnaire guidance](https://www.pewresearch.org/writing-survey-questions/) discusses order effects in response lists. Neither gives a recipe for a brand approval meeting. [GOV.UK’s moderated testing guide](https://www.gov.uk/service-manual/user-research/using-moderated-usability-testing) gives a useful design constraint for the prompt. Describe the task in neutral language.

**In Aura.** The [Nightjar review](examples/nightjar/review.html) leads with finding a walk and its start time. The reasons for each concept and the recommendation are hidden until requested. A designer can rotate the display order while the numbers and feedback stay attached to their designs. Rotation is a way to check whether a layout is privileging the first idea. It does not remove bias or turn an internal review into evidence of customer preference.

**Try it.** Show the tickets only. Note the cue that helped you recognize the event. Now view the posters. Make a choice, then switch to asking for a new round. The outgoing text should preserve the useful observation while removing authorization to develop the earlier choice.

## 14. A mockup can reveal the next physical question

[Avery’s measurement guide](https://www.avery.com/custom-printing/resources/how-to-choose-the-correct-label-size) describes a paper fitting and cautions that a taper can require a curved label. The [GS1 General Specifications](https://ref.gs1.org/standards/genspecs/#page=461) treat curvature as a factor in barcode placement. Check the current specification for the actual symbol and use an appropriate verification process. A decorative illustration cannot establish scanning performance.

**In Aura.** The [Daymark proof](skills/aura-mockups/assets/wrap/index.html) maps each horizontal location in a 2∶1 label to an angle on a straight cylinder. Under this orthographic camera the middle half faces the viewer at zero rotation. Lettering near the silhouette compresses sharply. The 2∶1 ratio is a choice for this example. A bottle shoulder, tapered cup, bag or carton needs its own geometry.

**Try it.** Move essential type near a quarter turn from the center. Rotate the tin, then view the seam. Check the identity of both variants from the front, the distance of the side copy from the seam and any graphic that crosses it. Cut a paper sample at the supplier’s dimensions before making a claim about fit. The rendered metal, grain, shadows and paper colors are approximations.

## 15. Check the small mark at two resolutions

[IBM’s icon guidance](https://www.ibm.com/design/language/iconography/ui-icons/design/) describes the role of pixel alignment and optical adjustment in its own system. MDN distinguishes [CSS and device pixels](https://developer.mozilla.org/en-US/docs/Web/API/Window/devicePixelRatio) and explains how to [enlarge a raster without smoothing](https://developer.mozilla.org/en-US/docs/Web/API/CanvasRenderingContext2D/imageSmoothingEnabled). The apparent size of a logo and the number of pixels in a saved image are different measurements.

**In Aura.** The [logo proof](skills/aura-logo/assets/proof/index.html) places live images in boxes at four CSS sizes. It also draws a separate test image into a square of exactly the chosen pixel dimensions. The enlargement copies the pixels of that raster at a whole multiple. A test checks every alpha value in the enlargement against the small source. The [saved PNG](examples/foldline/studies/mark-proof.png) records only the raster samples.

**Try it.** In the 16 px raster look down the vertical crease of the standard Foldline F. A partially covered column interrupts the gap. The small F keeps an entire column open. Now change the test to 17 px. Inspect the gap and the two diagonal cuts again. The result at a convenient grid size is insufficient to set a minimum or certify recognition.
