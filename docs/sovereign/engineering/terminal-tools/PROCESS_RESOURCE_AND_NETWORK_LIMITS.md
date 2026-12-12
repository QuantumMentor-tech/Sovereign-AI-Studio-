# Process, Resource, and Network Limits

- Network policy: `disabled` in Step 53.
- Hard maximums: CPU `600s`, wall `600s`, memory `2 GiB`, processes `64`, open files `256`, output `10 MiB`, disk growth `250 MiB`.
- `stdin` is closed (`DEVNULL`) so interactive prompts cannot hang.
