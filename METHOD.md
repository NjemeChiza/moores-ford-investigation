# How to check one claim

**Active historical investigation** · [Overview](README.md) · [Detailed findings](FINDINGS.md) · [Results and reopening criteria](CHECKS.md)

## Spend a few lines before reading a file

1. Look for the subject in [checks.tsv](data/checks.tsv) or [CHECKS.md](CHECKS.md). Identify the exact claim. A handwriting question and an event date are different questions.
2. Search [topics.tsv](data/topics.tsv) for the relevant cluster. Try the name and its variants separately. Use one source key in [pages.tsv](data/pages.tsv) to find notes citing it.
3. Open the small set of results, including the limitations. Check both sides of a contradiction, any correction, the date of the interview and the date of the summary. Find where the signature ends. A new paragraph may be an agent’s assessment.
4. Open the original source. Check the previous and next pages. Ask what source would change the result. When the evidence has a common origin, count that origin once.

The single-file [casebook](Casebook.html) contains the notes in the data directory. Download it and open it locally. Use the buttons beside each page citation to compare references. External scans and recordings load only when selected. Casebook links use the original archives. If GitHub shows raw HTML, choose **Download raw file**. The page needs no installation or web server.

The [release table](data/release.tsv) traces communications. Filter on content or read [the key](RELEASE.md). The [physical evidence table](data/physical.tsv) traces objects, claims and results. See [the inquiry groups](data/laboratory.tsv) and [specimen index](data/specimens.tsv). Each K and F entry also appears in the browser and JSONL. Count each observation once, regardless of format.

## Targeted queries

The [search tool](search.py) uses the Python standard library and reads local data. Use Python 3.9 or later. No API key, network request or installation is needed. In the repository directory, examples include

```sh
python3 search.py --checks "ice plant"
python3 search.py --study B52 --format titles --limit 24
python3 search.py --id B52-13 --id L1736 --links
python3 search.py --page H1:53 --format titles
python3 search.py --file findings --topic "Ice plant" --format titles --limit 6
python3 search.py --file movements "Good Hope" --offset 5
python3 search.py --file recording "stump" --links
python3 search.py --file vehicles Chevrolet --format json --limit 2
python3 search.py --id C15 --links
python3 search.py --page C15:143 --format titles
```

The default limit is five. A count goes to standard error. Search words are matched together, ignoring case, punctuation and apostrophes. Quote a phrase to keep words adjacent. Search variant names separately, for example Malcom and Malcolm, or Dorothy and Mittie Kate. Use `--page` for a citation and `--id` for a research entry. A bare C15 is an item in the car register. C15:143 refers to a Justice Department file. V is the recording in the archive manifest. V01 is a listening note.

### Two specialized searches

`python3 search.py --specimen Q1` uses 44-1421. Add `--case 44-1487` for the separate January investigation. `--specimen K7` uses a historical laboratory designation. A query such as `--id K007` retrieves a release note. `--group D25` uses a group in the laboratory guide. These filters return related notes and a short index summary. With JSON output the summary is supplied as `index_entry` on each hit. A group can contain an entire chain of references. Use `--status Gap` for open assignments or results in the F table. The number of gaps is not the number of missing reports.

`python3 search.py --tag Five` uses a whole tag on release entries. `--file physical` and `--file release` restrict the default search to one series. The separate later FBI scan uses M page numbers. For example `--page M:28` checks references to the clipping enclosure. M links are outside the 59-object federal index.

## Data dictionary

All text uses UTF-8. Each JSONL line is one object. The [manifest](data/archive.json) keys are local abbreviations for federal files. Each object gives the National Archives object ID (`id`), number of PDF pages (`n`, zero for the video), link (`u`), filename (`f`), catalog summary (`s`), SHA-256 (`hash`) and bytes (`size`). Metadata summaries may repeat errors. A checksum shows which digital copy was examined. It cannot authenticate a historical statement.

