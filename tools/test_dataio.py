import ssl
import unittest
from dataio import tls_context

class TLSChecks(unittest.TestCase):
    def test_verification_enabled(self):
        c=tls_context()
        self.assertTrue(c.check_hostname)
        self.assertEqual(c.verify_mode,ssl.CERT_REQUIRED)
