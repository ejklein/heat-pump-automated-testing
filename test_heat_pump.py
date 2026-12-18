import unittest
import time
from heat_pump import controller


class HeatPumpTests(unittest.TestCase):

    def test_step_1_overtemperature(self):
        self.assertEqual(controller(55, 1.5), (True, None))

        start = time.monotonic()
        compressor, fault = controller(81, 1.5)
        duration = time.monotonic() - start

        self.assertFalse(compressor)
        self.assertEqual(fault, "OVERTEMPERATURE")
        self.assertLessEqual(duration, 2)

    def test_step_2_overpressure(self):
        self.assertEqual(controller(55, 1.5), (True, None))

        start = time.monotonic()
        compressor, fault = controller(55, 2.6)
        duration = time.monotonic() - start

        self.assertFalse(compressor)
        self.assertEqual(fault, "OVERPRESSURE")
        self.assertLessEqual(duration, 2)


if __name__ == "__main__":
    unittest.main()