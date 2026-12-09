
import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class GCodeBlock:
    line_number: int
    original: str
    words: dict = field(default_factory=dict)
    commands: list = field(default_factory=list)
    comments: list = field(default_factory=list)
    errors: list = field(default_factory=list)


WORD_PATTERN = re.compile(
    r'([A-Z])\s*([-+]?(?:\d+\.?\d*|\.\d+))',
    re.IGNORECASE
)

COMMAND_PATTERN = re.compile(
    r'\b([GM])\s*(\d+(?:\.\d+)?)',
    re.IGNORECASE
)


def remove_comments(line):
    comments = []

    def replace(match):
        comments.append(match.group(1).strip())
        return " "

    line = re.sub(r'\((.*?)\)', replace, line)

    if ';' in line:
        line = line.split(';', 1)[0]

    return line, comments


def parse_number(value):
    number = float(value)

    if number.is_integer():
        return int(number)

    return number


def parse_block(line, line_number=1):

    original = line.strip()

    clean, comments = remove_comments(original)

    clean = clean.upper().strip()

    block = GCodeBlock(
        line_number=line_number,
        original=original,
        comments=comments
    )

    if not clean:
        return block

    # Remove program block sequence labels such as N10.
    clean = re.sub(r'^\s*N\d+\s*', '', clean)

    # Extract G and M commands.
    commands = COMMAND_PATTERN.findall(clean)

    for letter, number in commands:
        block.commands.append(
            (letter.upper(), parse_number(number))
        )

    # Extract all address words.
    for match in WORD_PATTERN.finditer(clean):

        letter = match.group(1).upper()
        value = parse_number(match.group(2))

        if letter in block.words:
            block.errors.append(
                f"Duplicate address {letter}"
            )

        block.words[letter] = value

    return block


def parse_program(program):

    blocks = []

    for line_number, line in enumerate(
        program.splitlines(), start=1
    ):

        block = parse_block(line, line_number)

        if block.original:
            blocks.append(block)

    return blocks


def get_program_number(program):

    match = re.search(
        r'\bO\s*(\d+)',
        program,
        re.IGNORECASE
    )

    return match.group(1) if match else "0001"


def validate_addresses(block):

    valid_addresses = set(
        "NOGMXZUWFIJKRFPQDSTHBC"
    )

    for address in block.words:

        if address not in valid_addresses:

            block.errors.append(
                f"Unknown address: {address}"
            )

    return block

