"""Allocate integer classroom supplies by strict priority and fair shares."""

from collections import defaultdict


def count(value, field, minimum=0):
    if type(value) is not int or not minimum <= value <= 1_000_000_000:
        raise ValueError(f"{field} must be an integer from {minimum} to 1000000000")
    return value


def name(value, field):
    if not isinstance(value, str) or not value.strip() or len(value) > 60:
        raise ValueError(f"{field} must be a nonempty string of at most 60 characters")
    return value


def shares(demands, available):
    """Allocate by full equal rounds, then break the final tie in input order."""
    if available >= sum(demands):
        return list(demands)
    lower, upper = 0, max(demands)
    while lower < upper:
        middle = (lower + upper + 1) // 2
        if sum(min(need, middle) for need in demands) <= available:
            lower = middle
        else:
            upper = middle - 1
    amounts = [min(need, lower) for need in demands]
    extra = available - sum(amounts)
    for index, need in enumerate(demands):
        if extra and amounts[index] < need:
            amounts[index] += 1
            extra -= 1
    return amounts


def analyze(data):
    stock = data.get("stock")
    requests = data.get("desks")
    if not isinstance(stock, dict) or not isinstance(requests, list) or not 1 <= len(requests) <= 1000:
        raise ValueError("provide stock and from 1 to 1000 desk records")
    available = {name(item, "item"): count(quantity, "stock") for item, quantity in stock.items()}
    queues = defaultdict(lambda: defaultdict(list))
    desks = []
    desk_names = set()
    for request in requests:
        if not isinstance(request, dict):
            raise ValueError("each desk record must be an object")
        desk = name(request.get("desk"), "desk")
        needs = request.get("needs")
        if desk in desk_names or not isinstance(needs, dict):
            raise ValueError("each desk needs a unique name and a needs object")
        desk_names.add(desk)
        rank = count(request.get("priority"), "priority", 1)
        lines = []
        for supply, demand in needs.items():
            name(supply, "supply")
            line = {"item": supply, "requested": count(demand, "requested quantity"), "delivered": 0}
            lines.append(line)
            queues[supply][rank].append(line)
        desks.append({"desk": desk, "priority": rank, "supplies": lines})
    balances = {}
    for item in sorted(available.keys() | queues.keys()):
        initial = free = available.get(item, 0)
        unmet = 0
        for rank in sorted(queues[item], reverse=True):
            lines = queues[item][rank]
            amounts = shares([line["requested"] for line in lines], free)
            free -= sum(amounts)
            for line, supplied in zip(lines, amounts):
                line["delivered"] = supplied
                line["shortfall"] = line["requested"] - supplied
                unmet += line["shortfall"]
        balances[item] = {"stock": initial, "delivered": initial - free, "left": free, "unmet": unmet}
    return {"restock": {key: row["unmet"] for key, row in balances.items() if row["unmet"]},
            "desks": desks, "balances": balances}


def render(report):
    rows = [f'{"Desk":<13} {"Priority":>9} {"Supply":<14} {"Need":>7} {"Send":>7} {"Missing":>8}', "-" * 69]
    for desk in report["desks"]:
        for item in desk["supplies"]:
            rows.append(f'{desk["desk"]:<13} {desk["priority"]:>9} {item["item"]:<14} '
                        f'{item["requested"]:>7} {item["delivered"]:>7} {item["shortfall"]:>8}')
    rows.extend(("", "Stock recap"))
    for item, row in report["balances"].items():
        rows.append(f'{item:<14} {row["delivered"]} sent  |  {row["left"]} left  |  {row["unmet"]} missing')
    rows.append(f'Restock: {report["restock"]}')
    return "\n".join(rows)
