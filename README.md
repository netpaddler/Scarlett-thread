# Scarlet Thread

Scarlet Thread tells Bible stories as one connected graph that points to Jesus Christ. People, places, events, and promises are nodes. Lines between them are family ties, covenants, prophecy and fulfillment, and Old Testament types that point to Christ.

The perspective is Reformed and Christ-centered, in the line of the Westminster Standards. The wording is meant for a new believer. Scripture quotations are short excerpts from the ESV.

This first version is an Advent map for 2026. It has 17 nodes, 21 edges, and five guided paths: the four Advent Sundays, then Christmas Day. Six more books sit beside it and are described below: a pilot through Deuteronomy, Isaiah, Revelation, Ezekiel, 1 Kings, and 2 Kings.

## How to read it

The site has four modes.

**Walk a week.** Choose Week 1, Week 2, Week 3, Week 4, or Christmas. Move with Back and Next (or the arrow keys). Next names the stop that comes after, and at the end of a week it moves on to the next week. Each stop opens with a short explanation and a quote when the map has one. A rail beside the reading (above it on a phone) marks where you are on the week, and the line between two stops shows whether the connection is direct, interpretive, or only side by side.

**See the map.** An interactive graph of every node and edge. Drag to pan, and pinch or use the buttons to zoom. Solid edges are direct textual or narrative connections. Dashed edges are interpretive. Colors follow the edge type, and the key in the corner of the map explains them. A switch hides interpretive edges. Choose a node to open its reading beside the map (below it on a phone). If the drawing is hard to use, the list of names in the same place opens the same details.

**Ask for a stop.** Comments/Requests holds a short form. A reader names a person or an event that is missing from the map, says why it belongs, and sends it. Past submissions are listed under the form, newest first, with any reply.

**Check the sources.** The Sources tab lists every work the site cites, with full publication details. Each stop ends with its own Sources, and each name there is a link to this list.

The title in the top bar is a link back to the start: Week 1, first stop. The browser Back button steps back through the stops and the names you opened, instead of leaving the site.

A solid line marks a direct textual or narrative connection. A dashed line marks an interpretive connection. Open a stop and go deeper for the exact claim.

Sermon links come from Faith Presbyterian Church Tacoma's YouTube channel and sermon archive. Advent links are listed in `data/sermons.json`, and Deuteronomy links are listed in `data/deuteronomy-sermons.json`, under each node id, best match first. A YouTube entry uses the published video URL and a caption checked start time. An archive entry uses the verified faithtacoma.org page. Each entry gives `title`, `preacher`, `date`, `text`, `url`, and `match`. YouTube entries also give `start_seconds`. Use `exact` when the sermon text contains the stop's passage, or `overlap` when it covers only part of the passage or a nearby passage. Give every overlap a brief, honest note. Do not invent a sermon, link, or timestamp.

Each stop opens with a short explanation. Go deeper, from `data/deeper.json`, tells the story, quotes the main verses, and walks the lines on the map. Go deepest, from `data/confessions.json`, quotes the Westminster Confession and Catechisms in the modern spelling text on the Orthodox Presbyterian Church site, with Scripture proofs from the OPC's 2005 proof-text editions. Add a section only when it really speaks to that stop, and keep every quotation exact.

The app works on a phone and on a desktop, in light mode and in dark mode.

## The data model

The map lives in `data/advent-graph.json`. Do not change the Scripture quotes or the references. Do not add connections that are not already in the file.

### Top level

- `meta`: title, version, translation, and notes for editors.
- `paths`: guided readings.
- `nodes`: people, places, events, promises, and teachings.
- `edges`: directed links from one node to another.

### Path fields

- `id`: stable key.
- `title`: name shown in the path list.
- `advent_sunday` or `date`: the calendar day for that reading, as `YYYY-MM-DD`.
- `nodes`: node ids in reading order.

### Node fields

- `id`: stable key.
- `label`: name shown to the reader.
- `type`: kind of node. This map uses `person`, `place`, `event`, `promise`, `covenant`, `prophecy`, and `teaching`.
- `refs`: Scripture references for the node. An array of strings.
- `summary`: optional short explanation in our own words.
- `quote`: optional short ESV excerpt. It has `ref` (the citation) and `text` (the excerpt, unchanged).

