"""What the page cannot draw, said on the card instead of left out."""


def row_side_note(row):
    """What the page cannot draw, said on the card instead of left out."""
    target = row["target"].lower()
    notes = []
    if "haptic" in target:
        notes.append("The haptic on this row cannot be drawn: it fires on the device, not on the page.")
    if "sound" in target:
        notes.append("The sound on this row cannot be drawn: it plays on the device, not on the page.")
    if row["cost"] == "C":
        notes.append("Cost tier C: this one needs a device profile before it ships.")
    return " ".join(notes)
