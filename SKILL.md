---
name: text-humanizer
description: Clean AI-generated Chinese text by fixing unnatural spacing, punctuation, and line breaks while preserving meaning. Use when the user asks to remove AI-like formatting, humanize Chinese text, normalize Chinese typography, fix mixed Chinese-English spacing, repair punctuation, or process text exported from ChatGPT, Claude, or other LLMs.
---

# Text Humanizer

Clean AI-generated Chinese text so it reads like naturally formatted Chinese prose.

## Scope

Apply only formatting-level changes:

- Remove unnecessary spaces between Chinese characters and English letters, numbers, percent signs, units, and symbols.
- Normalize half-width punctuation to full-width punctuation in Chinese contexts.
- Preserve English abbreviations such as `e.g.`, `i.e.`, `et al.`, `Dr.`, and decimal numbers such as `0.058`.
- Merge accidental line breaks inside one paragraph.
- Preserve blank lines between paragraphs.

Do not rewrite meaning, tone, facts, argument structure, or terminology unless the user explicitly asks for rewriting.

## Usage

Use the bundled script for file or batch processing:

```bash
python scripts/humanize.py input.txt > output.txt
python scripts/humanize.py --text "TEXT_TO_CLEAN"
Get-Content input.txt | python scripts/humanize.py
```

In Python:

```python
from scripts.humanize import humanize

result = humanize(text)
```

## Workflow

1. Read the user's text or file.
2. Run `humanize()` or the command-line script.
3. Return the cleaned text only, unless the user asks for an explanation.

## Guardrails

- Do not modify pure English paragraphs.
- Do not remove spaces inside normal English phrases.
- Preserve Markdown headings, lists, code blocks, and tables when present.
- If the user requests deeper rewriting, separate formatting cleanup from stylistic rewriting.
