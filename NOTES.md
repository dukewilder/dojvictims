# DOJ Victims project notes

These notes cover what the site is, how it is built and published, the brand system, every design decision so far with the options turned down, and what is still open. Last updated 10 December 2026.

## The project

DOJ Victims is a pardon-list website. Dylan Allman (Black Flame Media) is building it as a mock-up for a friend, a political operative who works on securing presidential pardons. The site will be pitched to the Trump White House.

The audience is Fox News viewers, mostly Gen X and older millennial conservatives. The look aims for gold on navy, formal and patriotic, closer to a presidential document than a startup page.

The site has only two parts.

1. It shows the list of people the Justice Department prosecuted who should be pardoned.
2. It takes new cases through a three-step form.

There is no merch, no podcast, no blog and no history section. Keep it that way unless the client asks.

## Status

| Item | State |
|---|---|
| Live preview | https://dukewilder.github.io/dojvictims/ |
| Custom domain | dojvictims.com is bought and not yet connected. Dylan will walk the client through connecting it. |
| Search engines | Blocked on purpose (`noindex, nofollow` in the page head and `Disallow: /` in `robots.txt`). Remove both at launch. |
| The form | Checks every field and sends nothing. It ends on a "Preview only" panel. It needs a form backend before launch. Dylan offered to build one when the client says the word. |
| The names | Placeholders. See "Content caveats" below. |
| Social icons | X, Instagram and Facebook icons sit in the footer and link to `#`. Swap in the real profile links once the accounts exist. |
| Brand pack | Complete. Zipped and sent to Dylan, who forwards it to the client. |

## Hosting and publishing

- Repo `dukewilder/dojvictims`. Working copy at `/home/claude/dojvictims` in the Claude workspace.
- GitHub Pages serves the `gh-pages` branch, so every change goes to both branches:
  `git push origin main && git push origin main:gh-pages`
- Pages takes about a minute to update. Check with curl before calling a change live.
- The stylesheet and script are cache-busted with a query string in `index.html`. Bump the number on every change to that file. Current versions are `css/site.css?v=28` and `js/site.js?v=14`.
- `.nojekyll` stops GitHub from running Jekyll over the files.
- Link previews (iMessage, X, Slack, Facebook) cache the share image. A new `img/og.png` can take a while to show where the link was already shared. X's card validator or a fresh paste of the link forces a refresh.
- Local testing uses `python3 -m http.server 8805` in the repo folder and Playwright screenshots (`tools/shot.py url out width height [full]`).

## Files

| Path | What it is |
|---|---|
| `index.html` | The whole site. One page with anchors `#list` and `#submit`. |
| `css/site.css` | One stylesheet. Tokens at the top in `:root`. Breakpoints at 760px, 560px (phones) and 1100px (desktop). |
| `js/site.js` | Signature animation, the turning wheel of names, the counters, and the stepped form. No libraries. |
| `fonts/` | Cormorant Garamond Bold and Medium Italic, Libre Franklin variable, with their SIL Open Font License files. Great Vibes is never loaded as a font; the "Doj" script is an outlined SVG path. |
| `img/banner.webp`, `img/banner-900.webp` | Lady Justice for the header, 1600×682 and 900×384, from `brand/lady-justice-gold.png`. |
| `img/hancock.png` | The traced Hancock signature encoded for the animation (see below). |
| `img/og.png` | The share image, a copy of `brand/social/og-1200x630.png`. |
| `img/icon.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `site.webmanifest` | Browser and app icons. All are the gold scales on navy. |
| `brand/` | The brand pack. Has its own `brand/README.md` with the rules for using the marks. |
| `tools/` | The scripts and templates that build the brand files, plus the comparison mock-ups from the design reviews. See "Rebuilding the brand files". |

## The page from top to bottom

### Header and hero

On phones the header stacks. Lady Justice on her plinth comes first, then the wordmark, then the hero.

Lady Justice, the plinth and the wordmark are one unit (`.figure`) that scales as a whole. The wordmark sits inside the figure and is sized in container units, `font-size:11.34cqw` with `margin-top:8cqw`, so at every screen size the name's ink is 85.7% of Lady Justice's width and starts 4.4% of her width below the plinth. Those numbers come from a screenshot Dylan approved on 10 December, and measurements at eight screen sizes from 320 to 2560 wide all hold them. Before that, the name had its own pixel sizes at each breakpoint, so the lady and the name grew and shrank separately.

At 1100px and wider the header fills the screen (`min-height:100svh`, capped at 1560px wide) and splits into two halves with a thin vertical gold rule between them that fades out at both ends. The left half holds Lady Justice, the plinth and the wordmark. The right half holds the message. There is no frame or box around either half.

The hero, in order:

1. Headline "Biden’s DOJ locked them up to send a message." in ivory Cormorant Garamond Bold. It replaced "Targeted by their own government." on 11 December, after the client said the problem needed to be clearer above the fold.
2. A signature line with a gold X at its left end. John Hancock's real signature writes itself across the line in 1.5 seconds when the page loads.
3. "One signature brings them home." in gold Cormorant Garamond Medium Italic.
4. Two buttons side by side. "Get on the list" (solid gold, navy text) goes to `#submit`. "See the list" (gold outline) goes to `#list`.

