"""Regression tests for video sampling; AI-assisted, no camera or OpenCV required."""
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from crowdwatch.analysis import analyze_video


class VideoSamplingTests(unittest.TestCase):
    def fake_cv(self, total=10, actual=10, opened=True, detector_error=False):
        cap = Mock()
        cap.isOpened.return_value = opened
        cap.get.side_effect = lambda prop: 25 if prop == 1 else total
        frames = [SimpleNamespace(shape=(480, 640, 3), index=i) for i in range(actual)]
        cap.read.side_effect = [(True, frame) for frame in frames] + [(False, None)]
        hog = Mock()
        def detect(frame, **kwargs):
            if detector_error:
                raise RuntimeError("detector failure")
            return [None] * frame.index, None
        hog.detectMultiScale.side_effect = detect
        cv = SimpleNamespace(
            CAP_PROP_FPS=1, CAP_PROP_FRAME_COUNT=2,
            HOGDescriptor=lambda: hog,
            HOGDescriptor_getDefaultPeopleDetector=lambda: None,
            VideoCapture=lambda path: cap,
            resize=lambda frame, size: frame,
        )
        return cv, cap

    def test_samples_include_endpoints(self):
        cv, cap = self.fake_cv()
        with patch.dict(sys.modules, {"cv2": cv}):
            result = analyze_video("fake.mp4", max_frames=4)
        self.assertEqual(result["series"], [0, 3, 6, 9])
        self.assertEqual(result["frames"], 4)
        self.assertEqual(result["peak"], 9)
        cap.release.assert_called_once()

    def test_unknown_length_respects_limit(self):
        cv, cap = self.fake_cv(total=0)
        with patch.dict(sys.modules, {"cv2": cv}):
            result = analyze_video("fake.mp4", max_frames=3)
        self.assertEqual(result["series"], [0, 1, 2])
        cap.release.assert_called_once()

    def test_unreadable_video_releases_capture(self):
        cv, cap = self.fake_cv(opened=False)
        with patch.dict(sys.modules, {"cv2": cv}):
            with self.assertRaises(ValueError):
                analyze_video("fake.mp4")
        cap.release.assert_called_once()

    def test_empty_video_releases_capture(self):
        cv, cap = self.fake_cv(total=0, actual=0)
        with patch.dict(sys.modules, {"cv2": cv}):
            with self.assertRaises(ValueError):
                analyze_video("fake.mp4")
        cap.release.assert_called_once()

    def test_detector_failure_releases_capture(self):
        cv, cap = self.fake_cv(detector_error=True)
        with patch.dict(sys.modules, {"cv2": cv}):
            with self.assertRaisesRegex(RuntimeError, "detector failure"):
                analyze_video("fake.mp4")
        cap.release.assert_called_once()

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            analyze_video("fake.mp4", max_frames=0)


if __name__ == "__main__":
    unittest.main()
