def compare(a, b):
    left, right = a.split("."), b.split(".")
    return (left > right) - (left < right)


def newest(versions):
    return max(versions)
