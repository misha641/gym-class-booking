import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError


class ApiTest(unittest.TestCase):
    def test_http_and_process_restart(self):
        with tempfile.TemporaryDirectory() as d:
            env = dict(os.environ, GYM_DB=str(Path(d)/"http.sqlite3"), GYM_PORT="0")
            for attempt in range(2):
                proc = subprocess.Popen([sys.executable,"-m","src.api"],env=env,stdout=subprocess.PIPE,text=True)
                try:
                    url = proc.stdout.readline().strip().split()[-1]
                    with urlopen(url,timeout=4) as page:
                        self.assertIn("Gym Class Booking",page.read().decode())
                    req = Request(url+"/bookings",b'{"member_id":1,"class_session_id":1}',{"Content-Type":"application/json"})
                    if not attempt:
                        with urlopen(req,timeout=4) as response:
                            self.assertEqual(response.status,201)
                            self.assertEqual(json.load(response)["status"],"Confirmed")
                    else:
                        with self.assertRaises(HTTPError) as ctx:
                            urlopen(req,timeout=4)
                        with ctx.exception as response:
                            self.assertEqual(response.code,409)
                            self.assertEqual(json.load(response)["error"],"Ви вже записані")
                finally:
                    proc.terminate()
                    proc.wait(timeout=5)
                    proc.stdout.close()
