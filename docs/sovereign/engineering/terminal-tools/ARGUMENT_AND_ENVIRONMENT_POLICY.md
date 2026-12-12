# Argument and Environment Policy

- `shell=False` direct `argv[]` only; shell metacharacters (`&&`, `||`, `;`, `|`, `>`, `<`, `$()`, backticks, `%VAR%`, `${VAR}`) are rejected.
- Environment starts empty with only allowlisted keys (`PATH`, `LANG`, `LC_ALL`, `PYTHONUTF8`, `CI`, `NO_COLOR`, `TERM`, `TMPDIR`, `HOME`, `USERPROFILE` pointing to sandbox temp).
