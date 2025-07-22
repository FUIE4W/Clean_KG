def escape_markdown(text: str) -> str:
    escape_chars = r"_*[]()~`>#+-=|{}.!"
    return "".join(f"\\{c}" if c in escape_chars else c for c in text)


def get_diff(old_obj, new_data, fields):
    diff = {}
    for f in fields:
        old = getattr(old_obj, f)
        new = new_data.get(f, old)
        if old != new:
            diff[f] = {"old": old, "new": new}
        return diff