### Edge fields

- `from`: source node id.
- `to`: target node id.
- `type`: kind of link. This map uses `family_line`, `prophecy_fulfillment`, `promise_narrowing`, `event_sequence`, `place_link`, `prophet_voice`, and `type_to_christ`. `prophet_voice` runs from a prophet to a saying in his own book.
- `confidence`: `explicit` or `typology`. See below.
- `refs`: Scripture references for the link. An array of strings.
- `note`: optional caution or explanation. This one is for editors. The app does not display it. The reader sees a longer form of the same caution in the matching entry under `connections` in `data/deeper.json`. Change the two together.

### Confidence flags

`explicit` means a direct textual or narrative connection. The app draws a solid line and points the reader to the exact claim, which it prints under Go deeper from the matching entry in `data/deeper.json`.

`typology` means an interpretive link. Faithful readers may differ. The app draws a dashed line.

Some stops on a guided path sit next to each other without a direct edge. The app says so. It does not invent a line to fill the gap. Under Lines on the map, each stop names the edges it really has. Those usually run to Jesus or to the birth rather than to the stop beside it, which is why most of a week's rail is dotted.

## The Deuteronomy book view

Beside the Advent map there is a second book, `data/deuteronomy-graph.json`, labeled "Deuteronomy (pilot)". A switcher under the introduction moves between the two. Switching rebuilds the walk, the legend, the picker, and the drawing. Advent is the default and reads exactly as it did before.

The Deuteronomy map has 15 nodes, 14 edges, and two paths. "Through the book" reads Moses' last sermon in order, ten stops from the plains of Moab to his grave. "Deuteronomy in the New Testament" sets each Deuteronomy text beside the writer who quotes it, twelve stops. Where a New Testament writer quotes two Deuteronomy texts, that writer stands between them on the path.

The file uses the same schema as the Advent map, with extra `meta` keys that carry the wording for the book: `eyebrow`, `intro_title`, `intro_text`, `path_word`, `subtitle`, `picker_label`, `graph_label`, `path_line_default`, `key_note`, and `tabs`. `path_word` is the word the interface uses for one guided reading, "path" here and "week" for Advent. The Advent file has none of these keys, so it falls back to the copy the page ships with.

Two edge types are new. `quoted_by` is a New Testament writer quoting Deuteronomy. Most of those quotations are marked in the text with a phrase such as "it is written", "Moses said", or "first Moses says"; two are not, and the notes on those stops say so. `book_sequence` is a link Deuteronomy makes inside itself, where the book carries the reader from one of these passages to another in its own words. Both types carry the same `explicit` and `typology` flags as every other edge.

Where a quotation differs in wording from the ESV of Deuteronomy, the edge note gives both wordings. It does not say which Greek text the writer was using. No source available here could settle that, so the notes state the difference and leave the cause alone.

Node ids and path ids are unique across all the books, so a link names the book as well as the stop. `#walk/deut_nt/5` and `#explore/dt_prophet` both open Deuteronomy. `#explore/deuteronomy` opens its map with nothing selected. Advent links are unchanged, including the plain `#explore`.

`data/deeper.json` and `data/confessions.json` are shared between the books, and the Deuteronomy ids were added to both. Advent keeps its existing sermon data in `data/sermons.json`. Deuteronomy sermons live separately in `data/deuteronomy-sermons.json`, so adding the second book does not alter Advent's entries.

Go deepest on the Deuteronomy stops reuses Westminster sections already in `data/confessions.json`, whose text and proofs were checked against the OPC editions in the earlier audit. No new section was added. The OPC proof-text PDFs are page scans with no text layer, so a new section's proofs could not be verified, and the rule is to leave a section out rather than guess at it.

## The Isaiah and Revelation books

Two more books follow the Deuteronomy pattern: `data/isaiah-graph.json`, labeled "Isaiah", and `data/revelation-graph.json`, labeled "Revelation". Each has 23 nodes and two paths, and each uses the same schema and the same `meta` keys as Deuteronomy. Their Go deeper and Go deepest text is in the shared `data/deeper.json` and `data/confessions.json`. Neither has sermon links yet. None were invented.

