# Run with: python -m unittest discover -s tests
import unittest
from unittest.mock import patch, MagicMock
import local_app

class LauncherTests(unittest.TestCase):
    def test_missing_ollama_and_ocr_return_actionable_steps(self):
        with patch.object(local_app, 'get_json', side_effect=OSError()), patch.object(local_app, 'tesseract_path', return_value=None):
            problems = local_app.check_components()
        self.assertTrue(any('ollama serve' in p for p in problems))
        self.assertTrue(any('Tesseract' in p for p in problems))

    def test_ollama_without_model_reports_install_command(self):
        completed = MagicMock(stdout='List of languages:\neng\n')
        with patch.object(local_app, 'get_json', return_value={'models':[]}), patch.object(local_app, 'tesseract_path', return_value='tesseract'), patch.object(local_app.subprocess, 'run', return_value=completed):
            problems = local_app.check_components()
        self.assertEqual(len(problems), 1)
        self.assertIn('ollama pull', problems[0])

    def test_startup_failure_cleans_up_child(self):
        process = MagicMock()
        process.poll.return_value = None
        with patch.object(local_app.subprocess, 'Popen', return_value=process), patch.object(local_app, 'get_json', side_effect=ValueError('bad response')), patch.object(local_app.time, 'sleep'), patch.object(local_app.socket, 'socket'):
            with self.assertRaisesRegex(RuntimeError, 'timed out'):
                local_app.launch(8765, False)
        process.terminate.assert_called_once()
        process.wait.assert_called_once()

if __name__ == '__main__':
    unittest.main()


class DistributionTests(unittest.TestCase):
    def test_distribution_excludes_private_local_state(self):
        from package_local import bundle_files, ROOT
        names=[path.relative_to(ROOT).as_posix() for path in bundle_files()]
        self.assertIn('Start SourceWatch.cmd',names)
        self.assertNotIn('backend/local-settings.json',names)
        self.assertFalse(any(name.endswith('.db') or name.startswith('backend/documents/') or '/.venv/' in name for name in names))
