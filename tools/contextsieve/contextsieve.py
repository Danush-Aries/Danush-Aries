"""ContextSieve: compact text logs locally, with explicit omission counts."""
import argparse
import re
import sys

IMPORTANT = re.compile(r"\b(error|failed|failure|exception|traceback|fatal|warning|warn|panic)\b", re.I)

def compact(text, max_chars=6000):
    if max_chars < 128:
        raise ValueError("max_chars must be at least 128")
    lines = text.splitlines()
    if not lines:
        return ""
    groups = []
    for line in lines:
        if groups and groups[-1][0] == line:
            groups[-1][1] += 1
        else:
            groups.append([line, 1])
    rendered = [line + (f" [repeated {count}x]" if count > 1 else "") for line, count in groups]
    body = "\n".join(rendered)
    if len(body) <= max_chars:
        return body
    # Reserve only what the omission notice needs so minimum budgets (128-131) keep content.
    max_notice = f"[ContextSieve: {len(lines)} original lines omitted; review full log for details]"
    reserve = min(len(max_notice) + 1, max_chars - 24)
    budget = max_chars - reserve
    priority = list(dict.fromkeys([i for i, (line, _) in enumerate(groups) if IMPORTANT.search(line)] + [0, len(groups)-1] + list(range(len(groups)-1,-1,-1))))
    chosen = {}
    remaining = budget
    for i in priority:
        if remaining <= 1:
            break
        line = rendered[i]
        sep = 1 if chosen else 0
        if len(line) + sep <= remaining:
            chosen[i] = line
            remaining -= len(line) + sep
        elif remaining >= 24 and not chosen:
            chosen[i] = line[:remaining-12] + " [truncated]"
            remaining -= len(chosen[i])
    omitted = sum(count for i, (_, count) in enumerate(groups) if i not in chosen)
    notice = f"[ContextSieve: {omitted} original lines omitted; review full log for details]"
    return "\n".join([notice] + [chosen[i] for i in sorted(chosen)])[:max_chars]

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", help="UTF-8 log file; otherwise read stdin")
    parser.add_argument("--max-chars", type=int, default=6000)
    args = parser.parse_args(argv)
    if args.max_chars < 128:
        parser.error("--max-chars must be at least 128")
    try:
        if args.file:
            with open(args.file, encoding="utf-8", errors="replace") as handle:
                text = handle.read()
        else:
            text = sys.stdin.read()
        print(compact(text, args.max_chars))
    except OSError as exc:
        parser.error(str(exc))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
