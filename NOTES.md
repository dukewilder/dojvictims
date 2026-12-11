# DOJ Victims project notes

These notes cover what the site is, how it is built and published, the brand system, every design decision so far with the options turned down, and what is still open. Last updated 11 December 2026.

## The project

DOJ Victims is a pardon-list website. Dylan Allman (Black Flame Media) is building it as a mock-up for a friend, a political operative who works on securing presidential pardons. The site will be pitched to the Trump White House. The client is Angela McArdle; Eve is on her team.

The audience is Fox News viewers, mostly Gen X and older millennial conservatives. The client asked for a stripped-down "Fox News version" of cryptoprisoners.com with even less information, a submission section that is huge and in the middle of the page, and a look that pops and doesn't look like any other website.

The site has only two jobs.

1. Put the faces of the people on the list in front of the visitor.
2. Take new names through a three-step form.

There is no merch, no podcast, no blog and no history section. Keep it that way unless the client asks.

## Status

| Item | State |
|---|---|
| Live preview | https://dukewilder.github.io/dojvictims/ |
| Photos | Placeholders. The client is sending photos of Ian Freeman, Nevin Shetty and Dr. Sanjeev Kumar, and details on Dr. Kumar. |
| Custom domain | dojvictims.com is bought and not yet connected. Dylan will walk the client through connecting it. |
| Search engines | Blocked on purpose (`noindex, nofollow` in the page head and `Disallow: /` in `robots.txt`). Remove both at launch. |
| The form | Checks every field and sends nothing. It ends on a "Preview only" panel. It needs a form backend before launch. Dylan offered to build one when the client says the word. |
| Social icons | X, Instagram and Facebook icons sit in the footer and link to `#`. Swap in the real profile links once the accounts exist. |
| Brand pack | Rebuilt in the broadcast brand on 11 December (`brand/`, zipped as `doj-victims-brand-pack.zip`, about 2 MB). |

## Hosting and publishing

- Repo `dukewilder/dojvictims`. Working copy at `/home/claude/dojvictims` in the Claude workspace.
- GitHub Pages serves the `gh-pages` branch, so every change goes to both branches:
  `git push origin main && git push origin main:gh-pages`
- Pages takes about a minute to update. Check with curl before calling a change live.
- The stylesheet and script are cache-busted with a query string in `index.html`. Bump the number on every change to that file. Current versions are `css/site.css?v=45` and `js/site.js?v=14`.
- `.nojekyll` stops GitHub from running Jekyll over the files.
- Link previews (iMessage, X, Slack, Facebook) cache the share image. A new `img/og.png` can take a while to show where the link was already shared. X's card validator or a fresh paste of the link forces a refresh.
- Local testing uses `python3 -m http.server 8805` in the repo folder and Playwright screenshots (`tools/shot.py url out width height [full]`).

## Files

| Path | What it is |
|---|---|
| `index.html` | The whole site. One page with the anchor `#submit`. |
| `css/site.css` | One stylesheet, rewritten from scratch on 11 December. Tokens at the top in `:root`. Breakpoints at 560px (phones) and 1000px (desktop). |
| `js/site.js` | The stepped form, plus older code for the signature, the wheel and the counters that does nothing now because those elements are gone. No libraries. |
| `fonts/Archivo-Variable.woff2` | The one typeface on the site, with weight (100 to 900) and width (62% to 125%) axes, under the SIL Open Font License (`fonts/Archivo-OFL.txt`). The Cormorant Garamond and Libre Franklin files are left over from the gold brand and are no longer loaded. |
| `img/people/placeholder.svg` | The placeholder portrait used for all three faces. |
| `img/banner-900.webp` | Lady Justice, used as a mask for the white version in the footer. `img/banner.webp` and `img/hancock.png` are no longer used. |
| `img/og.png` | The share image, rendered from `tools/og.html`. |
| `img/icon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `site.webmanifest` | Browser and app icons, built by `tools/build_icons.py`. A red square with DOJ in white. |
| `brand/` | The broadcast brand pack. Has its own `brand/README.md`. |
| `tools/` | Scripts and templates for the icons, the share image and the gold brand pack, plus the comparison mock-ups from the design reviews. |

## The page from top to bottom

The order is top bar, faces, headline, form, footer.

### Top bar

A dark bar (`#04142C`) with the DOJ Victims bug on the left and an outlined "Submit a name" button on the right. The button is hidden on phones, where the red button in the hero is on the first screen.

