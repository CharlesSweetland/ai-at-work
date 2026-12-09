Here are the function and its tests. You confirmed the spec, and the code follows it as written.

===DELIVERABLE===
**`dedupe.py`**

```python
"""Remove duplicate customers from a DataFrame, matching on email."""

import logging

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def dedupe_customers(
    df: pd.DataFrame,
    email_col: str = "email",
    updated_col: str = "updated_at",
) -> tuple[pd.DataFrame, int]:
    """Keep one row per customer email: the most recently updated one.

    Emails are matched after lowercasing and stripping surrounding spaces.
    Rows with a missing, empty or whitespace-only email are kept untouched.
    A missing updated_at ranks as oldest. On an exact tie, the row that
    appears first in the input wins.

    Returns (cleaned_df, n_removed). The input DataFrame is not modified;
    surviving rows keep their original order, index labels and values
    (including the original, un-normalised email text).

    Raises KeyError if a column is missing, ValueError if updated_at
    contains values that cannot be parsed as dates.
    """
    for col in (email_col, updated_col):
        if col not in df.columns:
            raise KeyError(f"Column {col!r} not found in DataFrame")

    n_before = len(df)

    # Matching key: lowercased, stripped email. Missing stays <NA>.
    key = df[email_col].astype("string").str.strip().str.lower()
    has_email = (key.fillna("") != "").to_numpy(dtype=bool)

    # Ranking timestamp: convert if needed, fail loudly on unparseable values.
    updated = df[updated_col]
    if not pd.api.types.is_datetime64_any_dtype(updated):
        try:
            updated = pd.to_datetime(updated, errors="raise")
        except (ValueError, TypeError) as exc:
            raise ValueError(
                f"Column {updated_col!r} contains values that cannot be "
                f"parsed as dates"
            ) from exc

    # Work on a small frame of positions so the original is never touched.
    work = pd.DataFrame(
        {
            "key": key.array,
            "ts": updated.array,
            "pos": np.arange(n_before),
        }
    )[has_email]

    # Newest first within each email; NaT last; ties broken by original position.
    work = work.sort_values(
        ["key", "ts", "pos"],
        ascending=[True, False, True],
        na_position="last",
    )
    winner_pos = work.drop_duplicates("key", keep="first")["pos"].to_numpy()

    keep = ~has_email          # rows without an email are always kept
    keep[winner_pos] = True
    result = df.take(np.flatnonzero(keep))  # original order and index labels

    n_removed = n_before - len(result)
    logger.info(
        "Removed %s duplicate rows (%s → %s)",
        f"{n_removed:,}", f"{n_before:,}", f"{len(result):,}",
    )
    return result, n_removed
```

**`test_dedupe.py`**

```python
import logging

import numpy as np
import pandas as pd
import pytest

from dedupe import dedupe_customers


def frame(emails, dates, index=None, **extra):
    return pd.DataFrame(
        {"email": emails, "updated_at": pd.to_datetime(dates), **extra},
        index=index,
    )


def test_case_and_whitespace_variants_match_and_newest_wins():
    df = frame(
        [" Jane@X.com", "jane@x.com ", "JANE@X.COM"],
        ["2024-01-01", "2024-03-01", "2024-02-01"],
    )
    result, n_removed = dedupe_customers(df)
    assert n_removed == 2
    assert list(result.index) == [1]
    assert result.loc[1, "email"] == "jane@x.com "  # original text kept


def test_blank_emails_are_all_kept():
    df = frame(
        [None, "", "   ", np.nan, "a@x.com"],
        ["2024-01-01"] * 5,
    )
    result, n_removed = dedupe_customers(df)
    assert n_removed == 0
    assert len(result) == 5


def test_missing_updated_at_ranks_oldest():
    df = frame(
        ["a@x.com", "a@x.com", "solo@x.com"],
        [None, "2020-01-01", None],
    )
    result, n_removed = dedupe_customers(df)
    assert n_removed == 1
    assert list(result.index) == [1, 2]  # solo row with NaT survives


def test_tie_keeps_first_row_and_index_labels():
    df = frame(
        ["a@x.com", "A@x.com"],
        ["2024-01-01", "2024-01-01"],
        index=[10, 20],
    )
    result, _ = dedupe_customers(df)
    assert list(result.index) == [10]


def test_string_dates_are_converted():
    df = pd.DataFrame(
        {"email": ["a@x.com", "a@x.com"],
         "updated_at": ["2024-01-01", "2024-06-01"]}
    )
    result, n_removed = dedupe_customers(df)
    assert n_removed == 1
    assert list(result.index) == [1]


def test_unparseable_date_raises():
    df = pd.DataFrame(
        {"email": ["a@x.com", "b@x.com"],
         "updated_at": ["2024-01-01", "not a date"]}
    )
    with pytest.raises(ValueError, match="updated_at"):
        dedupe_customers(df)


def test_input_is_not_modified():
    df = frame([" A@x.com", "a@x.com"], ["2024-01-01", "2024-02-01"])
    before = df.copy(deep=True)
    dedupe_customers(df)
    pd.testing.assert_frame_equal(df, before)


def test_original_order_preserved_and_count_correct():
    df = frame(
        ["b@x.com", "a@x.com", "b@x.com", "c@x.com", "a@x.com"],
        ["2024-01-01", "2024-05-01", "2024-03-01", "2024-01-01", "2024-02-01"],
        name=["b-old", "a-new", "b-new", "c", "a-old"],
    )
    result, n_removed = dedupe_customers(df)
    assert n_removed == 2
    assert list(result["name"]) == ["a-new", "b-new", "c"]


def test_count_is_logged(caplog):
    caplog.set_level(logging.INFO)
    df = frame(["a@x.com", "a@x.com"], ["2024-01-01", "2024-02-01"])
    dedupe_customers(df)
    assert "Removed 1 duplicate rows (2 → 1)" in caplog.text


def test_custom_column_names():
    df = pd.DataFrame(
        {"mail": ["a@x.com", "A@X.COM"],
         "modified": pd.to_datetime(["2024-02-01", "2024-01-01"])}
    )
    result, n_removed = dedupe_customers(df, email_col="mail", updated_col="modified")
    assert n_removed == 1
    assert list(result.index) == [0]


def test_missing_column_raises():
    with pytest.raises(KeyError):
        dedupe_customers(pd.DataFrame({"email": ["a@x.com"]}))
```
===END===

I haven't run these tests; run `pytest test_dedupe.py` to check them.

Three choices you may want to look at:

- **`updated_at` in the result.** The converted dates are only used to decide which row wins. The output keeps your original `updated_at` values unchanged, so a text column stays text. If you'd rather get real dates back, it's a one-line change.
- **Date strings in different formats.** In pandas 2, a text column that mixes formats (say `2024-01-01` and `01/02/2024`) raises the "can't be parsed" error. That follows the rule to fail loudly. If your data really does mix formats, passing `format="mixed"` to `pd.to_datetime` would accept it.
- **Speed.** At 2 million rows the slowest step is sorting the cleaned emails, which should take a few seconds. Memory stays low because the function only builds a small working table of three columns and then picks the surviving rows from your DataFrame.
