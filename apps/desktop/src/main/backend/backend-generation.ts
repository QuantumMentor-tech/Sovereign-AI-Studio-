/**
 * Lifecycle generation tracker — Step 21.
 * Monotonic internal launch generation.
 * Never exposed through IPC, preload, or renderer.
 */

export type Generation = number;

const INITIAL_GENERATION: Generation = 0;

export class BackendGeneration {
  private _current: Generation = INITIAL_GENERATION;

  /** Increment and return the new generation. */
  next(): Generation {
    this._current += 1;
    return this._current;
  }

  /** Current generation value. */
  get current(): Generation {
    return this._current;
  }

  /**
   * Returns true when the provided generation matches the current generation.
   * Use this to reject stale callbacks.
   */
  isCurrent(gen: Generation): boolean {
    return gen === this._current;
  }

  /**
   * Invalidate — increments the generation so all pending callbacks become stale.
   * Used during disposal or restart.
   */
  invalidate(): void {
    this._current += 1;
  }

  /** Reset to initial for testing only. */
  _resetForTest(): void {
    this._current = INITIAL_GENERATION;
  }
}

/**
 * Create a generation guard function.
 * Captures the current generation and returns a check function.
 */
export function captureGeneration(gen: BackendGeneration): (callback: () => void) => void {
  const capturedGen = gen.current;
  return (callback: () => void) => {
    if (gen.isCurrent(capturedGen)) {
      callback();
    }
    // Stale generation — callback silently ignored
  };
}
