from pdf_to_markdown import (
    ConverterBase,
    Document,
)


class Converter(ConverterBase):
    """
    Converter for Mastering the Core Teachings of the Buddha (second edition).
    """

    # Lines of paragraphs longer than this are broken (markdownlint MD013),
    # without starting new paragraphs.
    DEFAULT_MAXIMUM_LINE_LENGTH = 800

    def __init__(self, pdf_filename, structural_info, maximum_line_length=None):
        document = Document(structural_info.book_title)
        if maximum_line_length is None:
            maximum_line_length = self.DEFAULT_MAXIMUM_LINE_LENGTH
        ConverterBase.__init__(
            self, pdf_filename, document, structural_info, maximum_line_length
        )

    def build_document(self) -> None:
        ConverterBase.build_document(self)
        # The hyphens of the typesetter are repaired once the text of the
        # paragraphs is final (the paragraphs spreading over two pages merged),
        # the vocabulary of the whole book being the evidence.
        hyphenation_rule = self.structural_info.rule_if_holds(
            "HyphenatedWordsAreRepaired"
        )
        if hyphenation_rule is not None:
            self.hyphenation_repair = hyphenation_rule.repair(
                self.document, self._diagnostics
            )
