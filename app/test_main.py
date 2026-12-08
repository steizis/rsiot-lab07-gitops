import unittest
from unittest.mock import patch

from fastapi import HTTPException

import main


class FirmwareServiceTests(unittest.IsolatedAsyncioTestCase):
    async def test_health_is_independent_of_configuration(self):
        with patch.object(main, "TARGET_FIRMWARE_VERSION", ""):
            self.assertEqual(await main.live(), {"status": "alive"})
            with self.assertRaises(HTTPException) as failure:
                await main.ready()
            self.assertEqual(failure.exception.status_code, 503)

    async def test_reports_when_device_requires_update(self):
        with patch.object(main, "TARGET_FIRMWARE_VERSION", "2.0.0"):
            self.assertTrue((await main.get_status("dev-1", "1.0.0"))["update_required"])
            self.assertFalse((await main.get_status("dev-1", "2.0.0"))["update_required"])

    async def test_release_exposes_build_version(self):
        with patch.object(main, "APP_VERSION", "source-sha"):
            self.assertEqual(await main.release(), {"service": "telemetry", "app_version": "source-sha", "release": "v2"})


if __name__ == "__main__":
    unittest.main()
