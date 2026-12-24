import unittest
from collision_model import Side, Proposal, propose

class RecoveryModelTest(unittest.TestCase):
    def test_safety_gate(self):
        for side in Side:
            for n in range(5):
                self.assertEqual(propose(side, n, False), Proposal(0, 0, 0, True))

    def test_repeated_collisions_increase_clearance(self):
        for side in Side:
            values = [propose(side, n, True) for n in range(3)]
            self.assertEqual([x.clearance for x in values], [1, 2, 3])
            self.assertEqual([x.turn for x in values], [1, 2, 3])
            self.assertEqual(values[0].direction, -values[1].direction)

    def test_opposite_sides(self):
        self.assertEqual(propose(Side.LEFT, 0, True).direction,
                         -propose(Side.RIGHT, 0, True).direction)

    def test_bounded_retries(self):
        for side in Side:
            self.assertEqual(propose(side, 3, True), Proposal(0, 0, 0, True))

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            propose(Side.BOTH, -1, True)

if __name__ == "__main__":
    unittest.main()
