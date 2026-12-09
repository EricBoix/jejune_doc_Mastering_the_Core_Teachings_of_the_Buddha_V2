import re


class TrackedTextTypo:
    """The typo of a line that the pdf sets with a wide spacing of its letters.

    Some lines of the pdf are justified by spreading the space between the
    glyphs (a kerning adjustment after each glyph) instead of between the
    words. The layout extraction of pypdf then inserts a space between most of
    the letters of the line:
        Yo u   w i l l   fi n d   t h e m   i n   t h e   w r i t i n g s
    whereas the plain extraction of the same page reads it right:
        You will find them in the writings
    """

    @staticmethod
    def pattern(plain_text):
        """The regular expression that matches the plain text once its letters
        are spread: optional white space (a non breaking space included)
        between the letters of a word and some between the words."""
        return r"\s+".join(
            r"\s*".join(re.escape(letter) for letter in word)
            for word in plain_text.split()
        )

    @classmethod
    def typo_and_fix(cls, plain_text):
        """The declaration (see StructuralInfoBase, key typo_and_fix) that
        puts the plain text back."""
        return {"typo": cls.pattern(plain_text), "fix": plain_text}
