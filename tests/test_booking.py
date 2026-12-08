import tempfile
import unittest
from pathlib import Path
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from contextlib import closing
from src.bookings import book, connect, setup, next_status, Refused


class BookingTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name)/"test.sqlite3"
        setup(self.db)

    def test_restart_and_refusals(self):
        self.assertEqual(book(self.db,1,1)["status"], "Confirmed")
        setup(self.db)
        for member, reason in [(1,"Ви вже записані"),(2,"Група заповнена")]:
            with self.assertRaisesRegex(Refused,reason):
                book(self.db,member,1)
        with closing(connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM bookings").fetchone()[0],1)

    def test_last_place(self):
        gate = Barrier(2)
        def attempt(member):
            gate.wait(timeout=5)
            try:
                return book(self.db,member,1)["status"]
            except Refused as exc:
                return str(exc)
        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(attempt,[1,2]),["Confirmed","Група заповнена"])

    def test_time_and_terminal_states(self):
        start = datetime.now(timezone.utc)
        end = start + timedelta(hours=1)
        before = start - timedelta(minutes=1)
        self.assertEqual(next_status("Confirmed","cancel",before,start,end),"Cancelled")
        self.assertEqual(next_status("Confirmed","markPresent",end,start,end),"Attended")
        self.assertEqual(next_status("Confirmed","markAbsent",end,start,end),"NoShow")
        for status,event,now in [("Confirmed","cancel",start),("Confirmed","markAbsent",start),
                                 ("Cancelled","book",before),("Attended","cancel",before),("NoShow","markPresent",end)]:
            with self.subTest(status=status,event=event), self.assertRaises(Refused):
                next_status(status,event,now,start,end)
