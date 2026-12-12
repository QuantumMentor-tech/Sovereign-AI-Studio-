# Symlink, Reparse Point, and Special File Policy

- Symbolic links (`S_ISLNK`) and Windows reparse points (`FILE_ATTRIBUTE_REPARSE_POINT` / junctions) are blocked on roots, parents, targets, and destinations.
- FIFOs, sockets, block devices, and character devices are rejected via `os.lstat`.
