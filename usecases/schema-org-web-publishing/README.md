# Pairing Schema.org JSON-LD with OKF on a published website

Many websites already describe their pages with [Schema.org](https://schema.org/)
JSON-LD so that search engines understand them: what the page is, who wrote it,
which places, people or products it is about. This use case is for such a
publisher (a blog, a magazine, a documentation site) that also serves its
articles as an OKF bundle for agents.

An agent may start from either side: from a web page it found, or from the
bundle. Either way it should reach the same real-world thing, judge the text by
its own trust signals, and cite the source a claim comes from. This guide shows
how the two formats link so that this works, with one article from a production
site, the travel blog [Travelmemo](https://travelmemo.com/). The site renders its
JSON-LD and its OKF files from one ontology, so their identifiers cannot drift.
That is not required, but the identifiers must match.

## Where the boundary sits

| Question | Schema.org JSON-LD | OKF |
| :---- | :---- | :---- |
| Which real-world thing is this (a place, a person, an organization)? | Yes: `@id`, `@type`, `sameAs` (Wikidata, Wikipedia) | No. It refers to the `@id` |
| How do the things relate (place inside place, author, publisher)? | Yes: `containedInPlace`, `author`, `publisher` | No |
| What does the article say? | Headline and description only | Yes: the Markdown body |
| Where did this text come from, and who confirmed it? | No | Yes: `sources`, `generated`, `verified` (§5) |
| Is it still current? | `dateModified` is the date of the last page edit | `status`, `stale_after` (§5.4, §5.5) |
| How does a reader browse the collection? | Optional `CollectionPage` | `index.md` files (§8) |

Two rules follow from the table:

- **Identity is never minted in OKF.** A concept points to the JSON-LD `@id` of
  each entity. It does not copy names, coordinates or `sameAs` links, which would
  then exist twice and could disagree.
- **JSON-LD makes no trust claims.** Schema.org has no field that says "a person
  checked this text after the last change". OKF does, so trust lives there.

## How to link the two

1. **`resource` is the page URL.** The concept's `resource` (§4.1) is the
   canonical URL of the article page. It is also the `@id` and `url` of the
   page's `BlogPosting` node. This is the join key.
2. **The page points to its concept.** The page `<head>` carries
   `<link rel="alternate" type="text/markdown" href="…/okf/….md">`. An agent that
   holds the page URL finds the concept without crawling the bundle.
3. **An entity list names the JSON-LD `@id`s.** OKF has no core key for this.
   Travelmemo uses its own extension key, `entities`, which lists the `@id` of
   every entity the article is about or mentions. It predates the `x-`
   convention. A new producer should name such a key `x-<producer>-entities`
   (§4.1). Each `@id` is a URL that resolves: HTML for people,
   `application/ld+json` by content negotiation for machines.
4. **A summary names its full text as a source.** Each article has two concepts:
   a short model-written summary (`{slug}.md`) and the full article text
   (`{slug}.article.md`). The summary's `sources` entry with `id: article` points
   to the full text with a path, an edge in the bundle graph (§6.4). Each file
   carries its own `generated` and `verified`, so each has its own trust tier.
5. **Translations point to the same URL.** The page's `hreflang` links (and
   `translationOfWork` in JSON-LD) name the German version. Travelmemo repeats
   that URL in an extension key, `translation`; OKF has no core key for it.

## What an agent should do

1. **Discover.** From a page URL, follow the Markdown alternate link. From a
   bundle, read `resource` to get the page.
2. **Resolve identity from JSON-LD.** Look up each `@id` in the page's graph, or
   dereference it. Use `sameAs` to disambiguate and to merge with other sources.
3. **Judge each document by its own trust.** Calculate the tier per file, from
   that file's current `verified` events only (§5.3). A review of the article is
   not a review of the summary.
4. **Check lifecycle and freshness separately.** `status` (§5.4) says whether the
   concept is current at all: `deprecated` means kept for history. `stale_after`
   (§5.5) says when the content needs another check; it does not make the content
   false. Neither is the same as JSON-LD `dateModified`, which only says when the
   page last changed, not that anyone reviewed the change.
5. **Cite the source of the claim.** For a claim from the article, cite the
   canonical page URL (`resource`), not the `.md` file, which is a machine view of
   that page. For a claim the article attributes to another source, cite that
   source.

## Worked example

The article is
[Saint-Tropez Beach Clubs: From Club 55 to Salto on Pampelonne Beach](https://travelmemo.com/france/saint-tropez-beach-clubs-club-55).
The files are copied from the live site on 2026-12-02. Abridgements: the
listings are cut to the one article (their counts still say 7), and `page.html`
keeps only the parts of the page head that this guide uses.

| File | What it shows |
| :---- | :---- |
| [`page.html`](page.html) | Offline copy of the page head: canonical link, Markdown alternate, `hreflang`, JSON-LD graph |
| [`sample-bundle/index.md`](sample-bundle/index.md) | Bundle root with `okf_version` (§8.1) |
| [`sample-bundle/log.md`](sample-bundle/log.md) | The update log (§9) |
| [`sample-bundle/destination-france.md`](sample-bundle/destination-france.md) | The collection concept for the France category page |
| [`sample-bundle/saint-tropez-beach-clubs-club-55.md`](sample-bundle/saint-tropez-beach-clubs-club-55.md) | The summary concept |
| [`sample-bundle/saint-tropez-beach-clubs-club-55.article.md`](sample-bundle/saint-tropez-beach-clubs-club-55.article.md) | The full article text |
| [`check_pairing.py`](check_pairing.py) | Checks the pairing in both directions |

The live URLs map to the local files like this: the page
`https://travelmemo.com/france/saint-tropez-beach-clubs-club-55` is `page.html`,
and `https://travelmemo.com/okf/` is `sample-bundle/`.

### 1. From the page to the concept

`page.html` carries:

```html
<link rel="canonical" href="https://travelmemo.com/france/saint-tropez-beach-clubs-club-55">
<link rel="alternate" type="text/markdown"
      href="https://travelmemo.com/okf/saint-tropez-beach-clubs-club-55.md">
```

The alternate link resolves to `sample-bundle/saint-tropez-beach-clubs-club-55.md`.
Three values in the two files are the same URL:

| Where | Value |
| :---- | :---- |
| Page canonical link | `https://travelmemo.com/france/saint-tropez-beach-clubs-club-55` |
| JSON-LD `BlogPosting` `@id` and `url` | `https://travelmemo.com/france/saint-tropez-beach-clubs-club-55` |
| Concept `resource` | `https://travelmemo.com/france/saint-tropez-beach-clubs-club-55` |

### 2. From the concept to the place

The summary's `entities` list:

```yaml
entities:
  - "https://travelmemo.com/ontology/places/france"
  - "https://travelmemo.com/ontology/places/saint-tropez"
  - "https://travelmemo.com/ontology/topics/sea-travel"
  - "https://travelmemo.com/author/walter-schaerer"
```

The page graph has a node with exactly the `@id` of the place:

```json
{
  "@type": "City",
  "@id": "https://travelmemo.com/ontology/places/saint-tropez",
  "name": "Saint-Tropez",
  "description": "Harbour town on the French Riviera (Var department); known for the beach clubs on Pampelonne beach.",
  "containedInPlace": { "@id": "https://travelmemo.com/ontology/places/france" },
  "sameAs": ["https://www.wikidata.org/wiki/Q1813",
             "https://en.wikipedia.org/wiki/Saint-Tropez",
             "https://de.wikipedia.org/wiki/Saint-Tropez"]
}
```

Its `sameAs` names Wikidata item [Q1813](https://www.wikidata.org/wiki/Q1813),
"Saint-Tropez, French commune in Var". That item, not the name, is the identity:
an agent can merge it with any other source that uses Q1813.

The entity list is only as precise as the publisher's ontology. The article
itself says the clubs are on Pampelonne Beach, in the neighbouring commune of
Ramatuelle. The ontology has no entity for either, so the article is tagged with
Saint-Tropez, the nearest place it does have. An agent should read the entity as
the publisher's identified place, and take anything finer from the text.

### 3. Trust per document

The summary (frontmatter excerpt):

```yaml
resource: "https://travelmemo.com/france/saint-tropez-beach-clubs-club-55"
generated: { by: "anthropic/claude-sonnet-5-5", at: 2026-11-05T18:19:27Z }
sources:
  - id: article
    resource: saint-tropez-beach-clubs-club-55.article.md   # path: a bundle graph edge
    author: "human:https://travelmemo.com/author/walter-schaerer"
    last_modified: 2026-12-02T19:28:00+00:00
```

It has no `verified` event, so it is **unverified**. The producer records the
human review of the article in its own extension (`derived_from.source_verified`),
so that review is not claimed for a summary the reviewer never read.

The full text:

```yaml
resource: "https://travelmemo.com/france/saint-tropez-beach-clubs-club-55"
generated: { by: "human:https://travelmemo.com/author/walter-schaerer", at: 2026-12-02T19:28:00+00:00 }
verified:
  - { by: "human:https://travelmemo.com/author/katja-birrer", at: 2026-11-03T20:45:06+00:00 }
  - { by: "human:https://travelmemo.com/author/walter-schaerer", at: 2026-12-02T19:28:00+00:00 }
```

The second event is at `generated.at`, so it is current: **human-reviewed**. The
first is the co-author's review of the version before the last edit; it stays as
history and does not count toward the tier.

Neither file sets `status`, so both are `stable`. Neither sets `stale_after`: the
producer knows no review date and does not invent one (§5.5).

### 4. Citing a claim

The summary says that lunch at Salto cost €150 for two mains, two glasses of
white wine and two coffees. The summary is unverified, so an agent checks the
claim in the full text, under "Salto - the New Beach Club near Saint-Tropez".
That text is human-reviewed and reports the bill first-hand, so the agent cites
the article page, `https://travelmemo.com/france/saint-tropez-beach-clubs-club-55`.

The article's account of how Club 55 began (a beach shack that fed the film crew
of *Et Dieu… créa la femme* in the mid-1950s) is history the article retells,
not something the authors saw. For a question about that history, an agent
should find and cite a source for it, and use the article only as a pointer.

### 5. Checking the pairing

```
$ python check_pairing.py
page -> bundle
  ok   Markdown alternate resolves to a concept
  ok   resource = canonical URL
  ok   resource = BlogPosting @id and url
bundle -> page
  ok   all 4 entities are JSON-LD nodes
  ok   summary source 'article' resolves to the full text
  ok   full text has the same resource
  ok   saint-tropez sameAs Q1813
trust (per document)
  summary:   unverified
  full text: human-reviewed
PASS
```

`validate.py` reports the sample bundle as conformant: 0 errors, 0 warnings.
Its info findings (I203) list the producer's extension keys without an `x-`
prefix.

### A question for reviewers

> Which place does the article describe, how did you establish its identity, and
> which source supports the travel claim?

Expected answer: Pampelonne Beach in Ramatuelle, which the publisher identifies
as Saint-Tropez, France. Identity: the summary's entity
`https://travelmemo.com/ontology/places/saint-tropez` is a node in the page's
JSON-LD whose `sameAs` is Wikidata Q1813. The claim (lunch for two at Salto cost
€150) is supported by the human-reviewed full text, cited as
`https://travelmemo.com/france/saint-tropez-beach-clubs-club-55`. The summary
alone is unverified.

## Optional deployment

None of this is needed for the pairing. These are what the example site also
does:

- **Advertising the bundle.** `robots.txt` grants access and names the root
  (`Allow: /okf/`, `Okf: https://travelmemo.com/okf/`), and `llms.txt` links the
  bundle `index.md`. Permission alone is not discovery: advertise the bundle as
  well as allowing it.
- **An entity index.** `/entitymap.json` lists every entity with its relations,
  for agents that want the whole graph at once.
- **A visual.** [travel-graph-explorer](https://github.com/webmemo-code/travel-graph-explorer)
  ([live globe](https://webmemo-code.github.io/travel-graph-explorer/)) draws the
  same ontology and OKF files as a 3D globe: one marker per entity, one dot per
  article at the place it is about, and rays from an article to its entities.
  [This link](https://webmemo-code.github.io/travel-graph-explorer/?select=post:travelmemo:41308)
  opens it with the worked example selected, and
  [this one](https://webmemo-code.github.io/travel-graph-explorer/?select=places/saint-tropez)
  with its place.
  Its [guide](https://webmemo-code.github.io/travel-graph-explorer/guide/)
  explains each output and how agents discover it.

[![The worked example in travel-graph-explorer: the article's dot near Saint-Tropez, rays to its four entities, and the article panel listing them](travel-graph-explorer.jpg)](https://webmemo-code.github.io/travel-graph-explorer/?select=post:travelmemo:41308)

*The worked example selected on the globe: the article's dot sits at
Saint-Tropez, with rays to the entities it is tagged with. The panel lists the
four entities of its `entities` list: the author, France, Saint-Tropez and the
topic Sea Travel.*

## Production notes

- **More entity types.** Other articles on the site also reference hotel brands
  and lodging properties in their JSON-LD. The rule is the same: the concept
  lists the `@id`, the graph carries the identity.
- **Photos.** The summary ends with a `photos:` block (an extension) that carries
  only what the image files themselves hold: caption, keywords, capture date, GPS
  and credit. The producer emits no field that the file does not hold.
- **`okf_version` on every concept.** The producer writes it on every concept,
  not only at the root (§8.1). This lets it detect a partially purged page cache
  that serves new concepts next to old ones. For the spec, the concept-level key
  is an extension.