The Isaiah map has 18 edges. "Through the book" reads sixteen stops in the book's own order, from the opening vision to the new heavens and new earth. "Isaiah in the New Testament" sets Isaiah's words beside the New Testament writers who use them, thirteen stops. The Advent map already has four Isaiah stops (`isaiah`, `prophecy_immanuel`, `prophecy_child`, `jesse_root`). They are unchanged.

The Revelation map has 23 edges. "Through the book" follows John's visions in the order he tells them, sixteen stops. "Revelation and the Old Testament" puts each Old Testament root before the vision that draws on it, sixteen stops.

Three things are new in these two files.

- `ot_echo` is an edge type for shared wording with no citation formula. Revelation never says "it is written", so its Old Testament lines are echoes, and each note says what is shared and what differs. An echo marked `explicit` is one where the same phrase stands in both texts. Looser links are marked `typology` and drawn dashed.
- `meta.edge_labels` lets a book rename an edge type for the reader. `book_sequence` reads "Next in Isaiah" in one book and "Next in the vision" in the other. Advent and Deuteronomy have no such key and read as before.
- `see_also` on a node points to a stop on another map. It is a list of `id` and `text`. The app shows it under "On another map" as a link, and the browser Back button returns. This is how the Isaiah stops reach the Advent stops for the same verses, and how Isaiah and Revelation reach each other. A target on a book that failed to load is left out.

The Isaiah book's key is `isaiah_book`, not `isaiah`, because the Advent map already has a stop with the id `isaiah` and `#explore/isaiah` must keep opening it. So `#explore/isaiah_book` and `#explore/revelation` open those maps with nothing selected, and `#walk/isaiah_nt/3` or `#explore/rv_lamb` open a stop.

### Disputed passages

Where faithful Reformed readers differ, the stop describes the main views, labels them "Interpretation", and does not choose. On Revelation 20 the amillennial, postmillennial, and historic premillennial views are each described, with what all three share. Dispensational timelines are named and not laid out. The same rule covers the seals, the 144,000, the two witnesses, the woman of chapter 12, the beasts and 666, Babylon, the rider of 19:11, the four broad approaches to the book, and its date. In Isaiah it covers the near meaning of the Immanuel sign, the Servant Songs as one figure, Isaiah 14:12, Isaiah 65:20, and the date of chapters 40 to 66. In the visions, a `book_sequence` edge is the order John tells them in. The join between chapters 19 and 20 is drawn dashed because that order is the disputed point.

## The Ezekiel, 1 Kings, and 2 Kings books

Three more books follow the same pattern: `data/ezekiel-graph.json` (key `ezekiel`), `data/1kings-graph.json` (key `kings1`), and `data/2kings-graph.json` (key `kings2`). The keys for the two books of Kings do not begin with a digit, so `#explore/kings1` and `#explore/kings2` open those maps. Each book has two paths, "Through the book" and "[Book] in the New Testament", and uses the same schema and `meta` keys as Isaiah and Revelation. Their Go deeper and Go deepest text is in the shared `data/deeper.json` and `data/confessions.json`. None has sermon links yet. None were invented.

The Ezekiel map has 24 nodes and 28 edges. "Through the book" reads eighteen stops in the book's own order, from the glory by the Chebar canal to the city named The LORD Is There. "Ezekiel in the New Testament" sets Ezekiel beside the passages that take it up, thirteen stops: John 10, John 3, John 7, John 1 and 2, and Revelation 20 to 22. Most of its `book_sequence` lines are links Ezekiel makes himself, such as the glory that leaves by the east gate in chapter 10 and comes back by it in chapter 43. The Revelation map already had stops on Ezekiel 1 and 47 (`rvo_ezekiel1`, `rvo_ezekiel47`). They are unchanged, and `same_passage` links join them to the Ezekiel stops.

