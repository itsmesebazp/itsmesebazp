"""The backup script makes a readable, consistent copy and keeps the newest copy."""
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import backup_db  # noqa: E402


class Backup(unittest.TestCase):
    def test_backup_and_prune(self):
        d = Path(tempfile.mkdtemp())
        db = d / "p.db"
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE certificates(cert_id TEXT)")
        con.execute("INSERT INTO certificates VALUES ('EC-TEST-2026-ABCDEF')")
        con.commit()
        old = d / "b" / "platform-20000101-000000.db"
        old.parent.mkdir()
        old.write_bytes(b"")
        os.utime(old, (0, 0))
        dest = backup_db.backup(db, d / "b", keep_days=30)
        self.assertEqual(sqlite3.connect(dest).execute("SELECT cert_id FROM certificates").fetchone()[0],
                         "EC-TEST-2026-ABCDEF")
        self.assertFalse(old.exists())  # older than 30 days and not the newest


if __name__ == "__main__":
    unittest.main()
