import re

import roman

from pdf_to_markdown import (
    ChapterSplitter,
    ConverterError,
    GeometryDeclaration,
    ImplicitListDeclaration,
    ImplicitListMarkerBasedDeclaration,
    NameLessSinglePatternSplitter,
    PublicationInfo,
    SinglePatternSplitter,
    StructuralInfoBase,
)
from BulletFoldsToAMarkdownDash import BulletFoldsToAMarkdownDash
from HyphenatedWordsAreRepaired import HyphenatedWordsAreRepaired
from Sanitizer import Sanitizer
from TrackedTextTypo import TrackedTextTypo


class StructuralInfo(StructuralInfoBase):
    """
    The levels of the converter are, for this book:
    - Chapter: a Part of the book ("PART I" "THE FUNDAMENTALS"). The Preface
      and the Foreword stand before the first Part: they belong to an artificial
      Chapter,
    - SubChapter: a chapter of the book (the Preface and the Foreword included),
      stripped of the number that runs over the Parts,
    - Section: the headings within a chapter of the book.
    """

    publication_info = PublicationInfo(
        doc_name="mastering-the-core-teachings-of-the-buddha-v2",
        author="Daniel M. Ingram",
        isbn="978-1-91159-710-0",
    )

    # The typographic rules of this book (see pdf-to-markdown, docs/). Declared
    # by the behaviour of the converter before the rules existed: the evidence
    # for this book is still to be gathered.
    valid_rules = frozenset(
        {
            "LowercaseTailContinues",
            "UnpunctuatedHeadContinues",
            "CompleteHeadUppercaseTailStartsParagraph",
            "ReadingOrderIsLineOrder",
            "SpacedEllipsisIsAnEllipsis",
            "LayoutTextCarriesIndentationAndColumns",
            "BlockquoteRepeatingParagraphIsDropped",
            "NumberedItemStartingAPageIsNotAContinuation",
            "IndentedTailStartsParagraph",
            "TableRowCutHasEmptyCellAndLowercaseStart",
            "DiacriticsFoldToBaseLetters",
            "SmileyGlyphsFoldToAnEmoticon",
            "RunningHeaderIsRemovedByPattern",
            "IlluminatedLettering",
            "FootnoteMarkIsDropped",
            "FragmentSpaceIsKept",
            "BulletFoldsToAMarkdownDash",
            "HyphenatedWordsAreRepaired",
        }
    )

    # The geometry of the pages (see pdf-to-markdown, GeometryDeclaration and
    # docs/design_exact_geometry.md), the sizes being the effective size in tenths
    # of a point. The footnote references are digits set at 5.8 points (58), 3 or 4
    # points above the baseline of their line (an offset of at most 5); the initial
    # of a chapter is set at 28.6 points (286). The letters of 24 points on the
    # title pages (pages 2 and 24) are no initials. The fragments of a line are
    # told by their baselines: with 3 points 42 fragments lie exactly at the
    # tolerance and 5 just beyond it, with 4 points 5 and 6, with 5 points 20 and
    # 16 (docs/Layout_vs_position/geometry_candidate.py).
    # A first line of a page that starts to the right of the line below it sticks
    # out by 16 points or more (none of the pages measured lies between 0 and 16): 8
    # lies in that gap (rule IndentedTailStartsParagraph).
    geometry = GeometryDeclaration(
        baseline_tolerance=4,
        first_line_indent_in_points=8,
        raised_mark_sizes_in_tenths=frozenset({58}),
        raised_mark_maximum_offset=5,
        initial_sizes_in_tenths=frozenset({286}),
    )

    # The typographic rules that this book brings (see pdf-to-markdown,
    # docs/rules_configurable.md, "Rules that a book brings"): the bullets of
    # its lists are folded to the dash of a markdown list item, and the words
    # that the typesetter cut with a hyphen at the end of a line are repaired.
    book_rules = (
        BulletFoldsToAMarkdownDash(),
        # The decisions of the doc-steward who builds the converter, for the
        # words that the rules get wrong or cannot settle (lowercase, as they
        # must end up in the text).
        HyphenatedWordsAreRepaired(
            # The words to join: the hyphen is the typesetter's ("worrying").
            words_to_join=frozenset(
                {
                    # Standing just after Mahayanists
                    "vajrayanists",
                }
            ),
            # The compounds to keep: the hyphen is the author's
            # ("cross-pollination").
            compounds_to_keep=frozenset(),
            # The compounds awaiting a decision: the rules found no evidence in
            # the book nor in the dictionary and keep the hyphen. To be moved by
            # the doc-steward to one of the two lists above, as the joined word
            # or as the compound. (A word cut in a chain of hyphens appears by
            # its last pair: "is-new" stands for each-one-is-new-ness,
            # "to-moment" for moment-to-moment, "so-close" for oh-so-close,
            # "plus-seven" for ten-plus-ten-plus-seven-day.)
            compounds_awaiting_decision=frozenset(
                {
                    "cross-pollination",
                    "dead-end",
                    "dharma-theory",
                    "finger-snaps",
                    "four-dimensional",
                    "heart-related",
                    "hyper-excited",
                    "hyper-specified",
                    "is-new",
                    "less-developed",
                    "light-sabers",
                    "literal-minded",
                    "long-dead",
                    "mahasi-style",
                    "mantra-like",
                    "micro-psychotic",
                    "million-dollar",
                    "myth-heavy",
                    "nineteenth-century",
                    "non-affiliated",
                    "non-theravada",
                    "non-vegetarian",
                    "out-there",
                    "peer-review",
                    "performance-test",
                    "player-like",
                    "plus-seven",
                    "population-based",
                    "power-hungry",
                    "power-tripping",
                    "powers-fueled",
                    "self-hypnosis",
                    "self-influenced",
                    "sensation-based",
                    "seventy-five",
                    "slow-building",
                    "so-close",
                    "space-phenomena",
                    "tag-line",
                    "teacher-student",
                    "technique-specific",
                    "thought-made",
                    "to-moment",
                    "ultra-powerful",
                    "ultra-rapid",
                    "vantage-less",
                    "well-prepared",
                    "while-awake",
                    "world-changing",
                }
            ),
        ),
    )

    @property
    def implicit_list_declarations(self):
        """The lists of the book: the items that start with a marker, and the
        lists whose items bear no marker, from the first to the last of their
        items (the pages are those of pages_info)."""
        return [
            # The items of the lists of the book start with a bullet (folded to a
            # dash by the rule above) or with a number followed by a parenthesis
            # ("1) "). The items numbered with a parenthesis are written as items
            # numbered with a full stop ("1. "): the markdown then holds the list
            # for every reader (pandoc does not read "1)" as a list).
            ImplicitListMarkerBasedDeclaration(
                warning_message="Bulleted and numbered lists",
                marker_patterns=(r"- ", r"\d+\) "),
                marker_form=(r"(\d+)\) ", r"\1. "),
            ),
            # The abilities of the character sheet of the training in morality:
            # single lines, indented like the first line of a paragraph.
            ImplicitListDeclaration(
                warning_message="Morality character sheet",
                start_page_number=34,
                first_item_start="Kindness toward ourselves",
                end_page_number=35,
                last_item_start="Etc.",
            ),
            # The sample schedule of a retreat day: one line per time slot.
            ImplicitListDeclaration(
                warning_message="Meditation Schedule",
                start_page_number=115,
                first_item_start="4:30 a.m. Awaken",
                end_page_number=115,
                last_item_start="10:30 p.m. Recline",
            ),
        ]

    # The page 0 of the pdf is the cover, the pages that follow (up to the
    # Contents) use a roman numbering. The page numbered 1 is the one of the
    # title of the first Part.
    FIRST_ARABIC_PAGE_NUMBER_INDEX = 24
    LAST_PAGE_NUMBER_INDEX = 619

    # The pages that have no header although they do not open a chapter: the
    # page of the quotes that close the book (PDF page 596).
    HEADLESS_PAGE_NUMBERS = frozenset({596})

    # The pages (of the pdf reader, counted from zero) that open a chapter of the
    # book with an illumination, the first letter of the chapter being a drop cap
    # (see the rule IlluminatedLettering). The first line of the text of such a
    # page misses its first letter, that is the first character of the second
    # line. The Preface and the Foreword, that start with a capital letter, and
    # the chapters that have no drop cap, are not listed.
    ILLUMINATED_PAGE_NUMBERS = (
        26,
        29,
        36,
        40,
        44,
        61,
        66,
        81,
        88,
        94,
        99,
        109,
        111,
        117,
        119,
        122,
        126,
        129,
        133,
        138,
        145,
        152,
        157,
        160,
        166,
        168,
        179,
        194,
        204,
        216,
        282,
        288,
        296,
        301,
        317,
        323,
        334,
        439,
        443,
        445,
        454,
        460,
        464,
        470,
        472,
        474,
        478,
        485,
        487,
        492,
        494,
        498,
        501,
        503,
        512,
        516,
        519,
        521,
        524,
        525,
        528,
        537,
        540,
        542,
        547,
        551,
        554,
        558,
        575,
        589,
        595,
    )

    # A page that opens a chapter of the book: its title, centered (the number
    # of the chapter is optional: Preface, Foreword) and followed by three blank
    # lines. Within the text of the page that was stripped of its leading
    # whitespace, the title is the first line.
    CHAPTER_OPENING_PATTERN = (
        r'\A(?:[0-9]+\.\s*)?[A-Z"\u201c][^a-z\n]*(?: ?[a-z])?\n{3,}'
    )

    # The last characters that are no part of a section name: the reference of
    # a footnote, that follows a title as a lowercase letter e.g. in
    # "BUDDHISM VERSUS THE BUDDHA a".
    TITLE_FOOTNOTE_REFERENCE = re.compile(r"\s*[a-z]\Z")
    CHAPTER_NUMBER = re.compile(r"\A[0-9]+\.\s*")

    class chapter_splitter(ChapterSplitter):
        """Chapter splitter for the Parts of the book.

        The page of the title of a Part holds nothing but that title, e.g.
            PART I

            THE FUNDAMENTALS
        The Part is told by that text: its name is built from it ("Part I: The
        Fundamentals") and the text of the page is dropped. The Preface and the
        Foreword, that have no such page, are declared in pages_info.
        """

        PART_PATTERN = re.compile(r"\APART ([IVX]+)\s+([A-Z][A-Z ]*[A-Z])\s*\Z")
        # The words of the title of a Part that are not capitalized (str.title
        # would capitalize them: "Light And Shadows").
        LOWERCASE_WORDS = frozenset({"and"})

        def __init__(self, structural_info):
            never_matching_regex = r"(?!)"
            ChapterSplitter.__init__(
                self,
                structural_info,
                self.PART_PATTERN.pattern,
                never_matching_regex,
                0,
            )

        def get_chapter_name(self, extracted_page) -> str | None:
            if self.structural_info.holds_new_chapter(extracted_page.page_number):
                return ChapterSplitter.get_chapter_name(self, extracted_page)
            part = self.PART_PATTERN.search(extracted_page.text)
            title = " ".join(
                (
                    word.lower()
                    if word.lower() in self.LOWERCASE_WORDS
                    else word.capitalize()
                )
                for word in part.group(2).split(" ")
            )
            return f"Part {part.group(1)}: {title}"

        def extract_chapter_name(self, extracted_page, _chapter_name) -> None:
            if self.PART_PATTERN.search(extracted_page.text):
                extracted_page.text = ""

    class sub_chapter_splitter(SinglePatternSplitter):
        """The chapters of the book, e.g.
            5. THE THREE CHARACTERISTICS
        followed by three blank lines."""

        def __init__(self):
            name_pattern = r"[^\n]+"
            breaking_pattern = StructuralInfo.CHAPTER_OPENING_PATTERN
            SinglePatternSplitter.__init__(self, breaking_pattern, name_pattern)

        def get_sublevel_name(self, content_text):
            sublevel_name = SinglePatternSplitter.get_sublevel_name(self, content_text)
            if sublevel_name is None:
                return None
            sublevel_name = StructuralInfo.CHAPTER_NUMBER.sub("", sublevel_name.strip())
            return StructuralInfo.TITLE_FOOTNOTE_REFERENCE.sub("", sublevel_name)

    class section_splitter(SinglePatternSplitter):
        """The headings of a chapter of the book, e.g.
            IMPERMANENCE
        a centered line in capitals that is alone between blank lines."""

        def __init__(self):
            # The text of the pages is plain ASCII (see TextExtractor): the
            # quotes and apostrophes are folded to " and '. A title that
            # follows the running header of its page starts the text of the page
            # (the header is removed with the whitespace that follows it): it
            # is thus not indented.
            name_characters = r"[A-Z0-9\u00d1()&?,.:'\"\- ]"
            name_pattern = name_characters + r"*[A-Z]" + name_characters + r"*"
            breaking_pattern = r"(?:\A *|\n {20,})" + name_pattern + r" *\n"
            SinglePatternSplitter.__init__(self, breaking_pattern, name_pattern)

        def get_sublevel_name(self, content_text):
            """The runs of whitespace of a justified title (e.g. "1.  MIND AND
            BODY" in the list of the ñanas) are folded to a single space."""
            sublevel_name = SinglePatternSplitter.get_sublevel_name(self, content_text)
            if sublevel_name is None:
                return None
            return re.sub(r"\s+", " ", sublevel_name.strip())

    class lowest_level_to_paragraph_splitter(NameLessSinglePatternSplitter):
        def __init__(self):
            # A paragraph begins on a line indented by three spaces
            breaking_pattern = r"\n   (?=\S)"
            NameLessSinglePatternSplitter.__init__(self, breaking_pattern)

    # Document / Chapter / SubChapter / Section / Paragraphs
    level_names = ("Chapter", "SubChapter", "Section")
    level_splitters = (chapter_splitter, sub_chapter_splitter, section_splitter)

    @property
    def total_page_number(self) -> int:
        return 620

    def __init__(self):
        StructuralInfoBase.__init__(self)
        self._sanitizer = Sanitizer(self)
        # The original pdf document has a title that is depicted (as opposed to
        # written in text) in the cover illustration and thus cannot be
        # automatically extracted. It ends up in the headers of the pages.
        self.book_title = "MASTERING THE CORE TEACHINGS OF THE BUDDHA"

        # The pages are those of the pdf reader (counted from zero), in order.
        self._pages_info = {
            # The cover, the title page, the copyright, the dedication and the
            # Contents (whose dotted leaders are no text of the book)
            **{page_number: {"drop_page": True} for page_number in range(0, 12)},
            # The chapters that open with an illumination
            **{
                page_number: {"illumination": True}
                for page_number in self.ILLUMINATED_PAGE_NUMBERS
            },
            # The Preface and the Foreword do not belong to a Part: they belong
            # to a chapter that has no counterpart in the book.
            12: {
                "type": "chapter",
                "chapter_info": {"name": "Preface and Foreword"},
            },
            # The blank pages
            23: {"drop_page": True},
            25: {"drop_page": True},
            58: {
                # Origin of the typos on the letter spaced lines (pages 58, 142,
                # 143, 256, 309 and 433): the pdf justifies some lines by
                # spreading the space between the glyphs (a kerning adjustment
                # of -92 after each glyph, where the words of a regular line use
                # -26). The layout extraction of pypdf, which the converter
                # relies on, then writes
                #     Yo u   w i l l   fi n d   t h e m   i n   t h e   w r i t i n g s
                # where the plain extraction reads "You will find them in the
                # writings". A scan of the 620 pages (the layout lines whose
                # words are not words of the plain extraction of the page) found
                # six such lines: TrackedTextTypo puts back the plain text of the
                # line.
                "typo_and_fix": TrackedTextTypo.typo_and_fix(
                    "Teachings of a Buddhist Monk"
                ),
            },
            125: {"drop_page": True},
            142: {  # Letter spaced line, see page 58
                "typo_and_fix": TrackedTextTypo.typo_and_fix(
                    "You will find them in the writings of St. John of the Cross"
                ),
            },
            143: {  # Letter spaced line, see page 58
                "typo_and_fix": TrackedTextTypo.typo_and_fix(
                    "You will find them in all the branches of Buddhism."
                ),
            },
            165: {"drop_page": True},
            213: {"drop_page": True},
            215: {"drop_page": True},
            217: {
                # Origin of the typos on a possessive or a final letter (pages
                # 217, 385, 392 and 561): the apostrophe (or the last letter) is
                # a text run apart that the layout extraction sets far from its
                # word, hence the white space in "Kornfield   ’s". The
                # typographic quotes are already folded to ASCII when the typos
                # are fixed: the typos are thus declared with the folded
                # characters.
                "typo_and_fix": {"typo": "Kornfield\\s+'s", "fix": "Kornfield's"},
            },
            256: {  # Letter spaced line, see page 58
                "typo_and_fix": TrackedTextTypo.typo_and_fix(
                    "To get through the Dark Night on your own power and to get to "
                    "Equanimity"
                ),
            },
            309: {  # Letter spaced line, see page 58
                "typo_and_fix": TrackedTextTypo.typo_and_fix(
                    "You have my sympathy. The x-axis is the jhanas and subjhanas,"
                ),
            },
            331: {"drop_page": True},
            333: {"drop_page": True},
            385: {  # Detached possessive, see page 217
                "typo_and_fix": {"typo": "Wallace\\s+'s", "fix": "Wallace's"},
            },
            392: {  # Detached possessive, see page 217
                "typo_and_fix": {"typo": "Sufism\\s+'s", "fix": "Sufism's"},
            },
            433: {  # Letter spaced line, see page 58
                "typo_and_fix": TrackedTextTypo.typo_and_fix(
                    "We are currently experiencing a lay dharma renaissance, a "
                    "time of proliferation of dharma"
                ),
            },
            459: {"drop_page": True},
            561: {  # Detached last letter, see page 217
                "typo_and_fix": {"typo": 'disbelie\\s+f"', "fix": 'disbelief"'},
            },
            597: {"drop_page": True},
            # Starting from 598 we are in the Index section that is integrally
            # dropped (refer below to "_dropped_sections")
        }
        # The Index (that is of no use out of the paper book)
        self._dropped_sections = ["Index"]

    @property
    def pages_info(self) -> dict:
        return self._pages_info

    @property
    def dropped_sections(self) -> list[str]:
        return self._dropped_sections

    ##### Page numbers and headers

    def convert_to_logical_page_number(self, page_number):
        if page_number == 0:
            return "Cover"
        # The pages before the first Part use a roman numbering
        if page_number < self.FIRST_ARABIC_PAGE_NUMBER_INDEX:
            return roman.toRoman(page_number + 1).lower()
        return str(page_number - self.FIRST_ARABIC_PAGE_NUMBER_INDEX + 1)

    def _is_left_hand_page(self, page_number):
        """Left hand pages (verso) bear an even number, whatever the numbering."""
        if page_number < self.FIRST_ARABIC_PAGE_NUMBER_INDEX:
            return (page_number + 1) % 2 == 0
        return (page_number - self.FIRST_ARABIC_PAGE_NUMBER_INDEX + 1) % 2 == 0

    def page_opens_a_chapter_of_the_book(self, extracted_page):
        return re.match(self.CHAPTER_OPENING_PATTERN, extracted_page.text) is not None

    def get_page_header(self, extracted_page):
        """The running header of the pages, as a regular expression:
        - a left hand page bears its page number followed by the title of the
          book (by the title of the Preface, the Foreword or the Index within
          those),
        - a right hand page bears the title of its chapter (that the running
          header does not repeat as the title of the book does) followed by
          its page number.
        The pages that open a chapter of the book have no header (their page
        number is printed at the bottom), and neither have the pages of the
        title of the Parts.
        """
        page_number = extracted_page.page_number
        if page_number < 0 or page_number > self.LAST_PAGE_NUMBER_INDEX:
            raise ConverterError(
                f"Page number {page_number} is outside of book page numeration."
            )
        if page_number in self.HEADLESS_PAGE_NUMBERS:
            return ""
        if self.page_opens_a_chapter_of_the_book(extracted_page):
            return ""
        logical_page_number = self.convert_to_logical_page_number(page_number)
        if self._is_left_hand_page(page_number):
            return logical_page_number + r"\s+[A-Z][A-Z ]+"
        return r'[A-Z"\u201c][^a-z\n]*(?: ?[a-z])?\s+' + logical_page_number

    def sanitize_page_text(self, extracted_page):
        self._sanitizer.sanitize_page_text(extracted_page)