Behind the left half sits a soft blue glow (`rgba(46,74,140)`) centered on Lady Justice. It is drawn on a full-width `.doc::before` layer so it fades out softly in every direction at any screen width. Before 10 December it was painted on the header box itself, which is capped at 1560px, so on wide monitors it stopped in a hard vertical line at the box edge. `body{overflow-x:clip}` stops the full-width layer from causing sideways scrolling.

### The signature animation

`img/hancock.png` stores the traced signature in two channels. Green holds how much ink each pixel has. Red holds the moment the pen reaches that pixel, from 0 to 250 across the signing. `js/site.js` paints the canvas each frame with only the ink the pen has reached so far, so the signature appears to be written stroke by stroke. Ink is drawn in the brand gold (201, 169, 97). The canvas reads `data-ms="1500"` for the duration. Visitors who ask for reduced motion see the finished signature at once.

### The list section (`#list`)

- Heading "The DOJ Victims List" and the client's first paragraph as the lede ("The Biden administration circumvented Congress by using the DOJ and the SEC to prosecute hardworking Americans..."). This replaced Dylan's earlier lede on 11 December.
- The names turn slowly on a 3D drum, like a wheel of type. Each row is placed with `translateZ(-R) rotateX(-angle) translateZ(R)` and scaled by the square root of its cosine, so names curve away, shrink and fade toward the top and bottom. A mask fades the top and bottom edges. The number of visible rows comes from the `--rows` CSS variable. Reduced-motion visitors get a still list.
- Two counters. "names on the list" shows 12. "time served so far" adds up the time since each `data-since` date on the list items and ticks live in years, days and h:m:s. Because three people carry a date, the seconds climb three per second, one for each person serving.
- On desktop the section is two columns. The heading, lede and counters sit on the left, a fading vertical gold rule runs down the middle, and the wheel sits on the right.

### The form (`#submit`)

Heading "Get on the List", then the client's mission paragraph ("The number of individuals who have been unjustly prosecuted by the DOJ is untold. Our mission is to collect the names of every victim of DOJ weaponization..."), then "Did the DOJ do this to you or someone in your family? Tell us about the case. We put it in front of the people who can end it." and the line "Three short steps. Nothing goes public without your consent."

The form runs in three steps with a progress bar of three segments above it.

1. **The person charged.** Full name, case number (optional, with an example), whether they are in prison now (a Yes reveals an optional federal inmate number), sentence, restitution owed, what the DOJ charged them with, whether they have applied for clemency, their lawyer's contact details, and groups that have spoken up for them.
2. **Your contact details.** Whether this is your own case (a No reveals "Your full name"), email address and phone number (optional).
3. **Privacy.** Whether their name can go on the public list (No keeps it private but still shares the case with the White House), and a consent checkbox.

