"""SAP billing integration. Slide 31. Needs credentials from IT (requested week 2)."""


def queue_for_billing(flags, path):
    # Writes the batch file SAP would pick up, once IT gives us access.
    with open(path, "w", encoding="utf-8") as f:
        for m, r in flags:
            f.write(f"{m}|{r}|PENDING\n")
