# Integration contract — oci-image-reference-linter

- Component ID: 1588
- Entrypoint: `oci_image_reference_linter.py`
- Runtime: Python 3.9+
- Dependencies: Python standard library only
- Input: explicit local file or CLI argument
- Side effects: none; read-only analysis
- Output: JSON to stdout; diagnostics to stderr; non-zero exit on invalid input where applicable.
