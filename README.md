# dirstat

A small, **zero-dependency** command-line tool that summarises a directory —
how many files, how much space and how many lines of code, broken down by file
extension, plus the largest files. Handy for sizing up an unfamiliar repo.

## Install

```bash
pip install .
# or run without installing:
python -m dirstat .
```

## Usage

```bash
dirstat                     # scan the current directory
dirstat path/to/project     # scan a specific directory
dirstat . --top 10          # show the 10 largest files
dirstat . --no-lines        # skip line counting (faster)
dirstat . --ignore data --ignore .cache   # ignore extra directories
dirstat . --json            # machine-readable output
```

Example:

```
my-project  —  128 files, 2.4MB, 14,732 lines

ext           files        size       lines
-------------------------------------------
.py              74       512KB       9,210
.md              12        88KB       1,040
.json             8       1.6MB       3,900
...

largest files:
     1.5MB  my-project/data/sample.json
```

Common build/vendor directories (`.git`, `node_modules`, `__pycache__`,
`.venv`, `dist`, `build`, …) are ignored by default; add more with `--ignore`.

## Why it's built this way

- **No dependencies** — just the Python standard library (`pathlib`,
  `argparse`), so it runs anywhere with Python 3.10+.
- **Library + CLI split** — `dirstat/core.py` does the scanning and returns
  plain dataclasses; `dirstat/cli.py` only handles argument parsing and
  formatting. That makes the core easy to test and reuse.

## Tests

```bash
pytest -q
```

`tests/` cover the scan aggregation, ignore rules, largest-file ordering, the
byte formatter and both CLI output modes. CI runs them on every push.

## License

MIT — see [LICENSE](LICENSE).
