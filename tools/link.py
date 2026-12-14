"""Update one catalog row after checking the published version and file."""
from pathlib import Path
import re
import sys

from package import require, SLUG


def update(text, paper, doi):
    require(SLUG.fullmatch(paper) and re.fullmatch(r"10\.5281/zenodo\.[0-9]+", doi),
            "Unexpected paper name or DOI")
    marker = f"<!-- doi:{paper} -->"
    lines = text.splitlines()
    rows = [i for i, line in enumerate(lines) if line.endswith(marker)]
    require(len(rows) == 1, "Expected one catalog row for this paper")
    index = rows[0]
    cells = lines[index].split("|")
    require(len(cells) == 7, "Invalid catalog columns")
    cells[-2] = f" [{doi}](https://doi.org/{doi}) "
    lines[index] = "|".join(cells)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    path = Path("README.md")
    path.write_text(update(path.read_text(encoding="utf-8"), *sys.argv[1:]),
                    encoding="utf-8", newline="\n")