The 1 Kings map has 20 nodes and 24 edges. "Through the book" reads fourteen stops from Solomon's throne to Ahab's last battle. One of them, `k1o_kings_law`, is the law for the king in Deuteronomy 17:14 to 20, set inside the book because 1 Kings measures Solomon by it, in the way the Revelation map holds its Old Testament roots. "1 Kings in the New Testament" has fourteen stops, with Matthew 12:42, Luke 4:25 to 26, James 5:17 to 18, Romans 11:2 to 5, John 2 and Acts 7 on the temple, and Matthew 1 on the royal line.

The 2 Kings map has 19 nodes and 17 edges. "Through the book" reads thirteen stops from Elijah's chariot to Jehoiachin set free in Babylon. "2 Kings in the New Testament" has eleven stops. The link from Elijah to John the Baptist is stated in the New Testament (Luke 1:17, Matthew 17:12 to 13) and is drawn solid. Reading Elisha's miracles as pictures of Jesus is interpretive and drawn dashed. The 2 Kings stop on Hezekiah tells of his trust and reform and points to the Isaiah map for the siege by Sennacherib, which the two books tell in almost the same words, instead of telling it twice.

### Disputed passages in these books

On the temple of Ezekiel 40 to 48 and on Gog and Magog in Ezekiel 38 and 39, the stop describes the symbolic or typological reading held by most Reformed interpreters, fulfilled in Christ, the church, and the new creation, and the literal future reading held by dispensational interpreters, labels both "Interpretation", and does not choose. The dispensational commentary cited for the literal reading is listed on the Sources page under its own heading, "Works from other traditions". The same rule covers the book Josiah found, the reading of the Tel Dan Stele, the date of James, and how Jeremiah 22:30 fits Matthew's genealogy.

## Lines between the books and the All books view

`data/cross-links.json` ties the books together. It adds no stops and changes none. It has three parts.

- `links`: one line from a stop in one book to a stop in another. Each has an `id`, `from` (the earlier text), `to` (the later one), a `type`, `refs`, and a `note` in plain words. The types are `quotation` (the later writer quotes the earlier words and says so), `fulfillment` (a later passage states that the earlier word came true, such as Solomon at the temple or Jehu at Jezreel), `allusion` (shared wording with no citation formula), `typology` (interpretive, drawn dashed, and the note says what Scripture does and does not state), and `same_passage` (two books each have a stop on the same passage). Only add a link the text supports, and quote the ESV exactly.
- `threads`: guided paths across the books, such as "The Lamb". A thread is a list of existing stop ids. Where two neighbouring stops have no line between them the walk shows a dotted join. Three threads follow the Ezekiel and Kings books: "The Lamp for David" traces the line of David from 2 Samuel 7 through the lamp of 1 Kings 11:36 and 2 Kings 8:19, Joash, and Jehoiachin to Christ; "The Glory and the Temple" follows God's glory from Solomon's temple through Ezekiel to the Word made flesh and the city with no temple; and "Elijah and the One Who Comes" follows Elijah to John the Baptist. "The King" now passes through Ezekiel's one shepherd.
- `overview`: the wording for the All books view.

In the app a stop with links shows them under "In other books", as "Also in Isaiah: ..." with the kind of link, the note, and the references. The chip is a plain hash, so it opens the stop in the other book and Back returns. A `see_also` entry that a link already covers is not shown twice.

"All books" is the last button in the book switcher. It is not a file. The app builds it from the books that loaded plus the links. Each book is a box on the map, laid out as on its own map, and the thick lines are the links between books. The Walk tab walks the threads, and the timeline shows every entry from every book. Its hashes are `#explore/all`, `#explore/all/<stop id>`, and `#walk/<thread id>/<step>`. If `cross-links.json` fails to load, the books read as before and the All books button is not shown.

## The timeline

A band above the map sets the map's stops beside world history. It is on every map. The top track holds the Bible dates for the stops of the book that is open. The bottom track holds world history: Egypt's kingdoms and pharaohs, Hammurabi, the Hittites, Assyria and the fall of Samaria, Babylon and the fall of Jerusalem, Cyrus and Persia, Alexander, the Maccabees, Rome, Augustus, Herod, Pilate, and the destruction of the temple. A row of chips under the tracks gives the modern name of each place, such as Ur in southern Iraq.

