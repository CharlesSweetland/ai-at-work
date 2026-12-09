The hard part here is deciding what counts as a duplicate, not writing the code. I've made some assumptions below. Tell me where they're wrong and I'll adjust.

**Assumptions**
- Python, with the customer list as a list of dicts (or rows from a CSV).
- Two records are the same customer if they share an email address, ignoring case and stray spaces.
- If a record has no email, it falls back to name + postcode.
- When duplicates clash, keep the most recently updated record and fill its gaps from the older ones.

```python
from datetime import datetime


def _norm(value):
    """Lowercase, trim and collapse internal whitespace; None for empty values."""
    if value is None:
        return None
    s = " ".join(str(value).split()).lower()
    return s or None


def _match_key(customer):
    email = _norm(customer.get("email"))
    if email:
        return ("email", email)
    name = _norm(customer.get("name"))
    postcode = _norm(customer.get("postcode"))
    if postcode:
        postcode = postcode.replace(" ", "")
    if name and postcode:
        return ("name_postcode", name, postcode)
    return None  # not enough to match on, so keep it as-is


def _updated(customer):
    value = customer.get("updated_at")
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return datetime.min


def dedupe_customers(customers):
    """
    Return (deduped_list, merge_log).

    deduped_list: one record per customer. The newest record wins and its
                  empty fields are filled from older duplicates.
    merge_log:    one entry per merged group, so you can review what was combined.
    """
    groups = {}
    unmatched = []

    for c in customers:
        key = _match_key(c)
        if key is None:
            unmatched.append(c)
        else:
            groups.setdefault(key, []).append(c)

    deduped, merge_log = [], []
    for key, records in groups.items():
        records = sorted(records, key=_updated, reverse=True)
        merged = dict(records[0])
        for older in records[1:]:
            for field, value in older.items():
                if merged.get(field) in (None, "") and value not in (None, ""):
                    merged[field] = value
        deduped.append(merged)
        if len(records) > 1:
            merge_log.append({"key": key, "count": len(records), "records": records})

    return deduped + unmatched, merge_log
```

Usage:

```python
clean, log = dedupe_customers(customers)
print(f"{len(customers)} -> {len(clean)} customers, {len(log)} groups merged")
```

It returns a merge log instead of silently dropping rows, so you can check the merges before overwriting anything.

**Questions that would change the code**
1. Where does the list live: a CSV/Excel file, a database table, a CRM? If it's a pandas DataFrame or SQL, I'd write it that way instead.
2. What's the most reliable identifier you have: email, phone, a customer ID, company name?
3. Should near-matches count ("Jon Smith" vs "John Smith", "Ltd" vs "Limited")? That needs fuzzy matching and a human review step.
4. When two records disagree (different phone numbers, say), is "newest wins" right, or do you need to keep both?
5. Do other tables (orders, invoices) point at these customer IDs? If so, merging means re-pointing those references too, not just deleting rows.
