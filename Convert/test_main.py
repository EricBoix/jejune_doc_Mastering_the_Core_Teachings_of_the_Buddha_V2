"""Tests of the converter of Mastering the Core Teachings of the Buddha."""

import re
from pathlib import Path

import pytest

from BulletFoldsToAMarkdownDash import BulletFoldsToAMarkdownDash
from Converter import Converter
from Sanitizer import Sanitizer
from StructuralInfo import StructuralInfo
from pdf_to_markdown import OutputProfile, ReferenceComment

SCRIPT_DIRECTORY = Path(__file__).parent
PDF_FILENAME = SCRIPT_DIRECTORY / ".." / "original_data" / "MCTB2.pdf"
REFERENCE_FILENAME = (
    SCRIPT_DIRECTORY
    / ".."
    / "result_data"
    / "2018_-_Daniel_M_Ingram_-_Mastering_the_Core_Teachings_of_the_Buddha_V2_-_local_converter_annotated.md"
)


class FakeExtractedPage:
    """The few attributes of an ExtractedPage that the structural information
    and the sanitizer look at."""

    def __init__(self, page_number, text):
        self.page_number = page_number
        self.text = text


@pytest.fixture(scope="module")
def annotated_markdown():
    converter = Converter(
        pdf_filename=str(PDF_FILENAME), structural_info=StructuralInfo()
    )
    output_filename = SCRIPT_DIRECTORY / "output.md"
    converter.get_document().to_markdown(str(output_filename), OutputProfile.ANNOTATED)
    return output_filename.read_text(encoding="utf-8")


def without_references(markdown):
    """The annotated markdown without the comments that tell the positional
    references (a header, a sentence or a table with its own), which the
    structure tests read around."""
    reference = ReferenceComment.PATTERN.pattern
    # Two passes: the pattern of a reference names its group, which one regular
    # expression cannot hold twice
    without_own_paragraphs = re.sub(rf"\n\n[ ]*{reference}(?=\n)", "", markdown)
    return re.sub(rf"[ ]?{reference}", "", without_own_paragraphs)


@pytest.fixture(scope="module")
def converted_markdown(annotated_markdown):
    return without_references(annotated_markdown)


def headings_of_level(markdown, level):
    pattern = re.compile("^" + "#" * level + " (.*)$", re.MULTILINE)
    return pattern.findall(markdown)


def test_main_output_matches_reference(annotated_markdown):
    if not REFERENCE_FILENAME.exists():
        pytest.skip("No validated reference file yet in result_data")
    assert annotated_markdown == REFERENCE_FILENAME.read_text(encoding="utf-8")


def test_clean_reference_is_the_annotated_reference_without_its_comments():
    # The manifest serves the clean file (clean_markdown_file): it is the
    # annotated reference that the clean profile makes, as the writer makes it
    result_data = Path(__file__).parent / ".." / "result_data"
    (annotated,) = result_data.glob("*_-_local_converter_annotated.md")
    clean = annotated.with_name(annotated.name.replace("_annotated.md", "_clean.md"))
    assert clean.read_text(encoding="utf-8") == OutputProfile.CLEAN.strip(
        annotated.read_text(encoding="utf-8")
    )


class TestStructure:
    def test_the_book_has_six_parts_and_the_ghost_chapter(self, converted_markdown):
        parts = headings_of_level(converted_markdown, 2)
        assert len(parts) == 7
        assert parts[0] == "Preface and Foreword"
        assert parts[1] == "Part I: The Fundamentals"
        assert parts[-1] == "Part VI: My Spiritual Quest"

    def test_the_book_has_72_chapters_the_preface_and_the_foreword(
        self, converted_markdown
    ):
        sub_chapters = headings_of_level(converted_markdown, 3)
        assert len(sub_chapters) == 72 + 2
        assert sub_chapters[:3] == [
            "PREFACE TO THE SECOND EDITION",
            "FOREWORD AND WARNING",
            "INTRODUCTION",
        ]

    def test_the_numbers_of_the_chapters_are_dropped(self, converted_markdown):
        for sub_chapter in headings_of_level(converted_markdown, 3):
            assert not re.match(r"[0-9]+\.", sub_chapter)

    def test_the_numbers_of_the_nanas_are_kept(self, converted_markdown):
        sections = headings_of_level(converted_markdown, 4)
        assert "1. MIND AND BODY" in sections
        assert "15. FRUITION" in sections

    def test_the_index_is_dropped(self, converted_markdown):
        assert "INDEX" not in headings_of_level(converted_markdown, 3)
        assert "5-MeO-DMT, 209" not in converted_markdown

    def test_no_running_header_remains(self, converted_markdown):
        # The converter notes (the annotated profile, see
        # OutputProfile) quote the running headers that they
        # tell were dropped: they are no text of the book. A note is on one line,
        # so removing it does not change the numbering of the lines.
        text_of_the_book = re.sub(r"<!-- Converter note:.*?-->", "", converted_markdown)
        assert "MASTERING THE CORE TEACHINGS OF THE BUDDHA" not in "".join(
            text_of_the_book.splitlines()[3:]
        )

    def test_no_footnote_body_remains(self, converted_markdown):
        assert "The Antidote: Happiness for People" not in converted_markdown