Hover or choose a stop on the map and its dates light up on the timeline, and the timeline scrolls to them. Tap a date and its note opens over a corner of the map, with the matching stop chosen and framed where there is one. The plus and minus buttons stretch and squeeze the band, and it scrolls sideways. The Timeline button folds it away. On a phone it starts folded.

The scale is not even. A century is drawn as wide as the number of things that begin in it, so the years around the birth of Jesus are not one smear. The band says so, and the axis labels the centuries.

Everything on the band comes from `data/timeline.json`. No date lives in the code. If the file fails to load, the band is hidden and the map reads as it did before.

### Timeline fields

`events` holds the dated entries and `places` holds the modern place names.

- `id`: stable key.
- `track`: `bible` or `world`. Events only.
- `label`: name shown to the reader.
- `date`: events only. `start` and `end` are whole years, negative for BC, so 1446 BC is `-1446`. `end` is `null` for a single year. `display` is the wording the reader sees, such as "c. 1446 to 1406 BC".
- `modern`: places only. Where the place is today.
- `note`: a short explanation in plain words.
- `source`: a Scripture reference for a Bible entry. For world history, a standard reference named at the level of the work, with Scripture beside it where Scripture speaks of the same event.
- `certainty`: `firm`, `approximate`, `disputed`, `traditional`, or `undated`. The file's top level `certainty` object holds the sentence the reader sees for each.
- `alternatives`: optional. The other view on a disputed date. Each has `display` and `note`. One that also has `start` is drawn on the band as its own dashed marker.
- `nodes`: the map stops the entry belongs to. This is the link between the band and the map.
- `books`: optional. Limits an entry to the maps it names: `advent`, `deuteronomy`, `isaiah_book`, `revelation`, `ezekiel`, `kings1`, or `kings2`. Without it the entry shows on every map.

### Timeline rules

- Do not invent an event or a date. Leave an entry out before guessing at it.
- Every early date carries "c." for about. Write a range with the word "to".
- Nothing in Genesis 1 to 11 carries a year. Such an entry has `start: null` and `certainty: undated`, and the band draws it in a box marked as not dated.
- Where scholars differ, keep one primary date and put the other view under `alternatives`. Do not pick silently. A `disputed` entry must have an alternative.
- The early date of the Exodus (c. 1446 BC, from 1 Kings 6:1) is primary. The late date (c. 1260s BC) is always shown beside it. The dates for Abraham, Jacob, Sinai, the wilderness, and Deuteronomy are counted from the early date and say so.
- The Bible does not name the pharaoh of the Exodus, so the notes on Thutmose III and Ramesses II call the link a suggestion.
- Revelation is dated c. AD 95, under Domitian, following Irenaeus. The date before AD 70 is shown beside it as a minority view. Isaiah 40 to 66 and Daniel 7 keep the books' own dating as primary and show the later critical dates beside them.
- Every stop on every map has at least one dated entry.
- The world history dates were written from the standard references named in each entry. They have not yet had the line by line check against sources that the rest of the site has had in `AUDIT.md`.

## Sources and bibliography

Every stop, line, cross link, path, and date names what it rests on. Scripture comes first. For an interpretive or typological claim, a historical date, or a statement of doctrine, the site also names a work.

`data/sources.json` holds the citations. It has seven parts.

- `works`: every work cited, with full publication details. `group` puts it under a heading on the Sources page. `short` is the name used in a Sources line.
- `nodes`: citations for a stop, under its id.
- `edges`: citations for a line on a map. The key is the two stop ids joined by `>`, as `from>to`.
- `links`: citations for a line between books, under its id in `data/cross-links.json`.
- `paths`: citations for a path or a thread, under its id.
- `timeline`: the works behind a dated entry, under its id in `data/timeline.json`. The entry's own `source` field is unchanged and still shown.
- `scripture`: extra Scripture references for a stop's Sources line.

A citation is `work` (an id from `works`), `at` (the section, chapter, or verse commented on), and `says` (one plain sentence on what the work is cited for).

