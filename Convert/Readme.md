# Extracting the book semantic structure out of Mastering the Core Teachings of the Buddha<!-- omit from toc -->

## Table of contents<!-- omit from toc -->

- [Converter developers](#converter-developers)
- [Running the tests](#running-the-tests)
- [Line length](#line-length)
- [Structure of the book](#structure-of-the-book)
- [Page numbers and running headers](#page-numbers-and-running-headers)
- [Peculiarities and things to fix](#peculiarities-and-things-to-fix)

## Converter developers

When `pdf-to-markdown` is upgraded you must run

```bash
uv lock --upgrade-package pdf-to-markdown
```

proceed with fixing/upgrading things and commit `uv.lock` and the resulting code modifications.

## Running the tests

```bash
uv run pytest test_main.py
```

Note that the VS Code Black Formatter extension puts its own libraries in
`PYTHONPATH`, which shadows the ones of the virtual environment (e.g.
`platformdirs`) and makes pytest fail at loading its plugins: run
`env -u PYTHONPATH uv run pytest test_main.py` in that case.

The comparison of the conversion with the reference file of `result_data` is
skipped as long as that file does not exist: the first reference is validated
by hand.

## Line length

In order to avoid markdownlint MD013 (line-length) errors the lines of the
paragraphs longer than 800 characters are broken (with a single newline, so no
new paragraph is introduced). The limit can be changed with

```bash
uv run python main.py --maximum_line_length 1000
```

and `--maximum_line_length 0` disables the breaking of lines.

## Structure of the book

| Level of the converter | Element of the book | Where to find it in the pdf |
| --- | --- | --- |
| Chapter | A Part (`PART I` / `THE FUNDAMENTALS`) | Alone on its page (`PART I` / `THE FUNDAMENTALS`), told by its text (`StructuralInfo.chapter_splitter.PART_PATTERN`): the name is `Part I: The Fundamentals` |
| SubChapter | A chapter (`5. THE THREE CHARACTERISTICS`), the Preface and the Foreword | Centered title followed by three blank lines (`CHAPTER_OPENING_PATTERN`). The number of the chapter is dropped because it runs over the Parts |
| Section | A heading within a chapter (`IMPERMANENCE`) | Centered line in capitals (`section_splitter`). The numbers of the ñanas (`6. FEAR`) are kept |

The Preface and the Foreword stand before the first Part: they belong to a
Chapter that has no counterpart in the book (`Preface and Foreword`, the one
chapter declared in `pages_info`). The Index is dropped (pages 598 and following of the pdf).

The Contents of the book (pages 6 to 11 of the pdf) lists the 200 titles of the
chapters and of the sections that the conversion finds: it is what to compare
the headings of `output.md` with.

## Page numbers and running headers

- The pdf page 0 is the cover. The pages 1 to 23 use a roman numbering (the
  page `vii` is the page 6 of the pdf) and the Part I title page, page 24 of the
  pdf, is the page 1.
- The running header of a page is not part of the text. A left hand page (even
  number) bears its number followed by the title of the book, or by the title of
  the Preface, of the Foreword or of the Index in these. A right hand page (odd
  number) bears the title of its chapter followed by its number
  (`INTRODUCTION  5`). The pages that open a chapter and the Part title pages
  have no header (the first ones print their number at the bottom of the
  page). Page 596 of the pdf (the closing quotes) has no header either.

## Peculiarities and things to fix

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
  (`- `) when the text of the pages is extracted. The folding is many-to-one: a
  hyphen that starts a line of text is not told apart from a folded bullet.
- The lists are written as tight markdown lists (no blank line between two
  items, a page marker standing between two items is indented inside the
  list). The lists are declared in `StructuralInfo.implicit_list_declarations`.
  An item is a paragraph that starts with one of the markers of the
  `ImplicitListMarkerBasedDeclaration` (`- `, and `1) ` numbered with a
  parenthesis), or that lies within the span of an `ImplicitListDeclaration`:
  the lines that the book sets without any marker (the character sheet of the
  training in morality, page 34 of the pdf, and the Meditation Schedule, page
  115) are declared from their first to their last item, by page number and
  beginning of text. See `docs/implicit_lists.md` of `pdf-to-markdown`.
- The table of the ñanas and their jhanas (end of page 216 and beginning of
  page 217 of the pdf) is not declared as a table yet and is thus flattened in
  a paragraph.
- The pages holding rotated text (diagram labels) are reported with
  `Rotated text discovered. Output will be incomplete.`
- The line-ending hyphens (`discuss- ing`): nothing in the pdf tells the hyphen
  added by the typesetter from the hyphen of a compound word. The book rule
  `HyphenatedWordsAreRepaired` (`HyphenatedWordsAreRepaired.py`, brought by
  `StructuralInfo.book_rules`, the only class to import for it) repairs them:
  from the vocabulary of the book (`discussing` is joined because the book uses
  it elsewhere, `cross- pollination` would be kept as `cross-pollination` if the
  compound were met elsewhere), then from the English dictionary (its spelling is
  taken: `short- sighted` becomes `shortsighted`, `encyclo- pedia` becomes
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
  built (it is a `TypoRuleForDocument`) and does not depend on the rest
  of this repository, so that it can move to `pdf-to-markdown` as a rule of the
  package when another hyphenated book needs it.
- The English dictionary of that rule is the WordNet corpus of NLTK, that is a
  resource and not a part of the package: as `pdf-to-markdown` does for its
  sentence tokenizer (`punkt_tab`), it is downloaded once, at the first
  conversion, when it is missing (the conversion then needs the network once).
- The small capitals of the titles lose their spaces in some text extractions
  (`FAITHAND WISDOM`): the layout text used here keeps them.
