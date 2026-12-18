# Classroom Desk Supply Balance

Balance synthetic desk supply needs against storage and report what can be delivered by priority.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

## Input and interpretation

Enter whole stock quantities, unique desk labels, and one priority and needs object per desk. Larger priority numbers are supplied first. Within a priority level, each item is distributed in equal rounds until a desk has enough or the supply runs out. A final incomplete round goes to eligible desks in input order.

The balance reports what remains and what is unmet for each supply. An item requested by a desk with no corresponding stock entry has zero starting stock. The JSON report preserves each desk's request, delivery, and shortfall.

## Report field `restock`

List only supplies with unmet demand and the quantities needed after priority allocation. JSON input supports UTF-8 with or without a byte order mark.
