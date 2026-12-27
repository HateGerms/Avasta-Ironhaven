import unittest

import mandato


class TestAtteseReali(unittest.TestCase):
    """Le attese vere devono restare leggibili dal giro: una riga staccata dalla sua tabella ferma mandato.raccogli."""

    def test_raccogli_legge_le_attese_del_repo(self):
        fonti = mandato.raccogli([], [])
        self.assertIn("A01", fonti)
        mandato.obbligatorie(fonti, ["2026-12-27_02", "2026-12-27_06"])


if __name__ == "__main__":
    unittest.main()
