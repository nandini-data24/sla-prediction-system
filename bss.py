import math

def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(math.sqrt(n)) + 1):
        if n % i == 0:
            return False
    return True

def blum_blum_shub(p, q, seed, num_bits):
    if p % 4 != 3 or q % 4 != 3:
        raise ValueError("Both p and q must be prime and congruent to 3 mod 4")
    if not (is_prime(p) and is_prime(q)):
        raise ValueError("p and q must be prime numbers")

    n = p * q
    x = (seed * seed) % n

    print("=== Blum Blum Shub Pseudorandom Bit Generator ===")
    print(f"p = {p}, q = {q}")
    print(f"n = p * q = {n}")
    print(f"Seed s = {seed}")
    print(f"x0 = s^2 mod n = {x}\n")
    print(f"{'Step':<6}{'x_i = x_(i-1)^2 mod n':<28}{'Bit = x_i mod 2'}")
    print("-" * 60)

    bits = []
    for i in range(1, num_bits + 1):
        x = (x * x) % n
        bit = x % 2
        bits.append(str(bit))
        print(f"{i:<6}{x:<28}{bit}")

    bit_string = ''.join(bits)
    print("\nGenerated Random Bit Sequence:")
    print(bit_string)
    print(f"\nTotal bits generated: {len(bit_string)}")
    return bit_string


if __name__ == "__main__":
    p = 383      # prime, 383 mod 4 = 3
    q = 503      # prime, 503 mod 4 = 3
    seed = 7
    num_bits = 20

blum_blum_shub(p, q, seed, num_bits)
