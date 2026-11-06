"""Descriptive sequence diversity; never a scientific gate or binder label."""


def distance(left, right):
    if len(left) == len(right):
        return sum(a != b for a, b in zip(left, right))
    previous = list(range(len(right) + 1))
    for row, a in enumerate(left, 1):
        current = [row]
        for column, b in enumerate(right, 1):
            current.append(min(current[-1] + 1, previous[column] + 1,
                               previous[column - 1] + (a != b)))
        previous = current
    return previous[-1]


def effective_sequences(sequences):
    sequences = sorted(set(sequences))
    if not sequences:
        return 0.0
    squared = sum(max(0., 1. - distance(a, b) / max(len(a), len(b))) ** 2
                  for a in sequences for b in sequences)
    return round(len(sequences) ** 2 / squared, 3)
