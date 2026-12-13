import unittest
from crowdwatch.analysis import risk_for, analyze_video

class AnalysisTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(risk_for(0), (0, 'NORMAL'))

    def test_score_cap(self):
        self.assertEqual(risk_for(1000, area=16), (100, 'HIGH'))

    def test_threshold(self):
        self.assertEqual(risk_for(6, area=16), (43, 'ELEVATED'))

    def test_invalid_sampling_limit(self):
        with self.assertRaises(ValueError):
            analyze_video('unused', max_frames=0)

if __name__ == '__main__':
    unittest.main()