Every required question has a small red asterisk (`#EF5B5F`, 5.4:1 against the background) after its label, and a key at the top of the form reads "* Required". Optional questions keep their "(optional)" tag. The asterisk is hidden from screen readers, because the fields carry `required` and announce it themselves. A word joiner (`&#8288;`) before each asterisk stops it wrapping onto a line of its own on phones. Added on 10 December.

Just above the Continue button a step counter repeats the progress, with three short bars, "Step 1 of 3" and the next step's name on the right ("Next: Your contact details", then "Next: Privacy", then "Last step"). It was added on 10 December so people can follow along without scrolling back to the bar at the top. On phones the three short bars are hidden so the line fits on one row down to 320px wide. Screen readers skip it because the top bar already announces the current step.

Continue checks the current step before moving on. Enter acts as Continue. Errors show beside each field and in a summary box at the top that takes focus. Sending shows the "Preview only" panel with a link back to the form. On desktop the heading and lede sit on the left and the form on the right.

### Footer

Deep navy (`#070F24`) with a gold line along its top edge. It holds the wordmark at 28px, the three social icons, the line "DOJ Victims is an independent citizen project. It is not a government website, and it has no connection to the Department of Justice or the White House." and the copyright line.

The icons are 44px gold-outlined circles, large enough to tap on a phone, and fill solid gold on hover.

## The brand system

### Colors

| Name | Hex | Use |
|---|---|---|
| Night | `#0B1530` | Main background |
| Band | `#0F1C3E` | The list section background |
| Deep | `#070F24` | Footer |
| Gold | `#C9A961` | Every gold thing: Lady Justice, the plinth, the whole wordmark, the signature, the X, headings, the counters, the turning names, the promise line, button text, rules, icons |
| Gold light | `#E2C887` | Hover and focus states on the website only |
| Ivory | `#F1EADB` | The headline and body text |
| Dark gold | `#8C6E2F` | Gold on white or ivory paper, where plain gold is too pale |
| Field line | `#7D6C4A` | Form field borders (3.6:1 against the field, above the 3:1 rule for controls) |
| Button gradient | `#D8BC77` to `#C29E55` | Solid buttons, with `#E6CC8C` to `#D0AE63` on hover |
| Error | `#F4939A` | Form errors |
| Required | `#EF5B5F` | The asterisk on required form questions |

The one-gold rule dates from 10 December. Before that, the lighter gold was used for the "Doj" script, the signature, the X, the promise line, the turning names, the seconds on the counter and some form states, and the counter's "years" and "days" were faded. Dylan noticed the counter and the "Doj" didn't match the rest and asked for consistency throughout. The lighter gold now appears only for hover and focus feedback. Keep it out of anything that is part of the brand.

Every text color passes WCAG AA contrast against its background.

### Type

| Face | Where |
|---|---|
| Cormorant Garamond Bold | VICTIMS, the headline, section headings, the names, the counters |
| Cormorant Garamond Medium Italic | "One signature brings them home." |
| Great Vibes | The "Doj" script only, outlined as a path |
| Libre Franklin | Body text, labels and the form |

All four are free under the SIL Open Font License.

### The wordmark

"Doj" in Great Vibes with a capital D and a lowercase "oj", set into VICTIMS in Cormorant Garamond Bold capitals. VICTIMS has 0.18em letter spacing. The script is 1.5 times the cap size and sits 0.04em above the baseline, with a 0.1em gap before the V. Both parts are the same gold.

On the site the script is an inline SVG (`.scr`, viewBox `34 -788 1603 1107`) beside real text, and a hidden "DOJ " in a `.vh` span gives screen readers and copy-paste the name in capitals. The brand files carry the whole wordmark as outlined paths, built by `tools/wordmark.py`.

### The lockup and the plinth

Lady Justice stands on a plinth, with the wordmark centered below. The plinth is a heavy gold rule over a fine one, broken in the middle by a gold star. It starts exactly at her left edge and ends at the outer edge of the scales, never past her on either side. On the site the plinth is sized in container query units (`cqw`) so it scales with the art. The heavy rule is 0.5% of the art width, the star 3%, and the fine rule 1px at 80% opacity.

