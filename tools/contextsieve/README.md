# ContextSieve

A local, dependency-free log compactor for coding agents and human debugging. Collapse consecutive repeated lines and retain warning/error lines preferentially under a character budget. No API, account or network access. Python 3.10+.

```sh
python tools/contextsieve/contextsieve.py build.log --max-chars 4000
python tools/contextsieve/contextsieve.py < build.log
```

Output preserves the original order of retained lines and indicates omissions. A character budget is not a token count. This is not a secret scrubber: review output before sending logs to an external model. It reads the input into memory and is intended for ordinary text logs rather than huge streaming files. Always consult full logs before making a diagnosis.

## Tests

```sh
cd tools/contextsieve
python -m unittest -v
```
