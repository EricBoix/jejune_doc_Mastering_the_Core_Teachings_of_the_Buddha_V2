from pdf_to_markdown.typo_rules import TypoRuleForCharacters


class BulletFoldsToAMarkdownDash(TypoRuleForCharacters):
    """The bullet that marks an item of a list is folded to the dash, the
    marker of a markdown list item.

    The book sets its lists with U+2022 BULLET. A bullet followed by a space
    thus becomes "- ", which markdownlint rule MD004 wants to be the one marker
    of the lists of a document. The folding is many-to-one: a hyphen that
    starts a line of text is not told apart from a folded bullet afterwards.
    Action site: TextExtractor.extract_all, through
    TextSanitizer.sanitize_characters.
    """

    BULLET = "•"  # U+2022 BULLET
    DASH = "-"  # U+002D ASCII HYPHEN-MINUS

    def fold(self, text: str) -> str:
        return text.replace(self.BULLET, self.DASH)
