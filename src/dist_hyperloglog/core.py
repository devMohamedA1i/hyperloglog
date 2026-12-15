"""HyperLogLog cardinality estimation with merging and serialization."""

from __future__ import annotations

import hashlib
import math


def _hash64(item):
    digest = hashlib.sha256(str(item).encode()).digest()
    return int.from_bytes(digest[:8], "big")


class HyperLogLog:
    def __init__(self, precision=10):
        if not 4 <= int(precision) <= 16:
            raise ValueError("precision must be between 4 and 16")
        self.p = int(precision)
        self.m = 1 << self.p
        self.registers = bytearray(self.m)

    def add(self, item):
        value = _hash64(item)
        index = value >> (64 - self.p)
        remainder = (value << self.p) & ((1 << 64) - 1)
        rho = 1
        mask = 1 << 63
        while remainder & mask == 0 and rho <= 64:
            rho += 1
            mask >>= 1
        if rho > self.registers[index]:
            self.registers[index] = rho

    def estimate(self):
        m = self.m
        alpha = {16: 0.673, 32: 0.697, 64: 0.709}.get(m, 0.7213 / (1 + 1.079 / m))
        harmonic = sum(2.0**-r for r in self.registers)
        raw = alpha * m * m / harmonic
        zeros = sum(1 for r in self.registers if r == 0)
        if raw <= 2.5 * m and zeros:
            return round(m * math.log(m / zeros), 6)
        return round(raw, 6)

    def merge(self, other):
        if self.p != other.p:
            raise ValueError("cannot merge sketches with different precision")
        for i, reg in enumerate(other.registers):
            if reg > self.registers[i]:
                self.registers[i] = reg
        return self

    def to_bytes(self):
        return bytes([self.p]) + bytes(self.registers)

    @classmethod
    def from_bytes(cls, raw):
        data = bytes(raw)
        sketch = cls(precision=data[0])
        sketch.registers = bytearray(data[1:])
        if len(sketch.registers) != sketch.m:
            raise ValueError("corrupt sketch payload")
        return sketch
