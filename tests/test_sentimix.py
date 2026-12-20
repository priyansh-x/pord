import importlib.util
from pathlib import Path

from pord.importer import import_logs


FETCH = Path("examples/sentimix-hinglish/fetch.py")


def _fetch():
    spec = importlib.util.spec_from_file_location("sentimix_fetch", FETCH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_conll_parser_keeps_tokens_that_start_with_meta():
    fetch = _fetch()
    text = "\n".join(
        [
            "meta\t1\tneutral",
            "metal\tEng",
            "hai\tHin",
            "",
            "meta\t2\tpositive",
            "@\tO",
            "someone\tEng",
            "accha\tHin",
        ]
    )
    rows = fetch.parse_conll(text, labeled=True)
    assert [row["uid"] for row in rows] == ["1", "2"]
    assert rows[0]["text"] == "metal hai"
    assert rows[0]["language"] == "hinglish"
    assert rows[1]["text"] == "@user accha"
    assert rows[1]["sentiment"] == "positive"


def test_imported_language_is_kept_when_the_row_supplies_it(tmp_path):
    source = tmp_path / "logs.jsonl"
    source.write_text(
        '{"id": "t1", "text": "metal hai", "sentiment": "neutral", "language": "hinglish"}\n',
        encoding="utf-8",
    )
    traces, errors = import_logs(
        source,
        {
            "fields": {"id": "id", "input": "text", "output": "sentiment", "language": "language"},
            "defaults": {"language_method": "sentimix-token-tags"},
        },
    )
    assert errors == []
    assert traces[0]["language"] == "hinglish"
    assert traces[0]["language_method"] == "sentimix-token-tags"


def test_near_duplicate_in_train_is_dropped_and_test_is_kept():
    fetch = _fetch()
    rows = [
        {"id": "train-1", "text": "yeh movie bahut acchi thi yaar sach mein", "published_split": "train"},
        {"id": "test-1", "text": "yeh movie bahut acchi thi yaar sach mein", "published_split": "test"},
        {"id": "train-2", "text": "kal office mein meeting hai subah", "published_split": "train"},
    ]
    kept, dropped = fetch.drop_split_leaks(rows)
    assert [row["id"] for row in kept] == ["test-1", "train-2"]
    assert dropped[0]["id"] == "train-1"
