# Path Normalization and Confinement

- Relative paths only (`<= 1024` chars), no `..`, no drive/URL/UNC/ADS `:`, no NUL or control characters, NFC Unicode normalization, and Windows reserved-name rejection.
- Every parent component is checked against symlinks/reparse points and resolved via `Path.relative_to(root)`.
