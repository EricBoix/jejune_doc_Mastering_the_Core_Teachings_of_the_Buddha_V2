# Extracting the book semantic structure out of Mastering the Core Teachings of the Buddha<!-- omit from toc -->

## Table of contents<!-- omit from toc -->

- [Converter developers](#converter-developers)
- [Running the tests](#running-the-tests)
- [Line length](#line-length)
- [Structure of the book](#structure-of-the-book)
- [Page numbers and running headers](#page-numbers-and-running-headers)
- [Peculiarities of the pages](#peculiarities-of-the-pages)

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

## Peculiarities of the pages

What is known about the peculiarities of the book (the drop caps, the
footnotes, the bullets, the lists, the hyphens, the small capitals) and about
particular pages of the pdf (what they hold, what breaks on them) is written
once in [PageNotes.md](PageNotes.md).
