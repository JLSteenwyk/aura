"""Editorial content for the Aura public site. Skill text lives in docs/catalog.js."""

STUDIO = "skills/aura-board/assets/studio/index.html"
WRAP = "skills/aura-mockups/assets/wrap/index.html"
PROOF = "skills/aura-logo/assets/proof/index.html"
TOOLS = [
    (
        "board",
        "Board Studio",
        "Compare three posters, edit an identity board and export the artwork.",
        STUDIO,
    ),
    (
        "brief",
        "Brief builder",
        "Describe a new idea, an existing identity or a site to study. Copy a tailored prompt.",
        "Start-here.html#brief",
    ),
    (
        "mark",
        "Logo test",
        "Check a mark at 16 pixels and inspect which details survive.",
        PROOF,
    ),
    (
        "wrap",
        "Label studio",
        "Wrap a flat label around a tin and turn it to inspect the seam.",
        WRAP,
    ),
]
ICONS = {
    k: '<svg viewBox="0 0 48 48" width="42" height="42" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true">'
    + v
    + "</svg>"
    for k, v in {
        "board": '<rect x="4" y="7" width="40" height="34" rx="3"/><path d="M4 24h40M20 7v17m9 0v17"/><circle fill="currentColor" cx="12" cy="16" r="3"/>',
        "brief": '<path d="M36 27v14H8V6h20M14 15h9M14 22h6M14 33h4M25 28l1-6L40 8l5 5-14 14zM36 12l5 5"/>',
        "mark": '<path d="M4 16V5h11m18 0h11v11M4 32v11h11m18 0h11V32"/><path d="m24 12 12 22H12z"/><circle fill="currentColor" cx="24" cy="26" r="2"/>',
        "wrap": '<ellipse cx="24" cy="10" rx="14" ry="5"/><path d="M10 10v27c0 7 28 7 28 0V10M10 21c0 7 28 7 28 0M10 31c0 7 28 7 28 0"/>',
    }.items()
}
STARTERS = [
    ("aura-discover", "I have a name and an idea"),
    ("aura-extract", "I want to study a website"),
    ("aura-board", "I need an identity board"),
    ("aura-guidelines", "I need guidelines for a team"),
    ("aura-book", "I want a full brand book"),
    ("aura-audit", "I want to check existing work"),
]
FAQ = [
    (
        "What is Aura?",
        "Aura is a collection of 28 open-source brand design skills for Claude Code, Codex and OpenCode. One project guide coordinates 27 specialists. Each skill is a set of instructions an AI assistant can follow. You can also use the browser tools on their own.",
    ),
    (
        "Can I start with a website?",
        "Yes. Give aura-extract a public URL or dated screenshots. It compares pages, typography, colors and assets, then explains which choices were observed and which still need confirmation. Live review requires browsing access.",
    ),
    (
        "How does a new identity take shape?",
        "Start with a short interview. Aura presents two or three directions using the same copy on comparable pieces. Choose one or ask for a revision before expanding it into a complete identity. You can also supply an existing logo and colors to keep.",
    ),
    (
        "How do boards, guidelines and books differ?",
        "A board shows the identity at a glance. Guidelines explain how to make the next piece. A brand book teaches the system through examples, applications and exceptions. You can ask for one deliverable or all three.",
    ),
    (
        "Can I use Aura offline?",
        "Download the full kit, extract it and open Start-here.html. The browser tools work locally without an account. Using a skill in an assistant depends on that assistant’s model, file access and network settings.",
    ),
    (
        "Can I use it for client work?",
        "Yes. Aura’s original code, skills, writing and fictional examples use the MIT license. Retain the license notice when distributing copies or substantial portions. Fonts have their own licenses. Confirm permission for client artwork and any other third-party material.",
    ),
]
MEDIA = {
    "inks": "foldline/proof/panel-04.png|Foldline’s two overlapping ink circles on oat paper.",
    "type": "foldline/proof/panel-03.png|Foldline type specimen showing Fraunces, DM Sans and IBM Plex Mono.",
    "signature": "foldline/proof/panel-01.png|The folded F and Foldline name reversed out of a pine field.",
    "flower": "foldline/proof/panel-02.png|Coral and green meet on the Open Press invitation.",
    "screen": "foldline/proof/panel-06.png|Foldline shop page on desktop and mobile screens.",
    "fold": "foldline/proof/panel-05.png|A cream Ink Notes booklet, flower card and green Open Press ticket printed in two inks.",
    "board": "foldline/proof/board.png|Foldline’s folded F, overprinted flower, type samples, palette, stationery and responsive shop.",
    "night": "nightjar/proof/panel-03.png|Black bird calling across a chartreuse Nightjar poster.",
    "walks": "nightjar/proof/board.png|Three Nightjar posters and tickets featuring a moonlit forest, a calling bird and a feather.",
    "tins": "daymark/scene.png|Two Daymark tea tins with silver lids and layered green and violet hills.",
    "music": "overtone/portrait.png|Overtone’s concert poster, wave mark, record sleeve, and ticket website.",
    "posters": "overtone/directions.png|Soundcheck, House lights and Box office illustrated as three posters with matching tickets.",
}
CASES = [
    {
        "id": "foldline",
        "name": "Foldline",
        "short": "Visual identity & brand guidelines",
        "cover": "fold",
        "big": "board",
        "intro": "A print shop has two inks. How can a visitor see what the press does before placing an order?",
        "action": ("Open the brand book", "examples/foldline/manual.html"),
        "question": "Two inks, three colors",
        "notes": [
            (
                "Start with the overlap",
                "Pine and coral meet in the center of the flower. Their dark intersection shows how the two inks can create a third color. The same idea reappears on a ticket, a booklet and the shop page.",
            ),
            (
                "Keep instructions legible",
                "The overlap is part of the illustration. The pickup number uses a single dark ink on pale stock, so the customer can still read it if the sheets slip out of register.",
            ),
            (
                "Check the smallest mark",
                "At 16 pixels the fold can close up. Open the logo test and compare the alternate F with the original. The small version leaves an open pixel in the crease.",
            ),
        ],
        "skill": "aura-guidelines",
        "prompt": "$aura-guidelines Write a short guide for a two-ink print shop. Keep the folded F and both inks. Show a pickup slip, explain where colors may overlap and check that the order number stays easy to read.",
        "links": [
            ("Six-panel board", "examples/foldline/board.html"),
            ("Working guidelines", "docs/read/guide.html"),
            ("12-page brand book · PDF", "output/pdf/Foldline.pdf"),
            ("Test the logo at 16 px", PROOF),
            ("Change the shop colors", "examples/foldline/shop.html"),
            ("Inspect the handoff", "examples/foldline/handoff/index.html"),
        ],
    },
    {
        "id": "daymark",
        "name": "Daymark",
        "short": "Packaging & label mockups",
        "cover": "tins",
        "big": "tins",
        "intro": "A morning tea and an evening tea share a shelf. A low sun and a line of hills tie the two tins together.",
        "action": ("Turn the tins", WRAP),
        "question": "Where does the label end?",
        "notes": [
            (
                "Find the front",
                "On a flat label the entire landscape is visible. On a tin the hills recede around the sides. Keep the name near the middle of the visible half and check it from a slight angle.",
            ),
            (
                "Give each blend a time of day",
                "The green hills and yellow sky of First Light become purple hills against orange on Late Sun. The wordmark, horizon and position of the name stay consistent.",
            ),
            (
                "Inspect the seam",
                "Choose Show seam in the label studio. Follow the edges of the hills around the back. This preview tests the join on a cylinder. Ask the printer for the actual dieline before production.",
            ),
        ],
        "skill": "aura-mockups",
        "prompt": "$aura-mockups Show a morning tea and an evening tea on matching cylindrical tins. Preserve the original labels. Include a front view, the seam and both flat designs so I can check the artwork.",
        "links": [
            ("First Light · flat label", "examples/daymark/label-1.png"),
            ("Late Sun · flat label", "examples/daymark/label-2.png"),
            ("Two-tin mockup", "examples/daymark/scene.png"),
        ],
    },
    {
        "id": "nightjar",
        "name": "Nightjar",
        "short": "Art direction & event posters",
        "cover": "night",
        "big": "walks",
        "intro": "Three posters announce the same bird walk at dusk. Which one could you find again at a crowded trailhead?",
        "action": ("Compare directions", "examples/nightjar/review.html"),
        "question": "Read the ticket first",
        "notes": [
            (
                "Last light",
                "The moon keeps the silhouette distinct from the trees. It suggests the hour of the walk. At a distance, check whether the date survives as clearly as the moon.",
            ),
            (
                "The call",
                "A black bird projects concentric arcs across a yellow-green field. A cropped arc and beak can carry the idea on a pocket ticket. The contrast is emphatic for a quiet walk.",
            ),
            (
                "Field notes",
                "The feather borrows the visual language of a naturalist’s notebook. Compare the fine lines on the poster with the small ticket before choosing this route.",
            ),
        ],
        "skill": "aura-directions",
        "prompt": "$aura-directions Show three directions for Nightjar, a guided bird walk at Pine Ridge on 18 May at 20:30. Use “Listen after dark.” on each poster. Pair each with a pocket ticket and wait for my choice.",
        "links": [
            ("Review the posters and tickets", "examples/nightjar/review.html"),
            ("Editable artwork", "examples/nightjar/directions.html"),
            ("Full comparison · PNG", "examples/nightjar/proof/board.png"),
        ],
    },
    {
        "id": "overtone",
        "name": "Overtone",
        "short": "Identity board & concert graphics",
        "cover": "music",
        "big": "posters",
        "intro": "One show at the Lyric has to work on a poster, a ticket and a record sleeve. Compare three ways to carry the same line across those sizes.",
        "action": ("Edit three studies", STUDIO + "#overtone"),
        "question": "What survives the change in scale?",
        "notes": [
            (
                "Soundcheck",
                "A stack of lines suggests sound moving through the room. The silhouette holds on a ticket. On the record sleeve the lines start to look like grooves.",
            ),
            (
                "House lights",
                "A microphone gives the stage a focal point. Inspect the small ticket to see how much of the atmosphere survives when the lights narrow.",
            ),
            (
                "Box office",
                "Interlocking strips use the edges of the ticket as part of the design. The lettering has to tell the story of the event. Try a longer venue name in Board Studio.",
            ),
        ],
        "skill": "aura-board",
        "prompt": "$aura-board Use the Soundcheck direction for the Lyric concert. Make a six-panel identity board including a record sleeve and ticket page. Export a 1600 × 2000 portrait and a pair of 1200 × 1350 images.",
        "links": [
            ("Edit the board", STUDIO),
            ("Portrait board · PNG", "examples/overtone/portrait.png"),
            ("Three directions · PNG", "examples/overtone/directions.png"),
            ("Read the project notes", "docs/read/overtone.html"),
        ],
    },
]
