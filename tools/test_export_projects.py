import unittest
from export_projects import PROJECTS,checks

class ExportTests(unittest.TestCase):
    def test_project_workflows(self):
        for project in PROJECTS:
            workflow=checks(project)
            self.assertIn("python -m unittest discover -s projects/"+project+" -v",workflow)
            self.assertIn("contents: read",workflow)
            self.assertNotIn("contents: write",workflow)
        self.assertIn("requirements-semantic.txt",checks("visual-search-lab"))
        self.assertIn("node --test",checks("ranking-lab"))
        self.assertNotIn("requirements-benchmarks.txt",checks("spiking-learning-lab"))