class TestChapterSplitter:
    structural_info = StructuralInfo()

    def test_the_title_page_of_a_part_opens_a_chapter_named_after_its_text(self):
        splitter = self.structural_info.chapter_splitter(self.structural_info)
        extracted_page = FakeExtractedPage(214, "PART IV\n\nINSIGHT")
        assert splitter.holds_new_chapter(extracted_page)
        assert splitter.get_chapter_name(extracted_page) == "Part IV: Insight"

    def test_the_small_words_of_the_title_of_a_part_are_not_capitalized(self):
        splitter = self.structural_info.chapter_splitter(self.structural_info)
        extracted_page = FakeExtractedPage(124, "PART II\n\nLIGHT AND SHADOWS")
        assert splitter.get_chapter_name(extracted_page) == (
            "Part II: Light and Shadows"
        )

    def test_the_text_of_the_title_page_of_a_part_is_dropped(self):
        splitter = self.structural_info.chapter_splitter(self.structural_info)
        extracted_page = FakeExtractedPage(458, "PART VI\n\nMY SPIRITUAL QUEST")
        splitter.extract_chapter_name(extracted_page, "Part VI: My Spiritual Quest")
        assert extracted_page.text == ""

    def test_a_page_that_starts_with_part_followed_by_prose_opens_no_chapter(self):
        splitter = self.structural_info.chapter_splitter(self.structural_info)
        extracted_page = FakeExtractedPage(
            30, "PART of the path is to see that the mind\nis not a thing."
        )
        assert not splitter.holds_new_chapter(extracted_page)

    def test_the_preface_and_the_foreword_remain_declared(self):
        splitter = self.structural_info.chapter_splitter(self.structural_info)
        extracted_page = FakeExtractedPage(12, "PREFACE TO THE SECOND EDITION")
        assert splitter.holds_new_chapter(extracted_page)
        assert splitter.get_chapter_name(extracted_page) == "Preface and Foreword"

    def test_the_six_parts_are_named_after_their_title_page(self, converted_markdown):
        assert headings_of_level(converted_markdown, 2)[1:] == [
            "Part I: The Fundamentals",
            "Part II: Light and Shadows",
            "Part III: The Shamatha Jhanas",
            "Part IV: Insight",
            "Part V: Awakening",
            "Part VI: My Spiritual Quest",
        ]


class TestBullets:
    def test_a_bullet_that_starts_an_item_becomes_a_markdown_dash(self):
        rule = BulletFoldsToAMarkdownDash()
        assert rule.fold("   • turn on the pain") == "   - turn on the pain"

    def test_the_rule_is_brought_by_the_book_and_holds(self):
        structural_info = StructuralInfo()
        assert structural_info.rule_if_holds("BulletFoldsToAMarkdownDash") is not None

    def test_the_items_of_a_list_follow_one_another_without_blank_line(
        self, converted_markdown
    ):
        assert (
            "\n- turn on sensations of the desire to get results\n"
            "- turn on the pain and unsettling sensations" in converted_markdown
        )

    def test_the_items_numbered_with_a_parenthesis_are_a_tight_list(
        self, converted_markdown
    ):
        # The book numbers them with a parenthesis; the markdown has them numbered
        # with a full stop (the declaration of the lists gives the form of the
        # marker), so that every reader of markdown sees a list
        assert "\n2. move on to the fourth jhana; or\n3. investigate" in (
            converted_markdown
        )

    def test_the_lines_of_the_character_sheet_are_the_items_of_a_list(
        self, converted_markdown
    ):
        assert (
            "\n- Kindness toward ourselves\n"
            "- Kindness toward others, both humans and non-humans\n"
        ) in converted_markdown

    def test_the_meditation_schedule_is_a_list_that_ends_with_its_last_slot(
        self, converted_markdown
    ):
        # The page marker (the annotated profile, see OutputProfile)
        # stands between the last slot and the paragraph that follows it, with the converter notes of the page (the running
        # header that was dropped) on the lines that follow it.
        assert re.search(
            r"\n- 10:30 p.m. Recline\n\n"
            r"(?:<!-- page reader=93 pdf=117 -->\n"
            r"(?:<!-- Converter note: [^\n]* -->\n)*\n)?"
            r"Reminders:",
            converted_markdown,
        )

    def test_no_bullet_remains_in_the_markdown(self, converted_markdown):
        assert "•" not in converted_markdown
        assert "\n- turn on sensations of the desire to get results" in (
            converted_markdown
        )


