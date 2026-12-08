import unittest
from aquaflow.algorithms import solve_distribution, compare_pipeline_failure
from aquaflow.sample_data import DEMO_NETWORK

class AquaFlowTests(unittest.TestCase):
    def test_demo_max_flow(self):
        result = solve_distribution(DEMO_NETWORK)
        self.assertEqual(result['total_flow'], 80.0)
        self.assertEqual(result['total_demand'], 85.0)
        self.assertEqual(result['unmet_demand'], 5.0)

    def test_pipeline_capacity_never_exceeded(self):
        result = solve_distribution(DEMO_NETWORK)
        for pipeline in result['pipelines']:
            self.assertLessEqual(pipeline['flow'], pipeline['capacity'])
            self.assertGreaterEqual(pipeline['flow'], 0)

    def test_destination_demand_never_exceeded(self):
        result = solve_distribution(DEMO_NETWORK)
        for destination in result['destinations']:
            self.assertLessEqual(destination['delivered'], destination['demand'])

    def test_failure_does_not_increase_flow(self):
        result = compare_pipeline_failure(DEMO_NETWORK, 'P2')
        self.assertLessEqual(result['flow_after_failure'], result['baseline_flow'])

    def test_unknown_pipeline(self):
        with self.assertRaises(ValueError):
            compare_pipeline_failure(DEMO_NETWORK, 'PX')

    def test_negative_capacity_rejected(self):
        bad = {**DEMO_NETWORK, 'pipelines': [{**DEMO_NETWORK['pipelines'][0], 'capacity': -1}]}
        with self.assertRaises(ValueError):
            solve_distribution(bad)

if __name__ == '__main__':
    unittest.main()
