# Daggerheart Card Double-Sided PDF Tool

Create printable double-sided card sheets from front card images. The script places up to six front cards on a Letter-sized PDF page, then creates a matching back side of the card.  This lets you print out cards on Card Stock and with a double sided printer, cut out the cards without needing to fold them.

This script works with cards from the official [Daggerheart Card Creator](https://cardcreator.daggerheart.com/).  Export your custom card as a .PNG, not a .PDF 

## Requirements

This project uses [`uv`](https://docs.astral.sh/uv/getting-started/installation/) to run the script and install its Python dependencies from the inline metadata in `make_centered_card_pdf.py`.

The script expects `CardBackground.png` to be in the project root. The back image is fixed and is not configurable.

## Install uv

### macOS

Recommended standalone installer:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

If you use Homebrew:

```bash
brew install uv
```

### Windows

In PowerShell:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

If you use WinGet:

```powershell
winget install --id=astral-sh.uv -e
```

### Linux

Recommended standalone installer:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

If `curl` is not installed:

```bash
wget -qO- https://astral.sh/uv/install.sh | sh
```

After installing uv, open a new terminal or follow the installer output to update your PATH.

## Run the script

From the project root:

```bash
uv run --script make_centered_card_pdf.py "Druid Class.png"
```

You can specify one or more front card image paths:

```bash
uv run --script make_centered_card_pdf.py "Druid Class.png" "Rogue Class.png"
```

Paths with spaces must be quoted. Relative paths are resolved from the directory where you run the command:

```bash
uv run --script make_centered_card_pdf.py "cards/Druid Class.png" "cards/Rogue Class.png"
```

Absolute paths also work:

```bash
uv run --script make_centered_card_pdf.py "/Users/you/cards/Druid Class.png"
```

## Output

By default, generated PDFs are written directly to `output/`. The filename includes shortened versions of the front image names. For example:

```bash
uv run --script make_centered_card_pdf.py "Druid Class.png" "Rogue Class.png"
```

writes:

```text
output/card-sheets-druid-rogue.pdf
```

Use `--output-dir` to write the generated PDF somewhere else:

```bash
uv run --script make_centered_card_pdf.py --output-dir print-ready "Druid Class.png" "Rogue Class.png"
```

writes:

```text
print-ready/card-sheets-druid-rogue.pdf
```

The output directory is created automatically if it does not exist. Front card image paths are still specified as positional arguments after any options.

## Tolerance Zoom

By default, back cards are printed 5% larger than front cards. This helps ensures the back card will fully cover the front card depending upon the tolerance of your printer. This is controlled by `--tolerance-zoom`, which defaults to `1.05`.

```bash
uv run --script make_centered_card_pdf.py --tolerance-zoom 1.05 "Druid Class.png" "Rogue Class.png"
```

Use a larger or smaller multiplier if your printer needs more or less bleed on the back side:

```bash
uv run --script make_centered_card_pdf.py --tolerance-zoom 1.10 "Druid Class.png" "Rogue Class.png"
```

A value of `1.00` makes the back card the same size as the front card.

## Layout behavior

- Front cards are printed at exactly 2.5 x 3.5 inches.
- Back cards use the Tolerance Zoom multiplier, defaulting to 5% larger at 2.625 x 3.675 inches, while keeping the same center point as the matching front card.
- Each PDF page is standard US Letter size: 8.5 x 11 inches.
- Front images are grouped in batches of six.
- Each batch creates two pages:
  - one page with the specified front images distributed evenly
  - one page with `CardBackground.png` placed at the exact same centers
- If you provide more than six front images, the script creates another pair of pages for the next group.
