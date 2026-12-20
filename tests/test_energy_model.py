import unittest

from energy_model import compute_energy_balance


NO_FAULTS = {"solar": False, "wind": False, "city": False}


class EnergyBalanceTests(unittest.TestCase):
    def test_daytime_generates_solar_and_wind(self):
        result = compute_energy_balance(22, True, 10, 70, 75, NO_FAULTS)
        self.assertAlmostEqual(result["solar_kw"], 95.0)
        self.assertGreater(result["wind_kw"], 0)
        self.assertAlmostEqual(result["total_supply"], result["solar_kw"] + result["wind_kw"])

    def test_night_disables_solar_but_keeps_wind(self):
        result = compute_energy_balance(-10, False, 10, 70, 75, NO_FAULTS)
        self.assertEqual(result["solar_kw"], 0.0)
        self.assertGreater(result["wind_kw"], 0.0)

    def test_faults_disable_their_generation_sources(self):
        result = compute_energy_balance(22, True, 10, 70, 75,
                                        {"solar": True, "wind": True})
        self.assertEqual(result["solar_kw"], 0.0)
        self.assertEqual(result["wind_kw"], 0.0)

    def test_negative_inputs_are_safely_clamped(self):
        result = compute_energy_balance(22, True, -5, -10, 140, NO_FAULTS, dt=-1)
        self.assertEqual(result["wind_kw"], 0.0)
        self.assertEqual(result["city_load"], 0.0)
        self.assertEqual(result["battery_soc"], 100.0)

    def test_battery_state_is_bounded(self):
        emptying = compute_energy_balance(0, False, 0, 150, 1, NO_FAULTS, dt=100)
        charging = compute_energy_balance(22, True, 25, 0, 99, NO_FAULTS, dt=100)
        self.assertEqual(emptying["battery_soc"], 0.0)
        self.assertEqual(charging["battery_soc"], 100.0)

    def test_non_finite_input_is_rejected(self):
        with self.assertRaises(ValueError):
            compute_energy_balance(22, True, float("nan"), 70, 75, NO_FAULTS)


if __name__ == "__main__":
    unittest.main()
