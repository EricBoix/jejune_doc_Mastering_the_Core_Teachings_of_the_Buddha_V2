import re


class Sanitizer:
    """Sanitizer for Mastering the Core Teachings of the Buddha."""

    def __init__(self, structural_info):
        self.structural_info = structural_info
        # The title of a chapter (see StructuralInfo.CHAPTER_OPENING_PATTERN)
        # followed by the first two lines of its text.
        self.chapter_opening = re.compile(
            r"\A(?P<title>[^\n]+)\n{3,}(?P<first_line>[^\n]*)\n(?P<second_line>[^\n]*)\n"
        )
        # The number of a page printed at the bottom of its centered line.
        self.centered_page_number = re.compile(r"\n {20,}[0-9]+\s*\Z")
        # The footnotes of a page are set at its bottom, below at least two
        # blank lines, each one starting with its number e.g.
        #     1 See The Antidote: Happiness for People Who Can't Stand [...]
        # (a footnote that is longer than a line wraps on the following lines).
        self.footnotes = re.compile(r"\n{3,}[0-9]{1,2} [^\n]*(?:\n[^\n]*)*\Z")

    def sanitize_page_text(self, extracted_page):
        """
        After extraction of the text from the original pdf, some ad hoc
        manual cleaning is alas required. The header of the page is removed
        beforehand by the rule RunningHeaderIsRemovedByPattern, from the pattern
        that StructuralInfo.get_page_header declares.
        """
        # The footnotes are dropped: set at the bottom of the page, they end up
        # glued within the sentence that a page break cuts (the references to
        # the footnotes remain, as digits that end a word, in the text).
        extracted_page.text = self.footnotes.sub("", extracted_page.text)
        if self.structural_info.page_opens_a_chapter_of_the_book(extracted_page):
            extracted_page.text = self._repair_drop_cap(extracted_page.text)
            # The pages opening a chapter have no header but print their page
            # number at the bottom.
            extracted_page.text = self.centered_page_number.sub("", extracted_page.text)

    def _repair_drop_cap(self, page_text):
        """Puts the drop cap of a chapter back where it belongs.

        The first letter of a chapter is a drop cap spreading over two lines.
        The text of the layout is thus missing it at the beginning of the first
        line of the text (which then starts with a lowercase letter) whereas
        the drop cap ends up as the very first character of the second line:
                    1.   INTRODUCTION



               f you have not yet read the Foreword and Warning, please do so
            I often been called a "spiritual path", [...]
        A drop cap that is a word on its own ("I") is followed by a space that
        is dropped with it. The chapters without a drop cap (e.g. the Preface)
        start with a capital letter and are left as they are.
        """
        opening = self.chapter_opening.match(page_text)
        if opening is None:
            return page_text
        first_line = opening.group("first_line")
        second_line = opening.group("second_line")
        if not first_line.strip() or not second_line:
            return page_text
        if not first_line.lstrip()[0].islower():
            return page_text
        indentation = first_line[: len(first_line) - len(first_line.lstrip())]
        repaired_first_line = indentation + second_line[0] + first_line.lstrip()
        repaired_second_line = second_line[1:].lstrip(" ")
        return (
            page_text[: opening.start("first_line")]
            + repaired_first_line
            + "\n"
            + repaired_second_line
            + page_text[opening.end("second_line") :]
        )