### Lady Justice

Line art of Lady Justice, blindfolded, holding the scales out at arm's length by the fingertips of one hand. Dylan likes that she holds them by a small ring on her fingertips as if they weigh nothing, so the ring stays and no handle was added. The masters are `brand/lady-justice-gold.png` and `brand/lady-justice-navy.png` (2907×1239, transparent, full strength with no fade). They were rebuilt from the raw download with ink = clip((242 − L) / (242 − 30)), and alpha of 230 and above pushed to fully solid so no seams show.

### The scales mark

The scales from her hand, on their own, serve as the small mark for the favicon, app icons, the alternate profile picture and other tiny spaces. The ring at the top was redrawn as a true circle (center 2442,465, outer radius 65, inner radius 45 in master pixels), because the original art had a smaller top half that looked broken. `tools/scalesvec.py` traces the PNG into the SVGs. The favicon uses a heavier stroke so it holds up at 16px.

### The signature

John Hancock's real signature from the Declaration of Independence, traced and cleaned. It ties the brand to the promise that one signature brings people home. The gold transparent file is `brand/logo/signature-john-hancock-gold.png` (1604×460).

## Decision log

Each entry says what was decided, what was tried and turned down, and why. Most recent first.

### 11 December 2026

- **New headline.** The client said the problem needed to be clearer above the fold. "Targeted by their own government." became "Biden’s DOJ locked them up to send a message." It names who did it, what they did and why, and sets up the signature and "One signature brings them home" as the answer. The page description, share description, banners, square post, story and brand sheet carry the new line. The banners and story set it on three lines (Biden’s DOJ / locked them up / to send a message).
- **The client's statement added.** The client sent a two-paragraph statement titled "The DOJ Victims List". It was split by job, not stacked in one block. The first paragraph (what was done to these people) became the list section's lede, and the list heading took the client's title. The second paragraph (the mission to collect every name) went at the top of the form section, because it is the reason to fill the form in, and the existing "Did the DOJ do this to you..." ask follows it. The hero stays as it is. The wording is the client's, with one typo fixed ("There stories" to "Their stories").

### 10 December 2026

- **Lady Justice and the name locked together.** Dylan didn't like the art and the name resizing separately (the lady got bigger while the words got smaller at some widths). The name now scales with her everywhere, at the proportions above. The brand lockups, square post, story and brand sheet were redrawn at the same proportions (name 86.1% of the art box, 4.4% gap). The four wide banners (X, Facebook, LinkedIn, YouTube) set the name beside her and were left alone.
- **Counter fits the smallest phones.** At 320px wide the time-served counter ran off the right edge. Its numbers now shrink to fit (`min(48px,12.5vw)`) under 560px.
- **One gold everywhere.** See "Colors". The counter, the turning names, the signature, the X, the promise line, the outline button text, the progress bar and the selected form answers all moved to `#C9A961`, along with the "Doj" script on the site and in every brand file.
- **"Doj" color matched to VICTIMS.** Dylan saw the lighter gold on the script as a mismatch.
- **Capital J explored and not adopted.** Great Vibes' own capital J is a tall swash that drops well below the line, makes the script about 30% wider and crashes into the V. It can read as a T or an I, so "DoJ" read worse than "Doj". All capitals "DOJ" in script turned into a blob. Ten other script fonts were tried for the J alone (Pinyon Script, Allura, Alex Brush, Parisienne, Italianno, Petit Formal Script, Rouge Script, Tangerine, Mrs Saint Delafield, Monsieur La Doulaise). Parisienne was the one that read as a J at a glance, stayed about as tall as the D and kept its loop under the letter. It was recommended as an option because "DoJ" mirrors the agency's own abbreviation. Dylan has not chosen it. Mock-up in `tools/test-capital-j.html`.
- **Wordmark gap tested and not changed yet.** Four gaps between "Doj" and VICTIMS were mocked up at 72px and 28px (0.1em now, 0.25em, 0.4em, 0.55em). At 0.1em the dot of the j nearly touches the V, and at footer size it reads as "DojVICTIMS". The recommendation is 0.25em, which separates the words and keeps the tail of the j tucked under the V so it still reads as one logo. 0.4em and more split it into two words. Dylan likes the words close together. The site still uses 0.1em. Mock-up in `tools/test-wordmark-spacing.html`.
- **All-serif "DOJ VICTIMS" tested and turned down.** It is the most legible version, but in plain gold serif capitals with Lady Justice it looks like a real Justice Department office, which works against the not-a-government notice, and it drops the echo between the script and the Hancock signature. If it is ever used, it belongs only at the smallest sizes. Mock-up in `tools/test-all-serif.html`.
- **Hero glow fixed.** It used to stop in a hard line on wide screens and now fades out at every width. Checked at 1280, 1440, 1920 and 2560 with no sideways scrolling.
- **Footer.** The star and fading rule above the footer wordmark were removed, because the gold line along the footer's top edge already divides it. X, Instagram and Facebook icons were added under the wordmark.
- **Share image.** Lady Justice on her plinth, filling the 1200×630 frame with about 50px of margin, with no text and no wordmark. Template in `tools/og.html`.

