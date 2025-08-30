import json
import itertools

# Parse JSON into list of (x, y) shares
def parse_shares(data):
    shares = []
    for key, val in data.items():
        if key == "keys":
            continue
        x = int(key)
        base = int(val["base"])
        y = int(val["value"], base)  # convert from given base → decimal
        shares.append((x, y))
    return shares


# Compute modular inverse using Extended Euclidean algorithm
# But if modulus is not given, we do exact integer arithmetic (assuming divisibility holds)
def inverse(a, m=None):
    if m:
        # Modular inverse needed in a finite field
        def egcd(a, b):
            if a == 0:
                return (b, 0, 1)
            g, y, x = egcd(b % a, a)
            return (g, x - (b // a) * y, y)
        g, x, y = egcd(a, m)
        if g != 1:
            raise Exception('No modular inverse')
        return x % m
    else:
        # Exact integer division scenario
        return 1 / a  # careful: will be used only in exact cases


# Lagrange interpolation at x=0 (integer arithmetic)
def lagrange_interpolation_zero(points):
    total_num = 0
    total_den = 1

    for i in range(len(points)):
        xi, yi = points[i]

        # Start numerator and denominator for the term
        num = yi
        den = 1

        for j in range(len(points)):
            if i == j:
                continue
            xj, _ = points[j]
            num *= -xj
            den *= (xi - xj)

        # Combine into total: total += num/den
        total_num = total_num * den + num * total_den
        total_den = total_den * den

    # Reduce to int (assuming exact division)
    if total_num % total_den != 0:
        raise Exception("Interpolation did not result in integer")
    return total_num // total_den


# Majority voting version (to handle bad shares)
def recover_secret_and_check(shares, k):
    secrets = {}
    subset_map = {}

    for subset in itertools.combinations(shares, k):
        try:
            secret = lagrange_interpolation_zero(list(subset))
        except:
            continue  # skip invalid subsets
        secrets[secret] = secrets.get(secret, 0) + 1
        subset_map.setdefault(secret, []).append(subset)

    # Choose the most common secret
    best_secret = max(secrets, key=secrets.get)

    # Find good shares in correct subsets
    good_indices = {x for subset in subset_map[best_secret] for (x, _) in subset}
    bad_shares = [x for (x, _) in shares if x not in good_indices]

    return best_secret, bad_shares


if __name__ == "__main__":
    with open("C:/Users/Gopika shree/Desktop/testcase.json", "r") as f:
        data = json.load(f)

    k = data["keys"]["k"]
    shares = parse_shares(data)

    print("Decoded Shares:", shares)
    secret, bad = recover_secret_and_check(shares, k)

    print("\nSecret (f(0)) =", secret)
    if bad:
        print("Corrupted shares detected:", bad)
    else:
        print("All shares are valid")
