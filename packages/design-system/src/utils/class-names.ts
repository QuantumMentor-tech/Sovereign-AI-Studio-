/**
 * Tiny internal class-name joiner.
 * Accepts strings, undefined, null, false — returns one joined string.
 * Not exported publicly.
 */
export function cn(
  ...classes: Array<string | undefined | null | false>
): string {
  return classes.filter(Boolean).join(' ');
}