### 9 December 2026 and earlier

- **The plinth (option C2).** Dylan felt the fade under Lady Justice looked weak and a clean cut looked cropped. Three endings were mocked up, and he picked a heavy rule over a fine rule as a base she stands on, because it looks deliberate. He then asked that it start at her left edge and not run past her, and that the separate star rule under the name be removed so the wordmark isn't squeezed between lines. The star moved into the middle of the plinth, which became C2.
- **No fade anywhere.** The fade under Lady Justice was removed from the site and from the brand masters. The masters were rebuilt from the raw art at full strength.
- **D monogram retired.** An early monogram of the script D over a star was dropped because Dylan disliked putting the emphasis on the D. The scales replaced it everywhere, and all monogram files were deleted.
- **No frame and no boxes.** The first desktop hero was framed like a document. Dylan didn't like the frame, so the desktop hero became two open halves divided by a fading rule. The boxed panel around the list was removed for the same reason.
- **Name lockup.** "doj" in a formal script set into VICTIMS replaced an all-capitals name. It later got a capital D ("Doj").
- **The list as a wheel.** A slowly turning 3D drum replaced a scrolling roll of names.
- **Hancock signature.** The real signature, written live, replaced a generic drawn line. It was sped up to 1.5 seconds.
- **Time-served clock.** It ticks one second per person serving.
- **Three-step form.** Replaced one long form.
- **Color audit.** Form field borders were raised to 3.6:1 contrast. Every text color was checked against WCAG AA.
- **Final site review fixes.** The error summary had a doubled focus outline (now `outline:none` on the box, which takes focus programmatically). The consent text was bold (now normal weight). The wheel had dead space and squashed slivers at its edges (stronger mask, tighter margins).

## The brand pack

`brand/` is also zipped as `doj-victims-brand-pack.zip` (about 15 MB) for sending. Dylan received the latest zip on 10 December, after the one-gold change.

| Folder | Contents |
|---|---|
| top level | Lady Justice in gold and in navy (2907×1239, transparent), `brand-sheet.png` (1920×1200 one-page overview), `README.md` (usage rules) |
| `logo/` | Lockup on navy and on transparent in gold and in navy (2400×1500). Wordmark SVGs in gold, navy, ivory and gold-on-light, and transparent PNGs in gold and navy (3000 wide). The scales as gold and navy SVGs and a gold transparent PNG. The Hancock signature in gold. |
| `avatar/` | Lady Justice profile picture and a scales alternative, 1000×1000, safe for circle crops |
| `icons/` | Copies of the site icons |
| `social/` | Share image 1200×630. X header 1500×500 and LinkedIn banner 1584×396, both with a 330px clear zone on the left where the profile picture covers the banner. Facebook cover 1640×624, centered inside the strip phones show. YouTube banner 2560×1440 inside its 1546×423 safe area. Square post 1080×1080. Story 1080×1920. |

