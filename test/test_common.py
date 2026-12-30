"""Regression tests for common file helpers."""

import pytest

from jimmy import common, intermediate_format as imf
from jimmy.common import get_unique_path
from jimmy.writer import FilesystemWriter, PathDeterminer


@pytest.mark.parametrize("filename", ["Note [2026].md", "[Draft].md", "Note.txt[old]", "Note.md"])
def test_get_unique_path_preserves_existing_numbered_files(tmp_path, filename):
    original = tmp_path / filename
    original.write_text("original", encoding="utf-8")
    first_duplicate = original.with_name(f"{original.stem}_0001{original.suffix}")
    first_duplicate.write_text("first duplicate", encoding="utf-8")

    new_path = get_unique_path(original, "second duplicate")

    assert new_path == original.with_name(f"{original.stem}_0002{original.suffix}")
    new_path.write_text("second duplicate", encoding="utf-8")
    assert original.read_text(encoding="utf-8") == "original"
    assert first_duplicate.read_text(encoding="utf-8") == "first duplicate"
    assert get_unique_path(original, "original") == original


def test_writer_preserves_three_notes_with_same_bracketed_title(tmp_path):
    notes = [
        imf.Note("Note [2026]", body=f"body {index}", original_id=str(index))
        for index in range(3)
    ]
    notebook = imf.Notebook("root", child_notes=notes, path=tmp_path)
    determiner = PathDeterminer(common.Config())
    determiner.determine_paths(notebook)
    stats = common.Stats()
    FilesystemWriter(determiner.note_id_map, stats).write_notebook(notebook)

    assert stats.notes == 3
    assert {path.name: path.read_text(encoding="utf-8") for path in tmp_path.glob("*.md")} == {
        "Note [2026].md": "body 0",
        "Note [2026]_0001.md": "body 1",
        "Note [2026]_0002.md": "body 2",
    }
