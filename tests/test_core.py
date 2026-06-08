from dirstat.core import scan, human_bytes


def _make_tree(root):
    (root / "a.py").write_text("x = 1\ny = 2\n")
    (root / "b.py").write_text("print(1)\n")
    (root / "readme.md").write_text("# hi\n")
    junk = root / "node_modules"
    junk.mkdir()
    (junk / "junk.js").write_text("ignored\n")
    return root


def test_scan_counts_by_extension(tmp_path):
    _make_tree(tmp_path)
    r = scan(tmp_path)
    assert r.by_ext[".py"].files == 2
    assert r.by_ext[".py"].lines == 3
    assert ".md" in r.by_ext
    assert r.total_files == 3  # node_modules is ignored


def test_ignored_dirs_are_skipped(tmp_path):
    _make_tree(tmp_path)
    r = scan(tmp_path)
    assert ".js" not in r.by_ext
    assert all("node_modules" not in str(p) for p, _ in r.largest)


def test_largest_is_sorted_desc(tmp_path):
    (tmp_path / "small.txt").write_text("a")
    (tmp_path / "big.txt").write_text("a" * 1000)
    r = scan(tmp_path, top=2)
    assert r.largest[0][0].name == "big.txt"


def test_no_lines_option(tmp_path):
    (tmp_path / "a.py").write_text("x = 1\n")
    r = scan(tmp_path, count_lines=False)
    assert r.total_lines == 0


def test_human_bytes():
    assert human_bytes(0) == "0B"
    assert human_bytes(512) == "512B"
    assert human_bytes(1024) == "1.0KB"
    assert human_bytes(1536) == "1.5KB"
    assert human_bytes(1024 * 1024) == "1.0MB"