In the app each stop ends with a Sources block: its Scripture references, then the works, each a link to the full entry. The Westminster sections a stop already quotes under Go deepest are added from `data/confessions.json`, so do not repeat them in `sources.json`. Under Go deeper, each line in "How it connects" has its own Sources line, and so does each entry under "In other books". A timeline note keeps its Source line and adds links to the bibliography. The Sources tab, at `#sources`, lists every work. `#sources/<work id>` opens the page at one work.

### Rules for citations

- Never invent a citation.
- Cite a work only for what it says. If the work has not been read at that place, cite the place and leave `says` empty, or say only that the work comments there.
- Cite only as closely as has been checked: the author, the title, and the chapter or the verse commented on. Give a page number only when it was confirmed in the book itself.
- Prefer Reformed sources: the Westminster Standards by section, Calvin, and the standard Reformed works already in the list.
- Where faithful Reformed teachers differ, cite a work for each view and do not take a side. Revelation 20 is the main case.
- If a claim has no checked source, soften the claim to what Scripture states, or list it as source needed in the pull request. Do not guess.
- No en dashes or em dashes. Write ranges with the word "to".

## Comments and requests

The form posts to a Cloudflare Worker. The Worker opens a public GitHub issue in this repository for each submission, labels it `map-request`, and adds a short reply. A GET to the same Worker returns the labeled issues and their comments, stripped of HTML, so the site can list them. Nothing is stored anywhere else.

The GitHub token never reaches the browser. It lives in the Worker as a secret.

`config/requests.js` holds the two public values, the Worker endpoint and the Turnstile site key. While `endpoint` is empty the site shows "Requests open soon" and no form.

To open it:

1. `cd worker` and `npx wrangler deploy`.
2. `npx wrangler secret put GITHUB_TOKEN`. Use a fine grained token limited to this repository, with read and write on Issues and nothing else.
3. Make a Turnstile widget in the Cloudflare dashboard for the site's domain, then `npx wrangler secret put TURNSTILE_SECRET`.
4. Put the Worker URL in `endpoint` and the Turnstile site key in `turnstileSiteKey` in `config/requests.js`, then push.

`worker/wrangler.toml` carries the three plain settings: `REPO`, `LABEL`, and `ALLOWED_ORIGIN`. The Worker rate limits to five submissions an hour for each address, drops anything that fills the hidden Company field, and refuses an origin that is not `ALLOWED_ORIGIN`.

Issues created this way are public, and so are the names people type. The form says the submission is read. It does not promise privacy.

## Narration

Every stop's Go deeper reading can be heard as well as read. Open Go deeper and tap Listen. The player has play and pause, a bar to move through the recording, speeds of 1x, 1.25x, and 1.5x, and two voices: Heart (a woman) and Michael (a man). The site remembers the voice a reader chose. Nothing plays until the reader taps Listen, and a phone downloads nothing until then. Moving to another stop stops the audio. If a recording is missing, the player does not appear.

The narration reads, in order: the stop title, The story paragraphs, each key passage (its reference, then the verse as written), and the How it connects text. It does not read the questions, the New Testament section, or the word study. The weekly readings are not narrated.

The recordings were made ahead of time with Kokoro (Kokoro-82M), an open-source voice model under the Apache 2.0 license, with the voices `af_heart` and `am_michael` at speed 0.95. They are mono MP3 files, 64 kbps. They live in `audio/heart/` and `audio/michael/`, one file per stop id. `audio/manifest.json` lists each stop and the length of each voice's file in seconds. The site reads the manifest to decide whether to show the player. All together they come to about 5.6 hours for Heart and 6.2 hours for Michael and 325 MB on disk.

The text is changed only as far as speech needs. A Bible reference is spoken in full, so `Isaiah 53:4-6` becomes "Isaiah, chapter 53, verses 4 through 6" and is never read as a time of day. `1 Kings` becomes "First Kings", `Westminster Confession 8.6` becomes "Westminster Confession, chapter 8, section 6", and a regnal number like `Shalmaneser III` becomes "Shalmaneser the Third". Book abbreviations, `v.`, and `vv.` are expanded. URLs, bracketed citation markers, and source lists are left out. Scripture is read exactly as written.

### Re-render the narration

Rendering runs on a Mac in the Kokoro virtual environment. The script is `tools/render_narration.py`. CPU is faster than MPS for this model on an Apple Silicon Mac, so it uses the CPU. A full run takes about 55 minutes per voice.

