import os
import sys
import shutil
import signal
import logging
import subprocess
import argparse
from Converter import Converter
from StructuralInfo import StructuralInfo
from pdf_to_markdown import (
    OutputProfile,
    PrintDocument,
    PrintRawPages,
    RuleListing,
    RuleRecommendation,
)
from markdown_pdf import MarkdownPdf, Section

DEBUG = False


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Convert Mastering the Core Teachings of the Buddha to markdown."
    )
    parser.add_argument(
        "--output_directory",
        type=str,
        metavar="DIR",
        help="Relative path to output directory (default is CWD).",
    )
    parser.add_argument(
        "--maximum_line_length",
        type=int,
        metavar="N",
        default=None,
        help="Break paragraph lines longer than N characters (no new paragraph "
        "is introduced). 0 disables breaking (default: the converter's own value).",
    )
    parser.add_argument(
        "--profile",
        choices=[profile.value for profile in OutputProfile],
        default=OutputProfile.ANNOTATED.value,
        help="Which comments the markdown carries: clean (none), markers (the "
        "page markers) or annotated (every comment, the references of the "
        "sentences among them). Default: annotated.",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run tests instead of converting.",
    )
    parser.add_argument(
        "--rules",
        action="store_true",
        help="Print the typographic rules of the document (JSON) instead of "
        "converting.",
    )
    parser.add_argument(
        "--rule-recommendation",
        metavar="SLUG",
        default=None,
        help="Convert the document and print (JSON) what the conversion says "
        "about the typographic rule SLUG, instead of writing the markdown.",
    )
    parser.add_argument(
        "--warnings",
        action="store_true",
        help="Report conversion warnings (e.g. typos that cannot be found).",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Report debug traces of the conversion (implies --warnings).",
    )

    args = parser.parse_args()

    return args


def configure_logging(warnings_enabled, debug_enabled):
    # The pdf_to_markdown package stays silent unless logging is configured.
    if debug_enabled:
        logging.basicConfig(level=logging.DEBUG, format="%(message)s")
    elif warnings_enabled:
        logging.basicConfig(level=logging.WARNING, format="%(message)s")


def move_outputs_to_output_dir(output_dir, profile):
    input_dir = os.getcwd()
    converted_markdown_source = os.path.join(input_dir, "output.md")

    if not os.path.exists(converted_markdown_source):
        print(
            f"Converted markdown output file ({converted_markdown_source}) not found. Exiting."
        )
        sys.exit()

    converted_markdown_target = os.path.join(
        output_dir,
        "2018_-_Daniel_M_Ingram_-_Mastering_the_Core_Teachings_of_the_Buddha_V2_-_local_converter_"
        + profile.value
        + ".md",
    )
    shutil.move(converted_markdown_source, converted_markdown_target)
    if DEBUG:
        print("Following file moved to output:")
        print(f"  - {converted_markdown_target}")


def convert(maximum_line_length=None, rule_slug=None, profile=OutputProfile.ANNOTATED):
    pdf_filename = os.path.join(
        os.path.dirname(__file__),
        "..",
        "original_data",
        "MCTB2.pdf",
    )

    if DEBUG:
        PrintRawPages(pdf_filename).pages()

    converter = Converter(
        pdf_filename=pdf_filename,
        structural_info=StructuralInfo(),
        maximum_line_length=maximum_line_length,
    )

    document = converter.get_document()
    if rule_slug is not None:
        # Nothing is written: the evidence about the rule is all that is asked for
        print(RuleRecommendation.of_converter(converter).to_json(rule_slug))
        return

    # Generate the markdown file
    target_file_basename = "output"
    document.to_markdown(target_file_basename + ".md", profile)

    # Generate the pdf file out of markdown content
    pdf = MarkdownPdf(toc_level=4, optimize=True)
    pdf.add_section(Section(open("output.md", encoding="utf-8").read()))
    pdf.meta["title"] = "Pdf generated out of markdown"
    pdf.save(target_file_basename + ".pdf")

    # On debugging purposes
    if DEBUG:
        printer = PrintDocument(document)
        # printer.pages()
        # printer.paragraphs()
        printer.with_subchapter_sentences()


if __name__ == "__main__":
    # Exit silently (like usual Unix tools) when the reader of our stdout
    # (e.g. `| head`) closes the pipe, instead of raising BrokenPipeError.
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    args = parse_arguments()
    if args.rules:
        print(RuleListing(StructuralInfo()).to_json())
        sys.exit(0)
    if args.rule_recommendation:
        convert(args.maximum_line_length, rule_slug=args.rule_recommendation)
        sys.exit(0)
    if args.test:
        result = subprocess.run(["pytest", "test_main.py"])
        sys.exit(result.returncode)
    configure_logging(args.warnings, args.debug)
    profile = OutputProfile(args.profile)
    convert(args.maximum_line_length, profile=profile)
    if args.output_directory:
        move_outputs_to_output_dir(args.output_directory, profile)