class TestPageNumbering:
    structural_info = StructuralInfo()

    def test_front_matter_is_numbered_in_roman_digits(self):
        assert self.structural_info.convert_to_logical_page_number(6) == "vii"
        assert self.structural_info.convert_to_logical_page_number(12) == "xiii"
        assert self.structural_info.convert_to_logical_page_number(22) == "xxiii"

    def test_body_is_numbered_from_the_title_page_of_the_first_part(self):
        assert self.structural_info.convert_to_logical_page_number(24) == "1"
        assert self.structural_info.convert_to_logical_page_number(26) == "3"
        assert self.structural_info.convert_to_logical_page_number(619) == "596"


class TestRunningHeaders:
    structural_info = StructuralInfo()

    def header_matches(self, page_number, text):
        extracted_page = FakeExtractedPage(page_number, text)
        header = self.structural_info.get_page_header(extracted_page)
        return re.match(header, text) is not None

    def test_left_hand_page_bears_the_title_of_the_book(self):
        text = "4  MASTERING THE CORE TEACHINGS OF THE BUDDHA\n\n   We can improve"
        assert self.header_matches(27, text)

    def test_left_hand_page_of_the_front_matter_bears_the_title_of_its_chapter(self):
        assert self.header_matches(17, "xviii  FOREWORD AND WARNING\n\n   neurotic")

    def test_right_hand_page_bears_the_title_of_its_chapter(self):
        assert self.header_matches(28, "INTRODUCTION  5\n\npowerful visions")
        assert self.header_matches(
            130, "BUDDHISM VERSUS THE BUDDHA a  107\n\nbe special"
        )

    def test_page_opening_a_chapter_has_no_header(self):
        text = "5. THE THREE CHARACTERISTICS\n\n\n\n   he three characteristics"
        extracted_page = FakeExtractedPage(44, text)
        assert self.structural_info.get_page_header(extracted_page) == ""

    def test_page_of_the_closing_quotes_has_no_header(self):
        extracted_page = FakeExtractedPage(596, '"The causal vehicle of the paramitas')
        assert self.structural_info.get_page_header(extracted_page) == ""


class TestSanitizer:
    sanitizer = Sanitizer(StructuralInfo())

    def sanitize(self, page_number, text):
        extracted_page = FakeExtractedPage(page_number, text)
        self.sanitizer.sanitize_page_text(extracted_page)
        return extracted_page.text

    def test_chapter_without_drop_cap_is_left_as_is(self):
        text = (
            "PREFACE TO THE SECOND EDITION\n\n\n\n"
            "I started writing the small pamphlets and\n"
            "locally printed books\n"
        )
        assert self.sanitize(12, text) == text

    def test_page_number_at_the_bottom_of_a_chapter_opening_page_is_dropped(self):
        text = (
            "5. THE THREE CHARACTERISTICS\n\n\n\n"
            "   The three characteristics\nof impermanence\n"
            "\n" + " " * 58 + "21\n"
        )
        assert not self.sanitize(44, text).rstrip().endswith("21")

    def test_footnotes_at_the_bottom_of_a_page_are_dropped(self):
        text = (
            "   Even deep insights can be unpleasant!1\n\n\n\n\n"
            "1 See The Antidote: Happiness for People Who Can't Stand\n"
            "Positive Thinking, by Oliver Burkeman.\n"
        )
        assert self.sanitize(53, text) == "   Even deep insights can be unpleasant!1"


class TestMaximumLineLengthOption:
    def test_default_leaves_the_choice_to_the_converter(self, monkeypatch):
        import main

        monkeypatch.setattr("sys.argv", ["main.py"])
        assert main.parse_arguments().maximum_line_length is None

    def test_value_is_parsed(self, monkeypatch):
        import main

        monkeypatch.setattr("sys.argv", ["main.py", "--maximum_line_length", "0"])
        assert main.parse_arguments().maximum_line_length == 0


class TestIlluminations:
    structural_info = StructuralInfo()

    def test_the_book_holds_the_rule_IlluminatedLettering(self):
        assert self.structural_info.rule_holds("IlluminatedLettering")

    def test_the_chapter_opening_with_a_drop_cap_declares_an_illumination(self):
        # 1. INTRODUCTION, whose first letter is the drop cap "I"
        assert self.structural_info.page_info(26).illumination

    def test_the_preface_that_has_no_drop_cap_declares_no_illumination(self):
        assert not self.structural_info.page_info(12).illumination

    def test_no_declared_illumination_comes_with_a_delimiter(self):
        for page_number in StructuralInfo.ILLUMINATED_PAGE_NUMBERS:
            page_info = self.structural_info.page_info(page_number)
            assert page_info.illumination_delimiter is None
