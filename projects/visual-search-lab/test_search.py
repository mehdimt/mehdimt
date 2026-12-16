import unittest
from search import embedding, search, swatch

RED, BLUE, GRAY = (240, 32, 32), (32, 32, 240), (128, 128, 128)


class SearchTests(unittest.TestCase):
    def test_match_first(self):
        q = swatch(RED, BLUE)
        result = search(q, {"reverse": swatch(BLUE, RED), "match": q, "partial": swatch(RED, GRAY)})
        self.assertEqual([name for name, _ in result], ["match", "partial", "reverse"])
        self.assertAlmostEqual(result[0][1], 1.0)
        self.assertAlmostEqual(result[2][1], 0.0)

    def test_unit_norm(self):
        self.assertAlmostEqual(sum(v*v for v in embedding(swatch(RED, BLUE))), 1)

    def test_spatial_features(self):
        self.assertNotEqual(embedding(swatch(RED, BLUE)), embedding(swatch(BLUE, RED)))

    def test_ties(self):
        q = swatch(RED, BLUE)
        self.assertEqual([name for name, _ in search(q, {"z": q, "a": q})], ["a", "z"])

    def test_top_k(self):
        q = swatch(RED, BLUE)
        self.assertEqual(search(q, {"a": q}, 0), [])
        self.assertEqual(search(q, {}, 3), [])

    def test_malformed_image(self):
        for image in ([], [[RED]], [[RED, RED], [RED]], [[RED, BLUE], [BLUE, (256, 0, 0)]]):
            with self.subTest(image=image), self.assertRaises(ValueError):
                embedding(image)

    def test_invalid_k(self):
        with self.assertRaises(ValueError):
            search(swatch(RED, BLUE), {}, -1)
