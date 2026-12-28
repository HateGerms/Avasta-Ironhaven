"""Prove delle impronte di gear.py. Nessuna chiamata di rete."""
import unittest

import gear


class TestImpronte(unittest.TestCase):
    def test_come_in_javascript(self):
        self.assertEqual(gear.hh("abc"), 96354)
        self.assertEqual(gear.hh("\U0001F600"), 0xD83D * 31 + 0xDE00)
        self.assertEqual(gear.hh(""), 0)

    def test_impronte_di_una_scheda(self):
        l = {"Vera": {"voci": ["a  b", "c"], "prima": "x"}}
        n, ordine, ordinate, prima = gear.impronte(l)["Vera"]
        self.assertEqual(n, 2)
        self.assertEqual(prima, gear.hh("x"))
        self.assertEqual(ordine, gear.hh(f"{gear.hh('a b')},{gear.hh('c')}"))


if __name__ == "__main__":
    unittest.main()