The usage rules, also in `brand/README.md`, are to keep the lockup on navy, or in navy on light paper. Don't recolor, stretch or set the mark over a photo. Never pair it with the Department of Justice seal or eagle, and keep the not-a-government notice anywhere the site's purpose could be mistaken.

## Writing rules for all site copy

These are Dylan's standing rules and apply to every word on the site and in messages for this project.

- No em dashes.
- No sentences built on a colon (a setup, a colon, then the reveal or list).
- No comma tags in titles or labels (a name followed by a comma and a modifying fragment, like "The list, in full").
- No stacked negations.
- State the plain consequence instead of legal jargon or euphemism ("locked them up to send a message", not "subjected them to prosecution").
- No hedges and no caveats in the persuasive copy.
- Keep it short. The audience is busy and the page has one job.

## Content caveats

The twelve placeholder names chosen to fill the design are Julian Assange, Ross Ulbricht, Roger Ver, Edward Snowden, Ian Freeman, Austin Padgett, Roman Storm, Keonne Rodriguez, William Lonergan Hill, Roman Sterlingov, Alexey Pertsev and Ray Youssef. Three carry custody start dates for the clock (Ian Freeman 2023-10-02, Keonne Rodriguez 2025-12-19, William Lonergan Hill 2026-01-02).

Before launch, the client's real list replaces them, and each entry needs checking.

- Ross Ulbricht has already been pardoned (January 2025).
- Alexey Pertsev was prosecuted in the Netherlands, not by the DOJ.
- Assange, Pertsev and Sterlingov are not Americans, and the client's lede describes "hardworking Americans" prosecuted under the Biden administration. Snowden, Assange and others were charged before 2021. The real list should match that copy, or the copy should widen.
- Custody dates drive the clock, so every name on the real list should get a `data-since` date, or the clock should count only the people who have one.

## Open items

1. Wait for the client's go-ahead on the form backend, then build it to capture submissions properly (the fields are already named for it).
2. Connect dojvictims.com to GitHub Pages with the client. Remove `noindex` and the `robots.txt` block at launch.
3. Replace the placeholder names and check them against the client's lede.
4. Link the three social icons to the real accounts.
5. Decide on the wordmark gap (0.25em recommended) and on the Parisienne capital J (offered, not chosen). Either change has to be made on the site (`.scr` margin and path) and rerun through `tools/wordmark.py`, `tools/build_brand_assets.py` and `tools/brand-sheet.html`.
6. A custody-date field on the form was suggested so the clock can count new cases.

## Rebuilding the brand files

The tools were written for the Claude workspace and use absolute paths (`/home/claude/dojvictims` and `/home/claude/work`). They need Python with Pillow, numpy, fontTools, potrace and Playwright, and the `@fontsource` packages for Great Vibes and Cormorant Garamond under `node_modules`. Adjust the paths before running them anywhere else.

| Tool | Builds |
|---|---|
| `tools/wordmark.py` | The four wordmark SVGs in `brand/logo/`, outlined from the fonts. Colors are set in its list near the bottom. |
| `tools/build_brand_assets.py` | The lockups, the wordmark PNGs, the Lady Justice avatar and the social banners. Run it from inside `tools/`. Needs `tools/D-path.txt`. Skips the share image. Set `ONLY=lockup,square,story` (any part of the file names) to rebuild just those. |
| `tools/og.html` | The share image template. Render at 1200×630 and save to both `brand/social/og-1200x630.png` and `img/og.png`. |
| `tools/brand-sheet.html` | The brand sheet. Render at 1920×1200 to `brand/brand-sheet.png`. |
| `tools/scalesvec.py` | Traces `brand/logo/scales-gold-transparent.png` into the scales SVGs. |
| `tools/shot.py` | Screenshots a page with Playwright for checking. |
| `tools/test-*.html` | The 10 December comparison mock-ups for the capital J, the wordmark gap and the all-serif name. |

The scales avatar and the icon files were built by earlier one-off steps and are not regenerated by these tools. Edit them by hand or rebuild them from `brand/logo/scales-gold.svg` if the mark changes.

After any rebuild, rezip `brand/`, commit, push both branches and check the live files.
