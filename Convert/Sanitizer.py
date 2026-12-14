import re


class Sanitizer:
    """Sanitizer for Mastering the Core Teachings of the Buddha."""

    def __init__(self, structural_info):
        self.structural_info = structural_info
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
            # The pages opening a chapter have no header but print their page
            # number at the bottom.
            extracted_page.text = self.centered_page_number.sub("", extracted_page.text)
