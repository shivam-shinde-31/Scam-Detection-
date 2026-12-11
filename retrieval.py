"""Tiny keyword search over knowledge.txt (no extra libraries needed)."""
import re

STOP = set("""a an the is are was were be been i me my we you your it its this that these those of to in on at for from by with and or but if as so do does did not no
what how when where which who whom should would could can will about have has had am any some there then than too very just also into out up down over under again""".split())


def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w) > 1]


def load_blocks(path):
    raw = open(path, encoding="utf-8").read()
    blocks = [b.strip() for b in re.split(r"\n\s*\n", raw) if b.strip()]
    # attach section headings such as "6. QUICK ANSWERS" to the block that follows
    merged, pending = [], ""
    for b in blocks:
        if len(b) < 70 and "\n" not in b and not b.startswith("Q:"):
            pending += b + "\n"
        else:
            merged.append(pending + b)
            pending = ""
    return merged


def top_blocks(question, blocks, k=5):
    qw = set(words(question))
    scored = []
    for i, b in enumerate(blocks):
        bw = words(b)
        if not bw:
            continue
        overlap = sum(1 for w in bw if w in qw)
        lines = b.split("\n")
        q_lines = [l for l in lines if l.startswith("Q:")]
        first_line = q_lines[0] if q_lines else lines[0]
        bonus = 3 * len(qw & set(words(first_line)))  # question line / heading match counts more
        scored.append((overlap + bonus, -i, b))
    scored.sort(reverse=True)
    best = [b for s, _, b in scored[:k] if s > 0]
    return best