```bash
~/scarlet/voice/venv/bin/python tools/render_narration.py --repo .
```

The script is safe to stop and start again. It skips any file that already exists and is not empty, and it writes each file in one step, so an interrupted run never leaves half a file. At the end it rewrites `audio/manifest.json` from the files on disk.

- To re-record a stop after its text changes, delete its two MP3 files and run the script again. Use `--only <stop id>` to render just that stop.
- To see exactly what will be spoken, without making audio, add `--dump`.
- To rebuild only the manifest, add `--manifest-only`.
- `--bitrate 48k` makes smaller files. GitHub Pages sites must stay under 1 GB.

The deploy workflow copies the whole `audio/` folder to the site.

## Run it locally

The app is static. It has no build step and no server of its own. The browser loads the seven graph files in `data/`.

From the project folder:

```bash
python3 -m http.server 8080
```

Then open http://localhost:8080

Opening `index.html` as a file will not load the map. Browsers block that fetch. Use a local web server.

Any other static server works too. For example: `npx --yes serve`.

The graph library is included in `vendor/` (Cytoscape.js and dagre, both MIT licensed), so the map works without a network connection once the page is served. The two files come to about 650KB, so the page does not fetch them until a reader opens the map. The walk never needs them. The app runs the dagre layout itself and routes each line left to right from it. The reading font, Source Serif 4, is served from `fonts/` under the SIL Open Font License (see `fonts/OFL.txt`). Interface text uses the system sans serif.

## GitHub Pages

`.github/workflows/pages.yml` publishes the site on every push to `main`. The workflow copies the static files and deploys that folder with GitHub Actions. There is nothing to compile.

After Pages is enabled, the default address for this repository is:

https://netpaddler.github.io/Scarlett-thread/

The repository name is `Scarlett-thread`, so the address uses that spelling.

### What Pete needs to do

1. Merge the pull request into `main`.
2. On GitHub, open the repository Settings, then Pages.
3. Under Build and deployment, set Source to GitHub Actions.
4. Open the Actions tab and confirm the "Deploy to GitHub Pages" workflow succeeds. The first run can wait until a maintainer approves the `github-pages` environment. Approve it if GitHub asks. If the first run failed because Pages was still turned off, use Re-run jobs after step 3.
5. Open the Pages URL above. Settings, then Pages, also shows the live URL after a successful deploy.

If the repository is private, GitHub Pages for a private repository depends on the account plan. A public repository can serve this site on the free plan.

The ESV excerpts and references were independently checked against esv.org in November 2026. The app copies those quotes as they are and does not rewrite them.

## Project layout

- `index.html`, `styles.css`, `app.js`: the site.
- `data/advent-graph.json`: the Advent map.
- `data/deuteronomy-graph.json`: the Deuteronomy map.
- `data/isaiah-graph.json`: the Isaiah map.
- `data/revelation-graph.json`: the Revelation map.
- `data/ezekiel-graph.json`: the Ezekiel map.
- `data/1kings-graph.json`: the 1 Kings map.
- `data/2kings-graph.json`: the 2 Kings map.
- `data/sermons.json`: Faith Presbyterian sermon links for Advent nodes.
- `data/deuteronomy-sermons.json`: Faith Presbyterian sermon links for Deuteronomy nodes.
- `data/confessions.json`: Westminster Confession and Catechism quotations for each stop.
- `data/deeper.json`: the Go deeper reading for each stop and each week.
- `data/timeline.json`: the dates, world history, and modern place names for the timeline band.
- `data/sources.json`: the works cited, and which work is cited where.
- `vendor/`: Cytoscape.js and dagre.
- `fonts/`: Source Serif 4 and its license.
- `config/requests.js`: the public endpoint and site key for the form.
- `worker/`: the Cloudflare Worker behind Comments/Requests.
- `audio/`: the Go deeper narration, one MP3 per stop for each voice, and `manifest.json`.
- `tools/render_narration.py`: renders the narration with Kokoro.
- `favicon.svg`: the mark.
- `.github/workflows/pages.yml`: the Pages deploy.
