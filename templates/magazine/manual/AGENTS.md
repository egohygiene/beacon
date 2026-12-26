# Phone manual preset

Use the [magazine toolchain](../README.md), Python 3.11+, jsonschema 4 and
Poppler (pdftotext and pdftoppm). From the Beacon root, use a fresh, local,
private workspace outside the repository.

```sh
root=$(mktemp -d)
script=templates/magazine/scripts/manual.py
source_file=templates/magazine/manual/example.json
python3 "$script" build "$source_file" "$root/working"
python3 "$script" validate "$source_file" "$root/working"
python3 -B templates/magazine/scripts/test_manual.py
```

Only the author supplies content. Copy the [synthetic example](example.json).
Keep a lower-case slug, two-digit edition, audience, and six unique page IDs
in reading order. Titles and bodies are short English plain text. Start with
a letter, limit words to 15 characters and titles/bodies to 21/110 characters.
Use ordinary spaces and simple punctuation. The preset trades typography
flexibility for an easily inspected mobile layout. The magazine renderer uses
the neutral theme, digital geometry and an illustrated step marker per page.

For a non-generated guide use JSON null for prompt. For missing generation
history use "unavailable". With "restricted", pass --prompt /private/file.md
to build. Preserve the exact bytes in the restricted sidecar. Never guess,
reconstruct or paste a private prompt into version control or review comments.

Keep the entire working directory private. The [v1 schema](metadata.schema.json)
records the source checksum, review state, ordered page files, PDF and prompt
state. Review starts at draft. Only a reviewer should advance to in-review or
reviewed. Regenerate in a new directory after edits. Validate with the same
Poppler and fonts used for the build because validation compares raster bytes.
Use trusted local inputs. Checksums detect drift and do not authenticate authors.

Inspect each 1080 × 1620 PNG scaled to 360 × 540. Read the text, check the
topic, step number and illustration, watch for clipping, and compare with PDF
selection order. Body text is 30 pt on an eight-inch page, about 19 pixels at
this width. Retain the text source for alternative formats.

Only after explicit per-edition distribution permission, run this local step.

```sh
python3 "$script" export "$source_file" "$root/working" "$root/share" --allow-distribution
```

This extracts the validated PDF and six PNGs alone. Inspect visible content
and PDF properties again. Keep inputs, metadata, prompts, paths and records
private. A catalog entry, review status or successful validation never grants
permission to publish. There is no upload command.
