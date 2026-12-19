import unittest

from murmuration.prng import SplitMix64


class SplitMix64Tests(unittest.TestCase):
    def test_known_sequence_seed_zero(self):
        rng = SplitMix64(0)
        self.assertEqual(
            [rng.next_u64() for _ in range(4)],
            [
                0xE220A8397B1DCDAF,
                0x6E789E6AA1B965F4,
                0x06C45D188009454F,
                0xF88BB8A8724C81EC,
            ],
        )

    def test_randbelow_in_range(self):
        rng = SplitMix64(123)
        values = [rng.randbelow(7) for _ in range(1000)]
        self.assertTrue(all(0 <= value < 7 for value in values))
        self.assertGreater(len(set(values)), 1)

    def test_shuffle_is_repeatable(self):
        a = list(range(20))
        b = list(range(20))
        SplitMix64(99).shuffle(a)
        SplitMix64(99).shuffle(b)
        self.assertEqual(a, b)
        self.assertNotEqual(a, list(range(20)))


if __name__ == "__main__":
    unittest.main()