### The faces

Three portraits run edge to edge across the full width, separated by 3px gaps. Each has a lower third like a cable-news name graphic: the name in condensed capitals in a white bar, with a red strip along its bottom, flush to the left edge of the photo. On load the three name bars slide in from the left, one after another (0.55s each, 0.14s apart). That is the page's only animation, and it is switched off for visitors who ask for reduced motion.

Photos are shown in grayscale with a little extra contrast, so photos of different quality from the client will read as a set. On desktop the strip's height is the screen height minus the bar and about 320px for the headline, between 280px and 640px. On phones each photo is 58% of the screen width tall.

The first three people are Ian Freeman, Nevin Shetty and Dr. Sanjeev Kumar, the three the client chose to start with. All three use `img/people/placeholder.svg`, a dark silhouette on a gray backdrop like a booking photo. Real photos from the client go in `img/people/` and replace the `src` on each `img`. Claude does not pull photos of real people off the web into the site, so the photos have to come from the client.

### Headline

On the deep blue ground (`#061E40`): "Biden’s DOJ locked them up to send a message." in white condensed capitals, left-aligned. Under it, in light blue body text, the client's first paragraph ("The Biden administration circumvented Congress by using the DOJ and the SEC to prosecute hardworking Americans, ruining their lives, and throwing them in prison. They raided their homes, took them away from their families, and fined them into bankruptcy."), put back on 11 December at Dylan's request so all of the client's statement is on the page. On desktop it sits in a two-column row with the ask on the right, "One signature from the President brings them home." in light blue and the red "Submit a name" button, bottom-aligned with the headline. The headline holds two lines on desktop from 1280 to 1920 wide. The whole first screen, paragraph and button included, fits on screen down to 1280×720. The ask line is white and semibold so it reads apart from the paragraph.

### The form (`#submit`)

On the light paper ground (`#EEF1F5`), the biggest type on the page, "Submit a name" at up to 184px in blue condensed capitals. Under it on desktop, two columns. The left one (sticky) has the client's mission paragraph and "Three short steps. Nothing goes public without your consent." The right one has the form.

The form runs in three steps with a progress bar of three segments above it (the current step in red, finished steps in blue).

1. **The person charged.** Full name, case number (optional, with an example), whether they are in prison now (a Yes reveals an optional federal inmate number), sentence, restitution owed, what the DOJ charged them with, whether they have applied for clemency, their lawyer's contact details, and groups that have spoken up for them.
2. **Your contact details.** Whether this is your own case (a No reveals "Your full name"), email address and phone number (optional).
3. **Privacy.** Whether their name can go on the public list (No keeps it private but still shares the case with the White House), and a consent checkbox.

The fields follow government form patterns. White inputs with a 2px ink border and square corners. Keyboard focus shows a yellow outline with a dark inner ring. Radios are circles that fill blue with a white center; checkboxes fill blue with a white tick. A question that opens a follow-up shows the follow-up indented under a gray rule.

Every required question has a red asterisk after its label, and a key above the form reads "* Required". Optional questions keep their "(optional)" tag. The asterisk is hidden from screen readers, because the fields carry `required` and announce it themselves. A word joiner (`&#8288;`) before each asterisk stops it wrapping onto a line of its own on phones.

Just above the Continue button a step counter repeats the progress, with three short bars, "Step 1 of 3" and the next step's name on the right ("Next: Your contact details", then "Next: Privacy", then "Last step"). On phones the three short bars are hidden so the line fits on one row down to 320px wide. Screen readers skip it because the top bar already announces the current step.