The manifest also records the parent file unit as `catalog` and the catalogue search result’s byte count as `catalog_size`. We checked each of the 59 downloaded objects against its SHA-256 in the archive response metadata. All matched. For 28 objects the catalog’s integer differs slightly from the downloaded length. Rounding each actual length to an IEEE 754 binary32 value reproduces the reported length in all 59 cases. This is a reproducible explanation of the numbers, without any claim about the catalog’s internal software. Use the digest and actual download size for verification.

| Series | File | Unit and caution |
| --- | --- | --- |
| K | [Release contacts](data/release.jsonl) | An observation, report, denial or test about access to information. K065 is a research number. |
| F | [Physical evidence](data/physical.jsonl) | One observation, which may overlap another. F155 is a research number. Historical K and Q labels require a case number. |
| L | [Findings](data/findings.jsonl) | One analytic note with a claim and a check or limitation. Some point to subsequent refinements. |
| J | [Movements](data/movements.jsonl) | A reported location, journey, sighting or sequence. Includes other dates for comparison. Rows can overlap or contradict each other. |
| C | [Vehicles](data/vehicles.jsonl) | One entry from a federal car index. Cross-references can refer to the same car. Includes ownership and vehicles reported on other days. |
| B | [Studies](data/studies.jsonl) | Searchable text of a study page. B36-19 means study 36, page 19. Tables, maps and scan excerpts may lose their layout. Use these notes for discovery and return to the linked evidence. |
| V | [Recording](data/recording.jsonl) | Listening interval with source time, question context, content and limits. Overlapping intervals cover the released video. This is an annotated listening log, not a verbatim transcript. |
| S | [Schedules](data/schedules.jsonl) | Historical census schedule, image number and household reading. Adjacent enumeration does not establish adjoining land or presence on July 25. |
| P | [Press](data/press.jsonl) | Newspaper image with date and location. Stories may share a wire report or quote a single source. |
| X and Z | [Other references](data/references.jsonl) | Official, court, registration, geographic, press, audiovisual and archival references. A finding aid can identify a record to seek without proving its contents. |
| TR, RC, OT, CH, RL, IN and G | [Opening comparisons](data/comparisons.jsonl) | Original trip, road and other accounts, changes, relationships, questions and pagination gaps. Use newer targeted findings to check or qualify them. |

For each note, `id` is stable within the series. Read `heading`, `context`, `detail` and `limits` together. The fields `type` and `topic` provide filters. Optional `pages` lists federal PDF citations. Where `primary_count` appears it separates the first group of references from additional checks. It is a count of cited pages, never witnesses. The optional `links` field holds pairs of labels and URLs. `related` points to other entries. Date text can indicate a range or uncertainty. Some references in the narrative use abbreviated numerical ranges, e.g. J403–404 means J403 and J404.

A citation such as E12:39 means PDF image **39** counting the cover as 1. It can differ from the typed page. A study page may link only the beginning of a range. The reverse index lists explicit links and expanded references in the registers. Absence from that index is not a negative finding about a source. Searches cover these notes, not all words in all scanned files. Withheld pages, handwriting and imperfect optical character recognition limit discovery.

## Weighting a statement

* Separate the event, time learned, time recalled and time written down. Label a witness’s own view, a report from someone else, an agent’s synthesis and a later inference.
* Retain the source of each detail. A second version, a press report and a retrospective interview may derive from a single speaker. A coded account can duplicate a named one.
* Check whether the question supplied a name, color, location or conclusion. Record agreements, denials and corrections with equal care.
* A precise printed time can be a simulation. For travel use the period alignment, a defensible range of distances and speeds, time spent stopped and uncertainty in both clocks. A failed combination eliminates that combination only.
* Treat a car owner, driver and passenger as separate roles. An observer with a partial view cannot exclude traffic outside it. A family tie is a possible contact, never an act of participation.
* A description, a laboratory submission, a comparison and a conclusion require different evidence. Report inconclusive or negative results as carefully as positive ones.
* Searchable text can collapse tabular columns. If wording matters, follow the primary link before quoting it. If the viewer ignores a fragment, navigate to the page or timestamp shown.

## Integrity

Run `python3 verify.py` for local consistency and checksum checks. Remote services can change. The check is offline and does not certify that links are live, that OCR is accurate or that the historical inferences are correct.
