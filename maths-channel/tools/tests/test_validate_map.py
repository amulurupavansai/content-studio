import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from validate_map import validate_map

HEAD = "id,class,strand,concept,ncert_book,ncert_chapter,depends_on,usual_mistake,story_problem,status"


def row(id, cls, deps="", story="Anu shares laddoos", status="planned"):
    strand = id.split("-")[1]
    return f"{id},{cls},{strand},counting,Joyful Mathematics,1,{deps},skips a number,{story},{status}"


def write(tmp_path, rows):
    p = tmp_path / "map.csv"
    p.write_text("\n".join([HEAD] + rows) + "\n", encoding="utf-8")
    return str(p)


def test_clean_map_has_no_errors(tmp_path):
    p = write(tmp_path, [row("c1-number-01", 1), row("c1-number-02", 1, "c1-number-01"), row("c2-number-01", 2, "c1-number-01;c1-number-02")])
    assert validate_map(p) == []


def test_duplicate_id_is_reported(tmp_path):
    errs = validate_map(write(tmp_path, [row("c1-number-01", 1), row("c1-number-01", 1)]))
    assert any("duplicate id c1-number-01" in e for e in errs)


def test_unknown_dependency_is_reported(tmp_path):
    errs = validate_map(write(tmp_path, [row("c1-number-02", 1, "c1-number-99")]))
    assert any("c1-number-02 depends on unknown c1-number-99" in e for e in errs)


def test_dependency_on_later_class_is_reported(tmp_path):
    errs = validate_map(write(tmp_path, [row("c1-number-02", 1, "c2-number-01"), row("c2-number-01", 2)]))
    assert any("c1-number-02 depends on later class c2-number-01" in e for e in errs)


def test_cycle_is_reported(tmp_path):
    errs = validate_map(write(tmp_path, [row("c1-number-01", 1, "c1-number-02"), row("c1-number-02", 1, "c1-number-01")]))
    assert any("cycle" in e for e in errs)


def test_empty_required_field_is_reported(tmp_path):
    errs = validate_map(write(tmp_path, [row("c1-number-01", 1, story="")]))
    assert any("c1-number-01 has empty story_problem" in e for e in errs)


def test_bad_status_is_reported(tmp_path):
    errs = validate_map(write(tmp_path, [row("c1-number-01", 1, status="done")]))
    assert any("c1-number-01 has unknown status done" in e for e in errs)


def test_dependency_on_a_later_row_of_the_same_class_is_reported(tmp_path):
    errs = validate_map(write(tmp_path, [row("c1-number-01", 1, "c1-number-02"), row("c1-number-02", 1)]))
    assert "c1-number-01 depends on c1-number-02, which comes later in the file" in errs


def test_id_that_disagrees_with_its_class_is_reported(tmp_path):
    errs = validate_map(write(tmp_path, [row("c5-number-01", 1)]))
    assert "c5-number-01 does not match its class 1" in errs


def test_id_that_disagrees_with_its_strand_is_reported(tmp_path):
    line = row("c1-number-01", 1).replace(",number,", ",geometry,")
    assert "c1-number-01 does not match its strand geometry" in validate_map(write(tmp_path, [line]))
