"""The source of every skill in this repo. scripts/build.py writes skills/<name>/SKILL.md, skills.json and the README
table from it, and adds the shared parts (tools, finish, REST fallback) so every skill ends the same way.

Each skill: name, title (sentence case), blurb (one line for galleries), description (the trigger, for the agent),
kind (the main chart kind, picks the PNG step), prompt (the example prompt we ran), body (the steps, markdown).
"""

SKILLS = [
    dict(
        name='tier-list-from-url',
        title='Tier list from any page',
        blurb='Paste a link to a list, an article or a ranking and get it back as a tier list with logos.',
        description='Turn the list on any web page (an article, a "best of" post, a Wikipedia list, a docs page, a product directory) into a tier list with logos or pictures on tierlistmaps.com, then give an edit link and a PNG. Use when someone pastes a URL and says "tier list this", "rank these", "make a tier list from this page", or pastes a long list of names.',
        kind='tier',
        prompt='Make a tier list from https://en.wikipedia.org/wiki/List_of_Pixar_films (feature films only), ranked by how well each one holds up.',
        body='''
1. Read the page. Use your web fetch tool, or `curl -sL <url>` and read the HTML. If the person pasted the list itself, use that.
2. Pull out the list: 8 to 40 items is the sweet spot. Drop navigation, ads and duplicates. Keep the names short ("Toy Story 2", not "Toy Story 2 (1999 film)").
3. Pick the ranking rule. Use the person's rule if they gave one. If not, pick one that fits the page and say it in the subtitle ("Ranked by how well they hold up").
4. Pick a picture source for each item:
   - companies, apps, sites, brands: `domain` (for example `linear.app`); the server fetches the logo.
   - films, games, books, characters, people: `imageQuery` with the name, and `imageSearch: "web"` for posters and covers (a personal ranking), or leave the default free search for Creative Commons pictures.
   - anything else: `imageQuery`, or no picture (a text tile).
5. `create_map` with `mode: "tier"`, a short title, `subtitle` with the rule and the source ("From Wikipedia, ranked by rewatch value"). Keep the default tiers S to D unless the person wants others.
6. `add_items` with every item and its `tier`. Spread them: about 10% in S, 20% in A, 35% in B, 25% in C, 10% in D.
''',
    ),
    dict(
        name='github-stars-tier-list',
        title='Rank my GitHub stars',
        blurb='Give a GitHub username and get their starred repos as a tier list with owner avatars.',
        description='Rank the repositories a GitHub user has starred (or any list of repos) on a tier list with each owner\'s avatar, on tierlistmaps.com, then give an edit link and a PNG. Use when someone says "rank my GitHub stars", "tier list of my starred repos", "rank these repos", or gives a GitHub username and asks for a ranking.',
        kind='tier',
        prompt='Rank the GitHub stars of the user simonw: the 30 most recent, tiered by how useful they look day to day.',
        body='''
1. Get the stars. With the GitHub CLI: `gh api "users/<user>/starred?per_page=100" --paginate --jq '.[] | {full_name, description, stargazers_count, html_url, owner: .owner.avatar_url}'`. Without it: `curl -s "https://api.github.com/users/<user>/starred?per_page=100"` (no token needed for public stars, 60 requests an hour). For "my stars" ask for the username, or use `gh api user/starred` when the person is signed in.
2. Keep 10 to 40 repos. By default take the most recent stars; if the person asks for "all", take the top 40 by stars.
3. Pick the ranking rule: the person's, or "how much I would miss it" judged from the description. Another good one: by stars (S over 50k, A over 10k, B over 2k, C over 500, D the rest). Say the rule in the subtitle.
4. `create_map` with `mode: "tier"`, a title like "<user>'s GitHub stars, ranked".
5. `add_items`: `label` is the repo name (without the owner, 12 characters or fewer when you can), `sub` a 3 to 6 word summary, and the `tier`. For the picture, use the repo's `homepage` as `domain` when it has its own site (it gives a real logo); otherwise use `imageUrl` with the owner's avatar (`https://avatars.githubusercontent.com/u/<id>?v=4`, a public PNG). When one owner has many of the repos, prefer homepages so the list is not the same face over and over.
''',
    ),
    dict(
        name='playlist-tier-list',
        title='Rank my playlist',
        blurb='Paste a Spotify, Apple Music or Last.fm export and get your artists or albums as a tier list.',
        description='Turn a pasted music export (a Spotify playlist CSV from Exportify, an Apple Music or YouTube Music list, Last.fm top artists, or any "artist - track" list) into a tier list of artists, albums or tracks with pictures on tierlistmaps.com, then give an edit link and a PNG. Use when someone pastes a playlist or a listening history and says "rank this", "tier list my playlist", "rank my top artists" or "my Spotify wrapped as a tier list".',
        kind='tier',
        prompt='Here is my playlist export (Exportify CSV): <pasted rows>. Rank the artists in it as a tier list.',
        body='''
1. Read the export. Exportify CSV has the columns "Track Name", "Artist Name(s)", "Album Name", "Added At"; Last.fm has artist and play count; a plain list is usually "Artist - Track". Parse what is there.
2. Choose what to rank: artists (the default), albums or tracks. Count how often each appears (or use the play counts) and keep the top 12 to 40.
3. Tier rule: by plays or appearances unless the person gives a rule. Top 10% in S, then A, B, C, D. Put the count in `sub` ("14 tracks").
4. `create_map` with `mode: "tier"`, title like "My playlist, ranked by artist", subtitle with the source ("From 212 tracks in Late night drive").
5. `add_items` with `label` (the artist or album), `imageQuery` set to the artist or "album name artist" and `imageSearch: "web"` (a personal ranking: the server keeps the first picture whose title names every word), and the `tier`.
6. Never ask for a Spotify login or token: work only from what the person pasted.
''',
    ),
    dict(
        name='competitor-2x2',
        title='Competitor 2x2 from a domain',
        blurb='Give your domain, get your rivals on a positioning map with their logos.',
        description='Make a competitor positioning map (a 2x2 quadrant) from one company domain on tierlistmaps.com: find the main competitors, choose two axes that split the market, and place every company with its logo, then give an edit link and a PNG. Use when someone says "competitor map for acme.com", "positioning map of our market", "put our competitors on a 2x2", or "where do we sit against X and Y".',
        kind='quadrant',
        prompt='Make a competitor 2x2 for linear.app.',
        body='''
1. Learn what the company does: fetch its home page (web fetch or `curl -sL`) and read the title, the headline and the pricing page if there is one.
2. Find 8 to 15 real competitors. Use web search ("<company> alternatives", "<company> vs"), review sites and comparison pages. Keep companies with their own website; you need each one's domain.
3. Pick two axes that split this market, each a real trade-off buyers make. Good pairs: self-serve to sales-led, simple to powerful, cheap to premium, horizontal to vertical, open source to closed. Name the ends short: `axes: {left, right, bottom, top}`. Add `corners` that read like verdicts ("Fast and focused", "Heavy but complete").
4. Place each company with `x` and `y` from -1 to 1, based on what you read (pricing, feature lists, who they sell to). Spread them out; do not stack logos at 0,0.
5. `create_map` with `mode: "quadrant"`, title like "Where Linear sits in project tools", `accentWord` set to the company name, and `subtitle` with the basis ("Placed from public pricing and feature pages, Dec 2026").
6. `add_items` with `label`, `domain` and `x`, `y` for every company, the person's own company included.
7. In your reply, list one line per company on why it sits where it does, so the person can check it before sharing.
''',
    ),
    dict(
        name='csv-country-map',
        title='Map of countries from a CSV',
        blurb='Paste a CSV with a country column and a number: get a colored map with a legend.',
        description='Turn a CSV or table with a country (or US state) column and a number column into a colored map (choropleth) with a legend on tierlistmaps.com, then give an edit link and a PNG. Use when someone pastes data by country or state, or says "map this CSV", "make a choropleth", "color the countries by", "heat map of countries" or "map of US states by".',
        kind='geo',
        prompt='Map this CSV of population density in Europe: <pasted rows>.',
        body='''
1. Read the data. Find the place column (country names or ISO codes, or US states, German states, French regions...) and the value column. If several numbers, ask which one, or pick the one in the title.
2. Pick the region: `europe`, `world`, `africa`, `asia`, `namerica`, `samerica`, `oceania`, `mena`, or a country code (`us`, `de`, `fr`, `gb`, `in`, `br`...) for its states or regions.
3. Turn values into levels 0 to 4 by quantiles (the top fifth is 4). Keep the exact numbers for the notes.
4. `create_map` with `mode: "geo"`, `region`, a title that says what is colored ("Coffee per person in Europe"), `subtitle` with the source and year, and `legend: {label, lo, hi}` with the real range ("kg per person", "2 kg", "12 kg").
5. Color the map: `set_levels({mapId, token, levels: {"FI": 4, "DE": 3, ...}})`. With the REST API it is `PUT /api/v1/maps/<id>/levels` with `{"levels": {...}, "legend": {...}}`.
6. Add 3 to 6 note cards for the extremes: `add_items` with `{country: "FI", title: "Finland", body: "12 kg a person, the most in the world"}`. Notes color their country at full strength, so set `level` on each note to its real level.
7. For categories instead of numbers ("drives on the left", "uses the euro"), use `steps` with your own labels and give each place a step label as its level.
''',
    ),
    dict(
        name='how-cooked-map',
        title='How cooked is your X',
        blurb='The viral "how cooked is your stack" map for any topic: 20 to 34 habits from cooked to cracked.',
        description='Make a "How cooked is your X?" map on tierlistmaps.com: a 2x2 with Cooked to Cracked across and an outcome up the side, filled with 20 to 34 short, funny, true-to-life habits, then give an edit link and a PNG. Use when someone says "how cooked is my stack", "how cooked is your outbound", "cooked or cracked map", or wants a funny viral map about habits in a job, hobby or tool.',
        kind='quadrant',
        prompt='Make a how cooked is your product launch map.',
        body='''
1. Pick the topic and the outcome axis. Across is always `left: "Cooked"`, `right: "Cracked"`. Up the side is what the habit gets you: for outbound "Books meetings" (top) to "Gets you blocked" (bottom); for a launch "Gets users" to "Gets ignored"; for a stack "Ships" to "Breaks prod".
2. Write `corners` as four short verdicts: `tl` "Cooked but it works", `tr` "Cracked and it works", `bl` "Cooked and it shows", `br` "Cracked, nobody noticed".
3. Write 20 to 34 habits. Each `label` is 2 to 5 words, specific and recognizable ("Launching on a Friday", "Waitlist of 12 people", "Changelog nobody reads"). Some get a `sub`: one dry line that lands the joke ("it worked once, in 2019"). Specific beats generic; no insults about people or groups.
4. Place each with `x` (-1 cooked to 1 cracked) and `y` (-1 bad outcome to 1 good). Use all four corners, and put a few in surprising places: that is what people share.
5. `create_map` with `mode: "quadrant"`, `title: "How cooked is your *launch*?"` (the stars color the word), `subtitle` like "28 launch habits. Which ones are yours?", `footer: "Send this to the founder who launched on a Friday"`.
6. `add_items` with all the habits. Habits that are tools or companies get a `domain` so their logo shows; the rest are text.
7. For a country version ("how cooked is each country at X"), use the csv-country-map skill style instead: `mode: "geo"` with one funny note per country.
''',
    ),
    dict(
        name='alignment-chart',
        title='Alignment chart of anything',
        blurb='Put a show\'s characters, your team or your friends on the 3x3 alignment chart, and open it to a crowd vote.',
        description='Make an alignment chart (the 3x3 Lawful/Neutral/Chaotic by Good/Neutral/Evil grid, or custom rows and columns) of a show\'s characters, a team, friends, brands or anything else on tierlistmaps.com, and on request publish it as a crowd vote on alignmentchart.app, then give an edit link and a PNG. Use when someone says "alignment chart of", "DnD alignment chart", "lawful good chaotic evil", or "make a chart my friends can vote on".',
        kind='grid',
        prompt='Make an alignment chart of the main characters of The Office (US), and open it to a crowd vote.',
        body='''
1. List the entries: 9 to 18 characters or people. For a show, pick the ones everyone knows. For a team or friends, use the names the person gives.
2. Place each one: `row` is Good, Neutral or Evil; `col` is Lawful, Neutral or Chaotic. One or two per square. Write a short `sub` with the reason ("follows every rule, for evil").
3. Custom charts: give `rows` and `cols` to `create_map` ("Cooks / Orders in" by "Early / On time / Late").
4. Pictures: characters get `imageQuery` with `imageSearch: "web"` ("Dwight Schrute"); companies get `domain`. Real private people (a team, friends) stay text tiles unless the person gives photo URLs.
5. `create_map` with `mode: "grid"` and a title. To also open it to a crowd vote on alignmentchart.app, add `crowd: {entries: [...names]}` (and `fast: true` for a group chat or a stream, so every square is open at once). Only do this for public topics (shows, games, brands) or when the person asks for it: a crowd chart is public by link and can be listed on the site.
6. `add_items` with every entry and its `row` and `col`.
7. Give the `crowdUrl` too when there is one: friends vote square by square, with no account.
''',
    ),
    dict(
        name='weekly-news-tier-list',
        title='Weekly news tier list',
        blurb='This week in any field, ranked from "changes everything" to "already forgotten".',
        description='Make a tier list of this week\'s news in a field (AI, crypto, football, gaming, a market) on tierlistmaps.com: find the real stories, rank them from "Changes everything" to "Already forgotten" with the source logos, then give an edit link and a PNG. Use when someone says "weekly news tier list", "rank this week in AI", "news recap as a tier list", or wants a recurring Friday post.',
        kind='tier',
        prompt='Make a tier list of this week\'s AI news.',
        body='''
1. Find the week's stories with web search or news search: the last 7 days only. Aim for 10 to 20 real stories. Check the date of each one; drop anything older.
2. Each story is one tile: `label` is the short name of the thing in the news, 12 characters or fewer ("Gemini 4", "Qwen4 35B", "Nvidia -9%"), and `sub` is the headline in one line ("Google ships real-time voice models").
3. Picture: the main company in the story (`domain`, for example `openai.com`), else the publisher's domain.
4. Tiers: `["Huge", "Big", "Okay", "Meh", "Gone"]` (short, so the PNG shows them whole), or the person's own.
5. `create_map` with `mode: "tier"`, the tiers, a title like "This week in AI, ranked", `subtitle` with the dates and the scale ("1 to 7 Dec 2026. Huge = changes everything, Gone = already forgotten"), and `footer` for the author if they gave a name.
6. `add_items` with every story in its tier.
7. In the reply, list each story with its source link, so the person can check it before posting. Never make up a story: if the week was quiet, use fewer items.
''',
    ),
    dict(
        name='starter-pack',
        title='Starter pack from a topic',
        blurb='"The indie hacker starter pack": 6 to 9 framed items with captions, from one topic.',
        description='Make a starter pack meme (a framed collage of logos or photos, each with a caption) for any topic on tierlistmaps.com, then give an edit link and a PNG. Use when someone says "starter pack", "the X starter pack", "make a starter pack meme", or "everything a new X needs".',
        kind='starter',
        prompt='Make the indie hacker starter pack.',
        body='''
1. Pick 6 to 9 items that together paint the stereotype: tools, objects, habits and one or two quotes. Specific and affectionate beats mean.
2. `label` is the caption on the tile ("Stripe account, no customers"); `sub` is an optional second line.
3. Pictures: tools and brands get `domain` (`stripe.com`); objects and places get `imageQuery` ("mechanical keyboard"); a quote can stay a text tile.
4. `create_map` with `mode: "starter"` and `title: "The *indie hacker* starter pack"`.
5. `add_items` with all of them. Items go in the first section by default, which is what a starter pack wants.
''',
    ),
    dict(
        name='iceberg-chart',
        title='Iceberg chart from a topic',
        blurb='What everyone knows at the tip, what only insiders know at the bottom.',
        description='Make an iceberg chart of a topic (a game, a fandom, a programming language, a company, a field) on tierlistmaps.com: 15 to 30 facts or references from what everyone knows at the tip to what only insiders know at the bottom, then give an edit link and a PNG. Use when someone says "iceberg chart", "the X iceberg", "iceberg meme", or "deep lore of".',
        kind='iceberg',
        prompt='Make the JavaScript iceberg.',
        body='''
1. Pick 4 or 5 bands from the tip down, for example `["Everyone knows", "Devs know", "Seniors know", "Spec readers know", "Only TC39 knows"]`.
2. Write 15 to 30 entries: real facts, references and in-jokes, each 2 to 6 words. The tip gets the famous ones; each band down gets more obscure. Every entry must be true or a real in-joke of that community: check the obscure ones.
3. Add `sub` with a short hint on the deeper entries, so outsiders can look them up.
4. `create_map` with `mode: "iceberg"`, `bands`, and `title: "The *JavaScript* iceberg"`.
5. `add_items` with each entry and its `band` (the band name). Logos (`domain`) work for products and libraries.
''',
    ),
    dict(
        name='classroom-activity',
        title='Classroom sorting activity',
        blurb='A teacher\'s ranking or sorting activity: students join with a code, sort the items, the class sees the results.',
        description='Set up a classroom activity on tierlistmaps.com: a map of items students sort (a tier list, a Venn diagram, a grid, an iceberg or a map of countries to rate), then a class session with a join code, a QR code, a printable worksheet and a teacher view with the class results. Use when a teacher says "make a sorting activity", "classroom quiz map", "students rank", "class activity on", "geography quiz", or "Venn diagram for my class".',
        kind='tier',
        prompt='Make a sorting activity for my 6th grade science class: students sort the eight planets and Pluto into rocky planets, gas giants and ice giants.',
        body='''
1. Pick the board for the lesson:
   - sort into groups: `mode: "venn"` with `sets` (2 or 3), or a market map with `sections`.
   - rank: `mode: "tier"` with tiers that fit ("Most important", "Important", "Least important").
   - two traits at once: `mode: "grid"` with `rows` and `cols`.
   - rate places: `mode: "geo"` on a region (`europe`, `us`...); students rate each place on a scale.
2. `create_map` with a clear title and a `subtitle` that is the instruction students see ("Put each planet where it belongs").
3. `add_items` with 6 to 24 items and pictures (`imageQuery` for planets, animals, places; `domain` for brands). Leave positions out: students do the sorting. For geo maps, items are not needed: the session lists the places.
4. Start the class session (REST, there is no MCP tool for it yet):
   `curl -s https://tierlistmaps.com/api/class -H "authorization: Bearer <editToken>" -H 'content-type: application/json' -d '{"mapId":"<mapId>"}'`
   For a geo map add a rating scale, for example `"scale": ["Never been", "Want to go", "Been there"]`.
5. The answer has `joinUrl` (students open it and type their name), `qrUrl` (put it on the board), `worksheetUrl` (a printable PDF) and `teacherUrl` (the teacher view with the class results; keep it private). Give all four. Sessions last a school day.
6. Also give the edit link and the PNG of the answer key: place the items yourself on a copy only if the teacher asks for one.
''',
    ),
    dict(
        name='tech-market-map',
        title='Tech stack market map',
        blurb='A market map of any category, logos packed into labeled boxes.',
        description='Make a market map (a landscape of companies or tools grouped into labeled category boxes with their logos) for a market or a tech stack on tierlistmaps.com, then give an edit link and a PNG. Use when someone says "market map", "landscape of", "AI agent landscape", "map of the X stack", "ecosystem map", or "our stack on one slide".',
        kind='marketmap',
        prompt='Make a market map of the AI coding tools landscape.',
        body='''
1. Define 4 to 9 categories that split the market without overlap ("IDE agents", "CLI agents", "Code review", "App builders", "Testing").
2. Find 4 to 12 real companies or tools per category with web search. Each needs a real website (`domain`), because the logo is the point.
3. For "our stack", ask what the team uses, or read it from `package.json`, `requirements.txt` or the repo's README, and group it (Frontend, Backend, Data, Infra, Monitoring).
4. `create_map` with `mode: "marketmap"`, `sections` (the category names, in reading order), a title like "The AI coding tools landscape" and a `subtitle` with the date ("Dec 2026").
5. `add_items` with `label`, `domain` and `section` for each. Up to 150 per call, 300 per map.
6. A market map is only as good as its logos: check the `logo` of every added item (see Checks). Fix the misses with the company's main domain. If that fails, drop the company: an empty box looks broken.
''',
    ),
    dict(
        name='bracket',
        title='Bracket from a list',
        blurb='Seed a list into a bracket, play every matchup, and get the winner\'s path as a chart.',
        description='Run a bracket (a knockout tournament) on any list of 4, 8 or 16 things: seed them, decide every matchup with the person or by a stated rule, and draw the result as a bracket tree with pictures on tierlistmaps.com, then give an edit link and a PNG. Use when someone says "bracket", "tournament of", "march madness of", "which is the best X, head to head", or "8 snacks enter, 1 leaves".',
        kind='flow',
        prompt='Make an 8-snack bracket and pick the winners yourself: pizza, tacos, sushi, ramen, burgers, dumplings, fries, nachos.',
        body='''
1. Take 4, 8 or 16 entries (pad with byes, or cut to the best 16). Seed them: the person's order, or your best guess at strength.
2. Play it out: ask the person to pick each matchup round by round (one message per round, all the matchups in it), or, if they say "you pick", decide by a rule you state ("tastier at 2am").
3. Draw the result as a tree with the champion on top. `create_map` with `mode: "flow"`, a title like "Best snack, the bracket" and `subtitle` "8 snacks, 7 matchups, 1 winner".
4. Add it one round at a time, top down, because each box needs its parent's id:
   - `add_items([{label: "Pizza", sub: "Champion", shape: "end", imageQuery: "pizza"}])` and keep the returned id.
   - the two finalists with `parent: <champion id>` and `sub: "Final"`.
   - each finalist's two semifinal entries with `parent: <that finalist's id>` and `sub: "Semifinal"`, and so on down to round 1.
   The same entry appears once per round it reached; that is how a bracket reads.
5. Pictures: `domain` for brands, `imageQuery` for anything else.
6. If the list is a tierlistmaps template (`list_presets`, or a `tierlistmaps.com/t/<slug>` link), also offer the live bracket where a group votes each matchup from their phones: see the stream-overlay skill with `"kind": "bracket"`.
''',
    ),
    dict(
        name='stream-overlay',
        title='Stream overlay with live votes',
        blurb='Chat votes from their phones, the tier list fills on stream: an OBS browser source in one step.',
        description='Set up a live vote for a stream, a class or a meetup on tierlistmaps.com: the audience votes from their phones with a join code, and a browser-source overlay for OBS or Streamlabs shows the tier list, bracket or alignment chart filling in live. Use when someone says "stream overlay", "let chat vote", "OBS tier list", "live tier list with my viewers", "Twitch vote", or "audience vote at a meetup".',
        kind='tier',
        prompt='Set up a live tier list vote of the Pokemon starters for my stream tonight.',
        body='''
1. Live votes start from a template. Find one: `list_presets` (MCP) or `curl -s https://tierlistmaps.com/api/v1/presets`, and match the topic; or take the `tierlistmaps.com/t/<slug>` link the person gives. Use the slug (the part after `/t/`).
2. Pick the kind: `tier` (a tier vote, item by item), `bracket` (head to head), `winner` (winner stays on), `square` (an alignment chart vote) or `region` (a map vote). Not every template fits every kind; the API says so.
3. Start it (REST):
   `curl -s https://tierlistmaps.com/api/live -H 'content-type: application/json' -d '{"template":"<slug>","kind":"tier","count":12,"order":"fans","timer":20}'`
   `count` is how many items (0 for all), `order` is `fans` (the most voted first), `random` or `list`, `timer` the seconds per round. Add `"public": true` to list it on tierlistmaps.com/live/now.
4. The answer has:
   - `hostUrl`: the host controls (next round, close a round). Keep it private.
   - `joinUrl` and `qrUrl`: show these to the audience; they vote with no account.
   - `overlayUrl`: add it in OBS as a Browser Source (1920x1080, "Shutdown source when not visible" off). It updates within a second of each vote.
   - `editUrl` and `mapId`: the result map, to export as a PNG at the end.
5. Tell the person: open `hostUrl` before going live, put the QR on screen, press Next round for each item. The vote lasts a few hours.
''',
    ),
    dict(
        name='meme-chart',
        title='Meme charts',
        blurb='Bell curve, 5 levels of, how it started vs how it\'s going, hype cycle and Dunning-Kruger, from one line.',
        description='Make a meme chart on tierlistmaps.com: the IQ bell curve meme, "5 levels of X", "how it started vs how it\'s going", a hype cycle or a Dunning-Kruger curve, with logos, then give an edit link and a PNG. Use when someone says "bell curve meme", "midwit meme", "levels of", "how it started how it is going", "hype cycle of", "Dunning-Kruger of", or "make a meme about".',
        kind='bell',
        prompt='Make the bell curve meme about database choice: the dumb guy and the genius both say "just use Postgres".',
        body='''
Pick the format that fits the joke:
- **Bell curve** (`mode: "bell"`): `quotes: [left, middle, right]`, where the two ends say the same simple thing and the middle overthinks it. Optional `names` under the three people (default IQ 55, IQ 100, IQ 145). Items (logos) go in a `zone`: "left", "middle" or "right".
- **5 levels of X** (`mode: "levels"`): `sections` from lowest to highest, each `{name, note}` ("Level 1: console.log"). Items are logos on a step (`section`).
- **How it started vs how it is going** (`mode: "started"`): `sections: ["How it started", "How it's going"]`; each item is a picture with a `label` and a date in `sub`, in its `section`.
- **Hype cycle** (`mode: "hype"`): items with `phase` (trigger, peak, trough, slope, plateau) or `at` from 0 to 100.
- **Dunning-Kruger** (`mode: "dk"`): items with `phase` or `at` along confidence against competence.

Steps:
1. Write the joke first: it must work as one sentence.
2. `create_map` with the mode, a title, and the mode's fields above.
3. `add_items` with logos (`domain`) or pictures (`imageQuery`) in their zones, steps, sections or phases.
''',
    ),
    dict(
        name='spreadsheet-to-chart',
        title='Turn a spreadsheet into a chart',
        blurb='Paste rows from Sheets or Excel: get the right chart (2x2, tier list, leaderboard, radar, funnel, map).',
        description='Turn a pasted spreadsheet, CSV or table into the chart that fits its shape on tierlistmaps.com (a 2x2 from two number columns, a tier list or leaderboard from one score, a radar from several scores, a funnel from stages, a Sankey from flows, a map from a country column), then give an edit link and a PNG. Use when someone pastes rows from Google Sheets, Excel, Airtable or Notion and says "chart this", "visualize this", "turn this into a chart" or "make this a graphic".',
        kind='quadrant',
        prompt='Turn this into a chart: <pasted rows of 12 front end frameworks with GitHub stars, forks and open issues>.',
        body='''
1. Read the table. Find the name column, the number columns and any category, country or stage column.
2. Choose the chart from the shape (say which and why in one line):
   | The data | Chart | How |
   |---|---|---|
   | names + 2 numbers | 2x2 (`quadrant`) | scale each number to -1..1 (min to max, or around the median); axes named after the columns |
   | names + 1 score, to judge | tier list (`tier`) | quantiles into S to D |
   | names + 1 value, exact | leaderboard (`leaderboard`) | `value`, `metric`, `unit`; `delta` if there is a change column |
   | names + 3 to 10 scores | radar (`radar`) | `criteria` = the score columns, `scores` per item; best for 2 to 5 items |
   | stages + counts | funnel (`funnel`) | `stages: [{name, value}]` |
   | from, to, amount | Sankey (`sankey`) | each node an item, `to: {"Target": amount}` |
   | country or state + value | map (`geo`) | follow the csv-country-map skill |
   | names + groups | market map (`marketmap`) or Venn (`venn`) | `sections` or `sets` |
3. `create_map` with that mode, a title that states the finding ("Notion is the only cheap tool rated over 4.6"), and `subtitle` with the source.
4. `add_items`: give companies a `domain` for the logo; place each by the rules above.
5. Never invent rows or round away a value the person will check: keep exact numbers in `sub` where they matter.
''',
    ),
    dict(
        name='mount-rushmore',
        title='Mount Rushmore of anything',
        blurb='The all-time four of any topic, carved into the mountain.',
        description='Make a Mount Rushmore (the all-time top four, carved into a mountain) of any topic on tierlistmaps.com, then give an edit link and a PNG. Use when someone says "Mount Rushmore of", "my Rushmore", "the all-time four", "GOAT four" or "top 4 of all time".',
        kind='rushmore',
        prompt='Make the Mount Rushmore of programming languages.',
        body='''
1. Pick four. Use the person's picks if they gave them. Otherwise pick the four a fan of the topic would defend, and name the first runner-up in your reply (people love to argue it).
2. `create_map` with `mode: "rushmore"` and `title: "The Mount Rushmore of *programming languages*"`.
3. `add_items` with exactly four items, `rank` 1 to 4 from left to right, and a picture each: `domain` for brands and projects, `imageQuery` with `imageSearch: "web"` for people, characters and albums.
4. Optional fifth and sixth items without a rank go to the tray as "honorable mentions" the person can swap in.
''',
    ),
    dict(
        name='linkedin-carousel',
        title='LinkedIn carousel from a playbook',
        blurb='A playbook or a thread becomes 3 to 8 tall cards, each exportable at 4:5 for a carousel.',
        description='Turn a playbook, a thread, a case study or notes into a strip of 3 to 8 tall playbook cards (label, title, big number, steps, rule, tool logos) on tierlistmaps.com, each exportable alone at 4:5 for a LinkedIn or Instagram carousel, then give an edit link and a PNG. Use when someone says "LinkedIn carousel", "turn this into slides", "carousel from this post", "playbook cards", or pastes a how-to and wants it as a visual.',
        kind='cards',
        prompt='Turn this cold email playbook into a LinkedIn carousel for AY Automate: <pasted playbook>.',
        body='''
1. Split the text into 3 to 8 plays, one idea per card. Drop the filler.
2. For each card fill the same blocks:
   - `label`: "PLAY 01", "PLAY 02"...
   - `tag`: a one-word pill ("SIGNAL", "COPY", "TIMING").
   - `title`: 2 or 3 short lines; put the key words in [brackets] to color them.
   - `bigNumber` and `caption`: only a number that is in the source text ("4% to 17%" with "reply rate after the change"). Never invent a figure; leave it out instead.
   - `steps`: 3 to 5 "how to run it" steps, the key one as `{text, key: true}`.
   - `rule`: one bold sentence.
   - `stack`: the tools it uses, as domains (logos fetched).
   - `color`: alternate `paper`, `ink`, `orange`, `purple`, `yellow`, `mint`.
3. `create_map` with `mode: "cards"`, a title, `brand` (the person's company) and `author: {name}` if they gave one. Use `hideBlocks` for blocks no card fills (for example `["proof"]`).
4. `add_items` with the cards in order.
5. Tell the person: in the editor, Download gives the whole strip, or each card alone at 4:5 (LinkedIn), 1:1 or 16:9. Upload the 4:5 cards in order as a document post.
''',
    ),
    dict(
        name='bingo-card',
        title='Bingo card from a topic',
        blurb='Meeting bingo, conference bingo, launch day bingo: 24 squares and a free center.',
        description='Make a 5x5 bingo card (24 squares around a free center) for a meeting, a conference, a launch, a match, a show or any event on tierlistmaps.com, then give an edit link and a PNG. Use when someone says "bingo card", "meeting bingo", "conference bingo", "keynote bingo", "buzzword bingo" or "bingo for the finale".',
        kind='bingo',
        prompt='Make an Apple keynote bingo card.',
        body='''
1. Write 24 squares: things that really happen at this event, each 2 to 5 words ("One more thing", "Titanium", "Our best iPhone ever"). Mix sure things with long shots, so a line is possible but not certain.
2. Pick a center: `free` ("FREE", or a better joke like "Tim says 'incredible'").
3. `create_map` with `mode: "bingo"`, `free`, and `title: "*Apple keynote* bingo"`.
4. `add_items` with the 24 squares. Brands get a `domain` for a logo; the rest are text.
5. During the event the person clicks squares to stamp them (or you call `update_items` with `marked: true`).
''',
    ),
    dict(
        name='venn-diagram',
        title='Venn diagram of anything',
        blurb='Two, three or four overlapping sets, filled with logos or pictures in the right overlap.',
        description='Make a Venn diagram (2 or 3 circles, or 4 ellipses) of anything on tierlistmaps.com, with items placed in the right circle or overlap, then give an edit link and a PNG. Use when someone says "Venn diagram", "overlap between", "what is both X and Y", or "the sweet spot of".',
        kind='venn',
        prompt='Make a Venn diagram of AI coding tools: open source, runs in the terminal, works with any model.',
        body='''
1. Pick 2 to 4 sets with short names. The center should be a real, small group: that is the point of a Venn.
2. List 8 to 30 items and decide which sets each one belongs to. Check the facts for each item (a tool is open source or not: look it up).
3. `create_map` with `mode: "venn"`, `sets: ["Open source", "Terminal", "Any model"]` and a title.
4. `add_items` with `sets` per item (one set name for a single circle, several for an overlap, all for the center), and a `domain` or `imageQuery` for the picture.
5. Items that fit no set stay out (or in the tray with no `sets`).
''',
    ),
]
