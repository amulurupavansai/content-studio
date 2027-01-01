"""Check the curriculum map CSV. Usage: python validate_map.py <csv>"""
import csv
import sys

COLUMNS = ["id", "class", "strand", "concept", "ncert_book", "ncert_chapter",
           "depends_on", "usual_mistake", "story_problem", "status"]
STATUSES = {"planned", "scripted", "checked", "voiced", "rendered", "delivered"}


def validate_map(path: str) -> list[str]:
    errs: list[str] = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            return [f"columns must be exactly: {', '.join(COLUMNS)}"]
        rows = list(reader)

    cls: dict[str, int] = {}
    place: dict[str, int] = {}
    for n, r in enumerate(rows):
        rid = r["id"]
        if rid in cls:
            errs.append(f"duplicate id {rid}")
            continue
        try:
            cls[rid] = int(r["class"])
        except ValueError:
            errs.append(f"{rid} has a class that is not a number: {r['class']}")
            cls[rid] = 0
        place[rid] = n
        parts = rid.split("-")
        if len(parts) == 3 and parts[0] != f"c{r['class']}":
            errs.append(f"{rid} does not match its class {r['class']}")
        if len(parts) == 3 and parts[1] != r["strand"]:
            errs.append(f"{rid} does not match its strand {r['strand']}")
        for col in COLUMNS:
            if col != "depends_on" and not (r[col] or "").strip():
                errs.append(f"{rid} has empty {col}")
        if r["status"] and r["status"] not in STATUSES:
            errs.append(f"{rid} has unknown status {r['status']}")

    deps: dict[str, list[str]] = {}
    for r in rows:
        rid = r["id"]
        deps.setdefault(rid, [])
        for d in filter(None, (x.strip() for x in (r["depends_on"] or "").split(";"))):
            if d not in cls:
                errs.append(f"{rid} depends on unknown {d}")
            elif cls[d] > cls[rid]:
                errs.append(f"{rid} depends on later class {d}")
            else:
                if place[d] > place[rid]:
                    errs.append(f"{rid} depends on {d}, which comes later in the file")
                deps[rid].append(d)

    state: dict[str, int] = {}  # 1 = on the current path, 2 = finished

    def visit(n: str, path: list[str]) -> None:
        if state.get(n) == 2:
            return
        if state.get(n) == 1:
            loop = path[path.index(n):] + [n]
            errs.append("cycle: " + " -> ".join(loop))
            return
        state[n] = 1
        for d in deps.get(n, []):
            visit(d, path + [n])
        state[n] = 2

    for rid in deps:
        visit(rid, [])
    return errs


if __name__ == "__main__":
    problems = validate_map(sys.argv[1])
    for p in problems:
        print(p)
    sys.exit(1 if problems else 0)