Continue checks the current step before moving on. Enter acts as Continue. Errors show beside each field (with a red rule down the left of the question) and in a summary box at the top that takes focus. Sending shows the "Preview only" panel with a red top edge and a link back to the form.

### Footer

On the dark bar color (`#04142C`). Lady Justice on her plinth in white at 200px wide (linking back to the top), the bug, the not-a-government notice and the copyright line, and the X, Instagram and Facebook icons. On desktop the three sit in one row; on phones they stack, left-aligned. The white Lady Justice is the gold art used as a CSS mask over white, so no new image file was needed.

## The brand system

The site has used the broadcast brand since 11 December. It was planned with the anti-ai-web-design skill: every choice comes from the subject's own vernacular, cable-news graphics and the flag.

### Colors

| Name | Hex | Use |
|---|---|---|
| Old Glory Blue | `#0A3161` | Headings on paper, the name text in the lower thirds, checked radios and boxes |
| Deep blue | `#061E40` | The headline section |
| Ink blue | `#04142C` | The top bar, the gaps between photos, the footer |
| Old Glory Red | `#B31942` | The one action color: buttons, the DOJ block in the bug, the strip under each name, the current step, required marks, errors |
| Red hover | `#8E1236` | Buttons on hover |
| White | `#FFFFFF` | Text on blue, the name bars, form fields |
| Sky | `#C7D3E6` | Secondary text on blue |
| Paper | `#EEF1F5` | The form section |
| Ink | `#0A1F3D` | Text on paper |
| Ink 2 | `#3E4C63` | Hints on paper (7.9:1) |
| Rule | `#B6C1D1` | Unfinished steps and quiet rules on paper |
| Focus | `#FFD100` | Keyboard focus only |

Old Glory Blue and Old Glory Red are the flag's own colors, at the screen values the State Department uses for the flag. Pure white is used because this is a broadcast package and a flag palette, not as a default. Every text color passes WCAG AA against its background.

### Type

Archivo, one variable family, at two widths.

| Use | Setting |
|---|---|
| Display (the bug, the headline, "Submit a name", step titles, the name bars, buttons, the sent panel) | Width 62%, weight 850, capitals, line-height 0.86 to 1 |
| Text (body, labels, hints, the form) | Width 100%, weight 400 to 800, sentence case, 18px on desktop and 17px on phones |

The condensed capitals come from the subject. Cable-news name graphics and banners use a heavy condensed sans in capitals, and the Trump White House's digital look leans on bold, tight uppercase. Section labels and eyebrows are never set in capitals; only display type is.

### The bug

"DOJ" in white on a red block, then "VICTIMS" in white, both in the display setting. It works like a station mark in the corner of a broadcast. It is set as real text on the site (27px in the bar, 24px in the footer) and outlined from the font in the icons.

### Lady Justice

The same line art as the gold brand, blindfolded and holding the scales out by the fingertips, now shown small and white in the footer on her plinth (a heavy rule over a fine one with a star in the middle, sized in `cqw` so it scales with her). Dylan asked to keep her on the page somewhere quiet because of the work that went into her.

## The anti-ai-web-design skill

Dylan asked for the redesign to avoid the look of typical AI web design, and for a skill called anti AI web design built from research into what that look is. The skill was proposed for saving on 11 December. It lists the measured tells (indigo and purple gradients, Inter and its next-door fonts, the cream-and-terracotta editorial look, centered template heroes, identical card grids, side stripes on rounded cards, fade-up-on-scroll, fake proof and so on), a planning step that derives every choice from the subject, grep checks for the code, and a pre-ship audit.

The audit on this page came out as follows.

- The greps found no flagged fonts, colors, gradients, glass, emoji, template punctuation, reflex tracking or filler copy.
- The only box shadows are inset borders and focus rings. The two left rules (errors and follow-up questions) carry a meaning that fits in one word each, and neither sits on a rounded card.
- The one deliberate tell is display type in capitals, kept because it is the subject's own convention (cable-news chyrons).
- The first screen is led by the faces, the page has one primary action per view, one animation, no cards and no centered stacks.

