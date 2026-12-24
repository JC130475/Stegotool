import hashlib

import numpy as np


def to_8bit(char_int):
    return format(char_int, '08b')


def text_to_bits(message):
    binary_message = "".join(to_8bit(ord(char)) for char in message)
    return [int(bit) for bit in binary_message]


def get_pixel_order(width, height, seed):
    seed_value = int.from_bytes(
        hashlib.sha256(seed.encode("utf-8")).digest(),
        "big",
    )
    coordinates = np.indices((width, height)).reshape(2, -1).T
    shuffled = np.random.default_rng(seed_value).permutation(coordinates)
    return [tuple(map(int, coordinate)) for coordinate in shuffled]
