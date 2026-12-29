"""Exercise delayed enrichment with real SQLite and a local capture transport."""
from __future__ import annotations

import asyncio
import sqlite3
import unittest
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4


class NoteService:
    """Small reference fixture. The transport is a synchronous in-process sink."""

    def __init__(self, database: Path, send: Callable[[str], None]) -> None:
        self.database = database
        self.send = send
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE notes (
                    id TEXT PRIMARY KEY, generation TEXT NOT NULL,
                    retain INTEGER NOT NULL, allow_send INTEGER NOT NULL,
                    summary TEXT
                );
                CREATE TABLE outbox (
                    id INTEGER PRIMARY KEY, note_id TEXT NOT NULL,
                    generation TEXT NOT NULL,
                    FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE,
                    UNIQUE (note_id, generation)
                );
            """)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("PRAGMA foreign_keys = ON")
            yield db

    def create(self, note_id: str) -> None:
        with self.connect() as db:
            db.execute("INSERT INTO notes VALUES (?, ?, 1, 1, NULL)", (note_id, uuid4().hex))

    def delete(self, note_id: str) -> None:
        with self.connect() as db:
            db.execute("DELETE FROM notes WHERE id = ?", (note_id,))

    def supersede(self, note_id: str) -> None:
        with self.connect() as db:
            db.execute("UPDATE notes SET generation = ?, summary = NULL WHERE id = ?",
                       (uuid4().hex, note_id))

    def revoke_retention(self, note_id: str) -> None:
        with self.connect() as db:
            db.execute("UPDATE notes SET retain = 0, generation = ?, summary = NULL WHERE id = ?",
                       (uuid4().hex, note_id))

    def revoke_send(self, note_id: str) -> None:
        with self.connect() as db:
            db.execute("UPDATE notes SET allow_send = 0 WHERE id = ?", (note_id,))

    async def enrich(self, note_id: str, provider: ControlledResult) -> bool:
        with self.connect() as db:
            current = db.execute(
                "SELECT generation FROM notes WHERE id = ? AND retain = 1", (note_id,)
            ).fetchone()
        if current is None:
            return False
        generation, = current
        summary = await provider.complete()

        with self.connect() as db:
            accepted = db.execute("""
                UPDATE notes SET summary = ?
                WHERE id = ? AND generation = ? AND retain = 1 AND summary IS NULL
            """, (summary, note_id, generation)).rowcount
            if accepted != 1:
                return False
            db.execute("""
                INSERT INTO outbox (note_id, generation)
                SELECT id, generation FROM notes WHERE id = ? AND allow_send = 1
            """, (note_id,))
        return True

    def dispatch_pending(self) -> None:
        with self.connect() as db:
            # Serialize the final check and capture in this local test fixture.
            db.execute("BEGIN IMMEDIATE")
            pending = db.execute("""
                SELECT outbox.id, notes.summary, notes.id
                FROM outbox LEFT JOIN notes
                  ON notes.id = outbox.note_id AND notes.generation = outbox.generation
                 AND notes.retain = 1 AND notes.allow_send = 1 AND notes.summary IS NOT NULL
                ORDER BY outbox.id
            """).fetchall()
            for outbox_id, summary, live_note_id in pending:
                if live_note_id is not None:
                    self.send(summary)
                db.execute("DELETE FROM outbox WHERE id = ?", (outbox_id,))


class ControlledResult:
    def __init__(self) -> None:
        self.started = asyncio.Event()
        self.result: asyncio.Future[str] = asyncio.get_running_loop().create_future()

    async def complete(self) -> str:
        self.started.set()
        return await self.result


class DelayedAIResultTests(unittest.IsolatedAsyncioTestCase):
    note = "note-1"

    async def asyncSetUp(self) -> None:
        directory = self.enterContext(TemporaryDirectory())
        self.database = Path(directory) / "notes.sqlite"
        self.sent: list[str] = []
        self.service = NoteService(self.database, self.sent.append)
        self.service.create(self.note)

    async def start_enrichment(self) -> tuple[ControlledResult, asyncio.Task[bool]]:
        provider = ControlledResult()
        job = asyncio.create_task(self.service.enrich(self.note, provider))
        await asyncio.wait_for(provider.started.wait(), timeout=2)
        return provider, job

    async def finish_enrichment(
        self, pending: tuple[ControlledResult, asyncio.Task[bool]], summary: str
    ) -> bool:
        provider, job = pending
        provider.result.set_result(summary)
        return await asyncio.wait_for(job, timeout=2)

    def assert_snapshot(self, notes: list[tuple], outbox: int, sent: list[str]) -> None:
        # Independent connection sees committed rows and pending outbound work.
        with closing(sqlite3.connect(self.database)) as db:
            self.assertEqual(db.execute("SELECT id, summary FROM notes").fetchall(), notes)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM outbox").fetchone(), (outbox,))
        self.assertEqual(self.sent, sent)

    async def test_delete_during_generation_leaves_no_record_or_send(self) -> None:
        pending = await self.start_enrichment()
        self.service.delete(self.note)
        accepted = await self.finish_enrichment(pending, "late result")
        self.assert_snapshot([], 0, [])
        self.service.dispatch_pending()
        self.assert_snapshot([], 0, [])
        self.assertFalse(accepted)

    async def test_old_generation_cannot_overwrite_new_summary_or_send(self) -> None:
        old = await self.start_enrichment()
        self.service.supersede(self.note)
        new = await self.start_enrichment()
        self.assertTrue(await self.finish_enrichment(new, "new result"))
        accepted = await self.finish_enrichment(old, "old result")
        self.assert_snapshot([(self.note, "new result")], 1, [])
        self.service.dispatch_pending()
        self.assert_snapshot([(self.note, "new result")], 0, ["new result"])
        self.assertFalse(accepted)

    async def test_reused_record_id_does_not_accept_old_result(self) -> None:
        pending = await self.start_enrichment()
        self.service.delete(self.note)
        self.service.create(self.note)
        accepted = await self.finish_enrichment(pending, "old incarnation")
        self.assert_snapshot([(self.note, None)], 0, [])
        self.service.dispatch_pending()
        self.assert_snapshot([(self.note, None)], 0, [])
        self.assertFalse(accepted)

    async def test_retention_revoked_during_generation_drops_late_result(self) -> None:
        pending = await self.start_enrichment()
        self.service.revoke_retention(self.note)
        accepted = await self.finish_enrichment(pending, "discard this")
        self.assert_snapshot([(self.note, None)], 0, [])
        self.service.dispatch_pending()
        self.assert_snapshot([(self.note, None)], 0, [])
        self.assertFalse(accepted)

    async def test_retention_disabled_before_start_skips_provider(self) -> None:
        self.service.revoke_retention(self.note)
        provider = ControlledResult()
        self.assertFalse(await asyncio.wait_for(self.service.enrich(self.note, provider), timeout=2))
        self.assertFalse(provider.started.is_set())
        self.assert_snapshot([(self.note, None)], 0, [])

    async def test_send_revoked_during_generation_allows_local_result_only(self) -> None:
        pending = await self.start_enrichment()
        self.service.revoke_send(self.note)
        self.assertTrue(await self.finish_enrichment(pending, "keep locally"))
        self.assert_snapshot([(self.note, "keep locally")], 0, [])
        self.service.dispatch_pending()
        self.assert_snapshot([(self.note, "keep locally")], 0, [])

    async def test_queued_send_is_suppressed_after_deletion(self) -> None:
        pending = await self.start_enrichment()
        self.assertTrue(await self.finish_enrichment(pending, "queued result"))
        self.assert_snapshot([(self.note, "queued result")], 1, [])
        self.service.delete(self.note)
        self.service.dispatch_pending()
        self.assert_snapshot([], 0, [])

    async def test_queued_send_is_suppressed_after_permission_revocation(self) -> None:
        pending = await self.start_enrichment()
        self.assertTrue(await self.finish_enrichment(pending, "keep locally"))
        self.assert_snapshot([(self.note, "keep locally")], 1, [])
        self.service.revoke_send(self.note)
        self.service.dispatch_pending()
        self.assert_snapshot([(self.note, "keep locally")], 0, [])

    async def test_dispatch_drops_old_generation_after_new_result_commits(self) -> None:
        old = await self.start_enrichment()
        self.assertTrue(await self.finish_enrichment(old, "old queued result"))
        self.service.supersede(self.note)
        new = await self.start_enrichment()
        self.assertTrue(await self.finish_enrichment(new, "new result"))
        self.assert_snapshot([(self.note, "new result")], 2, [])
        self.service.dispatch_pending()
        self.assert_snapshot([(self.note, "new result")], 0, ["new result"])

    async def test_current_result_commits_and_repeated_dispatch_sends_once(self) -> None:
        pending = await self.start_enrichment()
        self.assertTrue(await self.finish_enrichment(pending, "accepted result"))
        self.assert_snapshot([(self.note, "accepted result")], 1, [])
        self.service.dispatch_pending()
        self.service.dispatch_pending()
        self.assert_snapshot([(self.note, "accepted result")], 0, ["accepted result"])