## Decision log

Each entry says what was decided, what was tried and turned down, and why. Most recent first.

### 11 December 2026

- **Brand pack rebuilt in the broadcast brand.** Dylan asked for every social asset redone in the new colors and branding, with several polish passes. See "The brand pack".
- **Broadcast redesign.** Dylan told Claude to choose the colors and branding the client is really after and go all out, without typical AI design. Gold on navy, Cormorant Garamond and the script "Doj" read as a law firm or a foundation, which is the opposite of "Fox News version". The site moved to the flag's blue and red with white, one condensed grotesque (Archivo), a DOJ Victims bug in place of the script logo, cable-news lower thirds on the faces, and a light form section so the form is the loudest block on the page. Lady Justice stayed, small and white, in the footer. New icons and a new share image went with it. The gold brand pack was left as it was.
- **Stripped further.** Dylan clarified that the client wants big photos at the top and almost no details, like Crypto Prisoners with everything stripped out. The hero went to the portraits with names, the headline, one line and one button. The signature animation, the subline about Congress, the sentences under the photos, the list section with its cards and counters, and the "Did the DOJ do this to you..." line were removed. The client's first paragraph came back later the same day, under the headline.
- **Page rebuilt from the client's feedback.** Angela wants a stripped-down Fox News version of cryptoprisoners.com with even less information, so the submission section is huge, in the middle of the page and noteworthy, and so it pops and doesn't look like any other website. She wants to start with Ian Freeman, Nevin Shetty and Dr. Sanjeev Kumar, and Dr. Kumar makes it more white collar and less crypto. Eve had an issue only with the first screen. She asked to drop the logo there, put up photos of the people on the list with a tagline and subline, keep the rest of the layout, blend the two directions, and get Nevin up there.
- **New headline.** The client said the problem needed to be clearer above the fold. "Targeted by their own government." became "Biden’s DOJ locked them up to send a message." It names who did it, what they did and why.
- **The client's statement added.** The client sent a two-paragraph statement titled "The DOJ Victims List". The mission paragraph sits beside the form. The wording is the client's, with one typo fixed ("There stories" to "Their stories").

### 10 December 2026 (gold brand)

- **Lady Justice and the name locked together.** The name scaled with her everywhere (name 85.7% of her width on the site, 86.1% of the art box in the brand files, 4.4% gap).
- **One gold everywhere.** The counter, the turning names, the signature, the X, the promise line and the "Doj" script all moved to `#C9A961`; the lighter gold stayed for hover and focus only.
- **Capital J explored and not adopted.** Of ten script fonts tried for a capital J, Parisienne read best. Dylan didn't choose it. Mock-up in `tools/test-capital-j.html`.
- **Wordmark gap tested.** 0.25em was recommended over 0.1em; not applied. Mock-up in `tools/test-wordmark-spacing.html`.
- **All-serif "DOJ VICTIMS" turned down.** It looked like a real Justice Department office. Mock-up in `tools/test-all-serif.html`.
- **Hero glow fixed, footer simplified, share image of Lady Justice alone, counter fitted to 320px phones.**

### 9 December 2026 and earlier (gold brand)

- **The plinth (option C2)** under Lady Justice, starting at her left edge and ending at the scales, with the star set in the middle.
- **No fade anywhere** on the art. **D monogram retired** in favor of the scales. **No frame and no boxes** around the hero or the list.
- **Hancock signature** written live in 1.5 seconds, the **time-served clock**, the **wheel of names**, the **three-step form**, a **color audit** and a final review that fixed a doubled focus outline, bold consent text and the wheel's edges.

## The brand pack

`brand/` holds the broadcast brand, built by `tools/build_brand.py` from HTML rendered in Chromium with the site's own font file, so every file matches the site.

