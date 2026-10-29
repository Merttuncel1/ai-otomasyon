from pathlib import Path

from smartsort.ai import parse_answer
from smartsort.cli import main
from smartsort.i18n import resolve_lang, t
from smartsort.organizer import apply_moves, plan_moves, undo_moves


def make_files(root: Path, names: list[str]) -> None:
    for name in names:
        (root / name).write_text("x", encoding="utf-8")


def test_rules_put_files_in_the_right_category(tmp_path):
    make_files(tmp_path, ["photo.JPG", "cv.pdf", "data.csv", "main.py", "mystery.xyz"])
    result = {m.source.name: m.category for m in plan_moves(tmp_path)}
    assert result == {
        "photo.JPG": "Images",
        "cv.pdf": "Documents",
        "data.csv": "Spreadsheets",
        "main.py": "Code",
        "mystery.xyz": "Other",
    }


def test_hidden_files_and_folders_are_ignored(tmp_path):
    make_files(tmp_path, [".secret", "a.txt"])
    (tmp_path / "subfolder").mkdir()
    assert [m.source.name for m in plan_moves(tmp_path)] == ["a.txt"]


def test_ai_classifier_only_used_for_unknown_files(tmp_path):
    make_files(tmp_path, ["notes.xyz", "photo.png"])
    calls = []

    def fake_ai(path, categories):
        calls.append(path.name)
        return "Documents"

    result = {m.source.name: m.category for m in plan_moves(tmp_path, fake_ai)}
    assert calls == ["notes.xyz"]
    assert result == {"notes.xyz": "Documents", "photo.png": "Images"}


def test_ai_failure_falls_back_to_other(tmp_path):
    make_files(tmp_path, ["notes.xyz"])
    moves = plan_moves(tmp_path, lambda path, categories: None)
    assert moves[0].category == "Other"


def test_parse_answer_rejects_invented_categories():
    categories = ["Images", "Documents", "Other"]
    assert parse_answer(" documents. ", categories) == "Documents"
    assert parse_answer("Memes", categories) is None


def test_apply_then_undo_restores_everything(tmp_path):
    make_files(tmp_path, ["a.pdf", "b.png"])
    apply_moves(tmp_path, plan_moves(tmp_path))
    assert (tmp_path / "Documents" / "a.pdf").exists()
    assert not (tmp_path / "a.pdf").exists()

    restored, skipped = undo_moves(tmp_path)
    assert (restored, skipped) == (2, [])
    assert (tmp_path / "a.pdf").exists() and (tmp_path / "b.png").exists()
    assert not (tmp_path / "Documents").exists()


def test_existing_file_is_never_overwritten(tmp_path):
    (tmp_path / "Documents").mkdir()
    (tmp_path / "Documents" / "a.pdf").write_text("old", encoding="utf-8")
    make_files(tmp_path, ["a.pdf"])
    apply_moves(tmp_path, plan_moves(tmp_path))
    assert (tmp_path / "Documents" / "a.pdf").read_text(encoding="utf-8") == "old"
    assert (tmp_path / "Documents" / "a_1.pdf").exists()


def test_undo_without_log_reports_nothing(tmp_path):
    assert undo_moves(tmp_path)[0] == -1


def test_both_languages_cover_every_message_key():
    from smartsort.i18n import MESSAGES

    assert MESSAGES["en"].keys() == MESSAGES["tr"].keys()


def test_language_resolution(monkeypatch):
    monkeypatch.delenv("SMARTSORT_LANG", raising=False)
    assert resolve_lang(None) == "en"
    assert resolve_lang("tr") == "tr"
    monkeypatch.setenv("SMARTSORT_LANG", "tr")
    assert resolve_lang(None) == "tr"
    assert "dosya" in t("applied", "tr", count=2, folder="x")


def test_cli_dry_run_moves_nothing_and_apply_moves(tmp_path, capsys):
    make_files(tmp_path, ["a.pdf"])
    assert main(["--lang", "tr", "organize", str(tmp_path)]) == 0
    assert (tmp_path / "a.pdf").exists()
    assert "Hiçbir şey taşınmadı" in capsys.readouterr().out

    assert main(["organize", str(tmp_path), "--apply"]) == 0
    assert (tmp_path / "Documents" / "a.pdf").exists()


def test_cli_rejects_missing_folder(tmp_path):
    assert main(["organize", str(tmp_path / "nope")]) == 1
