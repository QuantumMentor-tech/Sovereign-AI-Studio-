# Benchmark Suite Contract

## Static Suites
| Suite | Warm-up Runs | Measured Runs | Max New Tokens / Run | Max Total Duration |
|---|---:|---:|---:|---:|
| `quick` | 1 | 1 | 32 | 3 minutes (180 s) |
| `standard` | 1 | 3 | 64 | 10 minutes (600 s) |
| `extended` | 2 | 5 | 128 | 20 minutes (1200 s) |

## Fixed Local Prompts
1. `short_completion`: `"Continue this sequence with the next four integers: 2, 4, 6, 8,"`
2. `structured_output`: `"Return a JSON object with the keys status and value. Set status to ready and value to 1."`
3. `repetition_stability`: `"Write exactly ten short words describing a quiet library."`
