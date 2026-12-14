# Page notes of Mastering the Core Teachings of the Buddha<!-- omit from toc -->

What the steward knows about particular pages of the pdf, and about the
peculiarities of the book that no structure of the converter tells, written once
so that nobody has to rediscover it. The converter never reads this file: it is
for whoever looks for the cause of a wrong or missing result.

- A page is named by its 0-based index in the pdf, as pypdf counts it
  (`reader.pages[index]`): the cover is page 0, as in `Readme.md`. The page
  shown by a pdf viewer is the index plus one.
- Status `belief`: said by the steward, not checked. Status `verified`: checked
  against the pdf or the output. Update the status when it changes.
- The measure of the alignment of the layout lines and the geometry lines that
  these notes refer to is in `docs/Layout_vs_position/` of `pdf-to-markdown`
  (measures of 2026-12-14, `pdf-to-markdown` at `05aebcc`).

## The whole book

- The first letter of a chapter is a drop cap: in the layout text it is the
  first character of the second line of the text, the first line missing it
  (`f you have not yet read` then `I often been called`). It is put back by
  the rule `IlluminatedLettering` of pdf-to-markdown (see its docs), for the
  pages listed in `StructuralInfo.ILLUMINATED_PAGE_NUMBERS`.
- The footnotes, set at the bottom of the pages, are dropped (`Sanitizer`):
  they would otherwise end up glued within the sentence cut by the page break.
  The references to the footnotes remain, as digits that end a word.
- The items of the lists are marked by a bullet (`•`, U+2022). The book rule
  `BulletFoldsToAMarkdownDash` (`BulletFoldsToAMarkdownDash.py`, brought by
  `StructuralInfo.book_rules`) folds it to the dash of a markdown list item
  (`-`) when the text of the pages is extracted. The folding is many-to-one: a
  hyphen that starts a line of text is not told apart from a folded bullet.
- The lists are written as tight markdown lists (no blank line between two
  items, a page marker standing between two items is indented inside the
  list). The lists are declared in `StructuralInfo.implicit_list_declarations`.
  An item is a paragraph that starts with one of the markers of the
  `ImplicitListMarkerBasedDeclaration` (`-`, and `1)` numbered with a
  parenthesis), or that lies within the span of an `ImplicitListDeclaration`:
  the lines that the book sets without any marker (pages 34 and 115 below) are
  declared from their first to their last item, by page number and beginning of
  text. See `docs/implicit_lists.md` of `pdf-to-markdown`.
- The line-ending hyphens (`discuss- ing`): nothing in the pdf tells the hyphen
  added by the typesetter from the hyphen of a compound word. The book rule
  `HyphenatedWordsAreRepaired` (`HyphenatedWordsAreRepaired.py`, brought by
  `StructuralInfo.book_rules`, the only class to import for it) repairs them:
  from the vocabulary of the book (`discussing` is joined because the book uses
  it elsewhere, `cross- pollination` would be kept as `cross-pollination` if the
  compound were met elsewhere), then from the English dictionary (its spelling
  is taken: `short- sighted` becomes `shortsighted`, `encyclo- pedia` becomes
  `encyclopedia` because `pedia` is no word). When nothing settles a word it is
  an orphan of the rules: the hyphen is kept (`hyper- excited` becomes
  `hyper-excited`) and the word is to be listed in the argument
  `compounds_awaiting_decision` of the rule, for the doc-steward to move to
  `words_to_join` or to `compounds_to_keep` (the orphans that nobody lists are
  reported with `--warnings`, and so are the stale declared words). The
  suspended hyphens (`short- and long-term`) are left as they are. The class
  holds no word of the book: its documentation lists the decisions, the boundary
  and the traps, as the rules of `pdf-to-markdown` are documented. It is asked
  by `DocumentBuilder.build_document` of `pdf-to-markdown` once the document is
  built (it is a `TypoRuleForDocument`) and does not depend on the rest of this
  repository, so that it can move to `pdf-to-markdown` as a rule of the package
  when another hyphenated book needs it.
- The English dictionary of that rule is the WordNet corpus of NLTK, that is a
  resource and not a part of the package: as `pdf-to-markdown` does for its
  sentence tokenizer (`punkt_tab`), it is downloaded once, at the first
  conversion, when it is missing (the conversion then needs the network once).
- The small capitals of the titles lose their spaces in some text extractions
  (`FAITHAND WISDOM`): the layout text used here keeps them.

## Page 34

- Peculiarity: the character sheet of the training in morality sets its lines
  without any marker. They are declared as an `ImplicitListDeclaration`, from
  the first to the last item, by page number and beginning of text (see the
  lists in the section above).

## Page 61

- Symptom: the layout lines and the geometry lines do not align (the page opens
  chapter 6, `6. THE FIVE SPIRITUAL FACULTIES`).
- Cause: the footnotes at the bottom of the page, set in a tiny font.
- Status: belief (steward, 2026-12-14).
- Note: the footnotes are dropped by `Sanitizer` (see the whole book above).
  That they are the cause of the misalignment is not known, and neither is why
  the other pages with footnotes align.

## Page 115

- Peculiarity: the Meditation Schedule sets its lines without any marker. They
  are declared as an `ImplicitListDeclaration`, as the page 34 is.

## Pages 157, 194 and 216

- Symptom: the same as page 61. The pages open chapters 23, 28 and 30.
- Cause: unknown. The earlier survey of the alignment says that the reading
  order of the geometry differs from the layout order. A fixed tolerance of
  3 points does not make them align, whereas it does for the 67 other chapter
  openings that fail with a tolerance tied to the font size.
- Status: belief (earlier survey, not checked on these pages).
- Note: these pages hold a drop cap (rule `IlluminatedLettering`, see the whole
  book above), which explains the other chapter openings but not these four.

## Pages 216 and 217

- Peculiarity: the table of the ñanas and their jhanas (end of page 216 and
  beginning of page 217) is not declared as a table yet and is thus flattened
  in a paragraph.

## Pages 310 to 314

- Symptom: the layout lines and the geometry lines do not align.
- Cause: rotated text (diagram labels). The layout text strips it, and
  the measure drops the rotated fragments of the geometry.
- Status: verified by the warning `Rotated text discovered. Output will be
  incomplete.`, which the conversion reports for the pages that hold rotated
  text (diagram labels). The link between that text and the misalignment is a
  belief.