| Folder | Contents |
|---|---|
| `logo/` | The bug as outlined SVG (white and blue VICTIMS), transparent PNGs 3000 wide, and on blue 2400×1000. The Lady Justice lockup (white Lady Justice on her plinth over the bug) on blue and transparent, 2400×1600. |
| `avatar/` | The red DOJ square (main profile picture) and Lady Justice on blue, 1000×1000, circle-safe. |
| `social/` | Share image 1200×630 (also copied to `img/og.png`), X header 1500×500 and LinkedIn banner 1584×396 (nothing in the left 400px under the profile picture), Facebook cover 1640×624 (message inside the middle 68% that phones show), YouTube banner 2560×1440 (inside the 1546×423 safe area), square post 1080×1080 and story 1080×1920 (clear of the top 250px and bottom 300px). Square and story end with "Submit a name at dojvictims.com". |
| `icons/` | Copies of the site icons. |
| top level | `lady-justice-white.png`, the gold master it is made from, and `brand-sheet.png` (1920×1200). |

It was built in four passes. The first found the Lady Justice art missing (Chromium won't load local files as CSS masks, so she is now a white PNG made from the gold master's alpha) and headlines overflowing on the square post and story (both now flow in columns). The second placed her on the X and LinkedIn banners and trimmed the transparent logos. The third enlarged the bug in the lockup, lined her up with the banner headlines, and replaced all-caps section labels on the brand sheet with sentence case. The fourth checked every file against the platform overlays (profile pictures, phone crops, the YouTube safe area, story controls, circle crops) and pulled the story headline in from the right edge.

The gold brand (script "Doj" wordmark, gold Lady Justice lockups, scales mark, Hancock signature) was removed from `brand/` on 11 December. It is in the git history, and the tools that built it are still in `tools/`.

## Writing rules for all site copy

These are Dylan's standing rules and apply to every word on the site and in messages for this project.

- No em dashes.
- No sentences built on a colon (a setup, a colon, then the reveal or list).
- No comma tags in titles or labels (a name followed by a comma and a modifying fragment, like "The list, in full").
- No stacked negations.
- State the plain consequence instead of legal jargon or euphemism ("locked them up to send a message", not "subjected them to prosecution").
- No hedges and no caveats in the persuasive copy.
- Keep it short. The audience is busy and the page has one job.

## Open items

1. Swap in the client's photos of Ian Freeman, Nevin Shetty and Dr. Sanjeev Kumar.
2. Wait for the client's go-ahead on the form backend, then build it to capture submissions properly (the fields are already named for it).
3. Connect dojvictims.com to GitHub Pages with the client. Remove `noindex` and the `robots.txt` block at launch.
4. Link the three social icons to the real accounts.

## Tools

The tools were written for the Claude workspace and use absolute paths in places (`/home/claude/dojvictims` and `/home/claude/work`). They need Python with Pillow, numpy, fontTools (with brotli), potrace and Playwright. Adjust the paths before running them anywhere else.

| Tool | Builds |
|---|---|
| `tools/build_icons.py` | `img/icon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-192.png` and `icon-512.png`, outlined from Archivo at width 62 and weight 900. Run from the repo root. |
| `tools/build_brand.py` | The whole broadcast brand pack, including the share image. Run from the repo root; pass part of a file name to rebuild just that file (for example `python3 tools/build_brand.py story`). Copy `brand/social/og-1200x630.png` to `img/og.png` after rebuilding it. |
| `tools/og.html` | The earlier single-file share image template, kept for reference. |
| `tools/shot.py` | Screenshots a page with Playwright for checking. |
| `tools/wordmark.py`, `tools/build_brand_assets.py`, `tools/brand-sheet.html`, `tools/scalesvec.py` | The old gold brand pack (no longer in `brand/`) (wordmarks, lockups, banners, brand sheet, scales). They need the `@fontsource` packages for Great Vibes and Cormorant Garamond under `node_modules`. `build_brand_assets.py` runs from inside `tools/`, needs `tools/D-path.txt`, and takes `ONLY=lockup,square,story` to rebuild a subset. |
| `tools/test-*.html` | The 10 December comparison mock-ups for the capital J, the wordmark gap and the all-serif name. |

After any change, bump the cache-busting number, commit, push both branches and check the live files.
