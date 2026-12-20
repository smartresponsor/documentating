import tempfile
import unittest
from pathlib import Path
from quality_atlas_probe_lib import collect_repo_probes


class NativeRuntimeTest(unittest.TestCase):
    def test_runtime_evidence(self):
        for files in ((), ('systemd/app.service',), ('.deploy/systemd/app.timer',), ('Dockerfile',)):
            with self.subTest(files=files), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                for name in files:
                    path = root / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text('[Unit]\nDescription=Fixture\n')
                result = collect_repo_probes(root, {'component_id': 'test', 'component_title': 'Test'})
                runtime = result['families']['runtime_surface']
                self.assertNotIn('docker_surface_missing', str(runtime))
                for name in files:
                    if name != 'Dockerfile':
                        self.assertIn(name, runtime['evidence'])


if __name__ == '__main__':
    unittest.main()
