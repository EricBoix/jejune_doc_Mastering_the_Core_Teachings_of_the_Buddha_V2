import re
from collections import Counter
from dataclasses import replace

import nltk
from nltk.corpus import wordnet

from pdf_to_markdown import ConverterError, Flow, ParagraphBlock
from pdf_to_markdown.DiagnosticsReporter import DiagnosticsReporter
from pdf_to_markdown.typo_rules import TypoRuleForDocument


class HyphenatedWordsAreRepaired(TypoRuleForDocument):
    """The words that the typesetter cut with a hyphen at the end of a printed
    line are repaired in the text of the paragraphs.

    The book is set justified and hyphenated: a word that does not fit at the
    end of a line is cut with a hyphen, and the line break then becomes a space
    in the text of the paragraph:
        real- izing        obvi - ous        cross- pollination
    The first two are the hyphens of the typesetter (the word is "realizing",
    "obvious"), the third is the hyphen of a compound word (the word is
    "cross-pollination") that happened to be cut at its hyphen. Nothing in the
    text of the pdf tells them apart (the hyphens are all the same glyph, set
    the same way at the right margin).

    - **Declaration:** the rule is in `valid_rules`, and listed in `book_rules`
      with the decisions of the doc-steward (the words to join, the compounds to
      keep, the compounds awaiting a decision, all lowercase and as they must
      end up in the text).
    - **Boundary:** the hyphens that are followed by a space (or that stand
      between two spaces) within the text of a paragraph. A hyphen in the middle
      of a line is no cut: it is the author's. A suspended hyphen ("short- and
      long-term") is left as it is. The titles and the tables are not read.
    - **Decisions,** taken in this order for each cut word:
      1. the tail is one of SUSPENDED_TAILS: the text is left as it is;
      2. the word is declared by the doc-steward: it is joined ("worrying") or
         kept hyphenated ("cross-pollination") as declared;
      3. the compound ("a-b") is met elsewhere in the book: the space is
         dropped (even when the joined word is met too: the author typed a
         hyphen);
      4. the joined word ("ab") is met elsewhere in the book, as a word that no
         hyphen touches: the word is joined;
      5. the joined word is a word of the English dictionary: the spelling of
         the dictionary is taken ("shortsighted", "photograph");
      6. the tail is no word of the English dictionary ("encyclo- pedia",
         "worry- ing"): it is the end of a word cut between two syllables, the
         word is joined. (The head tells nothing: "hyper", "non" or "micro" are
         no word of their own and yet are prefixes of compounds.);
      7. otherwise the tail is a word: the hyphen is kept, only the space is
         dropped ("hyper- excited" becomes "hyper-excited"). Nothing settles
         such a word, an orphan of the rules: the doc-steward is to disambiguate
         it. The orphans that the book does not list as awaiting a decision are
         reported, and so are the declared words that no cut word of the text
         calls for (a stale declaration).
    - **Code:** `HyphenatedWordsAreRepaired.repair`, asked by
      `HyphenatedWordsAreRepaired.apply_to_flow`, which pdf-to-markdown calls
      (see `TypoRuleForDocument`) on the flow of blocks once the paragraphs are
      final (the paragraphs spreading over two pages merged: the vocabulary of
      the whole book is the evidence of the decisions 3 and 4).
    - **Trap:** a compound whose second half is met nowhere else and is no word
      of the dictionary is joined ("dewormer"); a closed compound that the
      dictionary ignores is kept hyphenated ("tag-line"). Both are for the
      doc-steward to declare. A word cut in a chain of hyphens is decided by its
      last pair ("moment-to- moment" is the pair "to-moment").

    The class holds no word of any book, and nothing that a conversion
    produces (see Repair). The English dictionary is the WordNet corpus of NLTK,
    downloaded once when it is missing, as pdf-to-markdown does for the tokenizer
    of its sentences.
    """

    # What a hyphen followed by one of these words suspends: "short- and long-
    # term", "non- or anti-" (and not a word cut in two).
    SUSPENDED_TAILS = frozenset({"and", "or", "to"})

    # A word cut in two: the letters, a hyphen then a space or a space, a hyphen
    # and a space (the hyphen is then a text run apart).
    CUT_WORD = re.compile(
        r"(?<![A-Za-z])(?P<head>[A-Za-z]+)(?P<gap> - |- )(?P<tail>[A-Za-z]+)"
    )
    # The words that no hyphen touches and the compounds of the text
    FREE_WORD = re.compile(r"(?<![A-Za-z-])[A-Za-z]+(?![A-Za-z-])")
    COMPOUND = re.compile(r"(?<![A-Za-z])[A-Za-z]+-[A-Za-z]+(?![A-Za-z])")

    class EnglishDictionary:
        """The words of the English language, as WordNet knows them: an
        inflected form is a word of the dictionary when its lemma is (see
        nltk.corpus.wordnet.morphy): "developed" is, "ing" is not."""

        RESOURCE = "wordnet"

        def __init__(self):
            try:
                wordnet.ensure_loaded()
            except LookupError:
                if not nltk.download(self.RESOURCE, quiet=True):
                    raise ConverterError(
                        f"The {self.RESOURCE} corpus of NLTK is missing and its "
                        "download failed, download it with: "
                        f"python -m nltk.downloader {self.RESOURCE}"
                    )
                wordnet.ensure_loaded()

        def __contains__(self, word: str) -> bool:
            return wordnet.morphy(word.lower()) is not None

    def __init__(
        self,
        words_to_join: frozenset[str] = frozenset(),
        compounds_to_keep: frozenset[str] = frozenset(),
        compounds_awaiting_decision: frozenset[str] = frozenset(),
        english_dictionary=None,
    ):
        """The words to join, the compounds to keep and the compounds awaiting a
        decision are the declarations of the book (e.g. "worrying",
        "cross-pollination"). The english dictionary answers to "word in
        english_dictionary": by default the one of WordNet, that is only built
        (and downloaded when missing) by the first repair."""
        self.words_to_join = frozenset(word.lower() for word in words_to_join)
        self.compounds_to_keep = frozenset(
            compound.lower() for compound in compounds_to_keep
        )
        self.compounds_awaiting_decision = frozenset(
            compound.lower() for compound in compounds_awaiting_decision
        )
        self._english_dictionary = english_dictionary

    def apply_to_flow(self, flow: Flow, diagnostics: DiagnosticsReporter) -> Flow:
        return self.repair(flow, diagnostics).flow

    def repair(
        self, flow: Flow, diagnostics: DiagnosticsReporter | None = None
    ) -> "HyphenatedWordsAreRepaired.Repair":
        """Repairs the text of the paragraphs of the flow and returns what was
        decided (see Repair), with the repaired flow (the flow given is left as it
        is)."""
        english_dictionary = self._english_dictionary or self.EnglishDictionary()
        repair = self.Repair(
            self,
            flow,
            english_dictionary,
            DiagnosticsReporter.default_if_none(diagnostics),
        )
        repair.run()
        return repair

    class Repair:
        """One repair of one flow: the vocabulary read in its text and the
        decisions taken (a rule holds nothing that a conversion produces)."""

        def __init__(self, rule, flow, english_dictionary, diagnostics):
            self._rule = rule
            self._flow = flow
            # The repaired flow, once the repair has run
            self.flow = flow
            self._english_dictionary = english_dictionary
            self._diagnostics = diagnostics
            self._free_words: set[str] = set()
            self._compounds: set[str] = set()
            # The declared words that a cut word of the text called for
            self._declared_words_met: set[str] = set()
            # The orphans of the rules (decision 7), lowercase compounds
            self.orphans: set[str] = set()
            # How many hyphens were decided by each decision, and the cut words
            # of each decision for review.
            self.decisions: Counter = Counter()
            self.pairs_per_decision: dict[str, Counter] = {}

        def run(self) -> None:
            self._read_vocabulary(self._sentences())
            self.flow = Flow(
                tuple(
                    (
                        replace(
                            block,
                            sentences=tuple(
                                replace(
                                    sentence,
                                    text=self._rule.CUT_WORD.sub(
                                        self._repaired, sentence.text
                                    ),
                                )
                                for sentence in block.sentences
                            ),
                        )
                        if isinstance(block, ParagraphBlock)
                        else block
                    )
                    for block in self._flow.blocks
                ),
                self._flow.page_records,
            )
            self._report_declared_words_never_met()
            self._report_orphans_not_listed()
            self._diagnostics.debug(
                f"Hyphenated words repaired: {dict(self.decisions)}"
            )

        def _sentences(self) -> list:
            return [
                sentence
                for block in self._flow.blocks
                if isinstance(block, ParagraphBlock)
                for sentence in block.sentences
            ]

        def _read_vocabulary(self, sentences) -> None:
            for sentence in sentences:
                # The cut words are not evidence for themselves: their halves
                # are taken out of the text before it is read.
                text = self._rule.CUT_WORD.sub(" ", sentence.text)
                self._free_words.update(
                    word.lower() for word in self._rule.FREE_WORD.findall(text)
                )
                self._compounds.update(
                    compound.lower() for compound in self._rule.COMPOUND.findall(text)
                )

        def _repaired(self, match: re.Match) -> str:
            head, tail = match.group("head", "tail")
            compound = f"{head}-{tail}"
            joined = head + tail
            if tail.lower() in self._rule.SUSPENDED_TAILS:
                return self._decided("suspended", match, match.group(0))
            if joined.lower() in self._rule.words_to_join:
                self._declared_words_met.add(joined.lower())
                return self._decided("declared to join", match, joined)
            if compound.lower() in self._rule.compounds_to_keep:
                self._declared_words_met.add(compound.lower())
                return self._decided("declared to keep", match, compound)
            if compound.lower() in self._compounds:
                return self._decided("compound met elsewhere", match, compound)
            if joined.lower() in self._free_words:
                return self._decided("joined met elsewhere", match, joined)
            if joined in self._english_dictionary:
                return self._decided("joined in the dictionary", match, joined)
            if tail not in self._english_dictionary:
                return self._decided("joined tail that is no word", match, joined)
            self.orphans.add(compound.lower())
            return self._decided("orphan, hyphen kept", match, compound)

        def _decided(self, decision: str, match: re.Match, repaired: str) -> str:
            self.decisions[decision] += 1
            self.pairs_per_decision.setdefault(decision, Counter())[match.group(0)] += 1
            return repaired

        def _report_declared_words_never_met(self) -> None:
            """A declared word that no cut of the text calls for is a stale
            one."""
            never_met = sorted(
                (
                    self._rule.words_to_join
                    | self._rule.compounds_to_keep
                    | self._rule.compounds_awaiting_decision
                )
                - self._declared_words_met
                - self.orphans
            )
            if never_met:
                self._diagnostics.warn(
                    "Declared hyphenated words that no cut word of the text "
                    f"calls for: {never_met}"
                )

        def _report_orphans_not_listed(self) -> None:
            """The orphans that nobody listed are what is left to
            disambiguate."""
            not_listed = sorted(self.orphans - self._rule.compounds_awaiting_decision)
            if not_listed:
                self._diagnostics.warn(
                    "Hyphenated words that no rule settles and that the book "
                    "does not list, to be declared (or kept awaiting a "
                    f"decision): {not_listed}"
                )
