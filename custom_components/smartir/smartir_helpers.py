"""Pure helper functions shared by the SmartIR platforms."""


def precision_round(number, precision):
    """Round a number to the given temperature precision."""
    if precision == 0.1:
        return round(float(number), 1)
    if precision == 0.5:
        return round(float(number) * 2) / 2
    if precision == 1:
        return round(float(number))
    if precision > 1:
        return round(float(number) / int(precision)) * int(precision)
    return None


def closest_match_index(value, entries):
    """Return the index of the entry closest to value in a sorted list."""
    prev_val = None
    for index, entry in enumerate(entries):
        if entry > (value or 0):
            if prev_val is None:
                return index
            diff_lo = value - prev_val
            diff_hi = entry - value
            if diff_lo < diff_hi:
                return index - 1
            return index
        prev_val = entry

    return len(entries) - 1


def closest_match_value(value, entries):
    """Return the entry numerically closest to value, or None."""
    if value is None or not len(entries):
        return None

    return min(entries, key=lambda entry: abs(float(entry) - value))
