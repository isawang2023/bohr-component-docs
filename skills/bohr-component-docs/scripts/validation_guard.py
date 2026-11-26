"""Local preflight gate. No network, MCP connection, or remote execution."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import uuid


class Denied(ValueError):
    pass


def natural(value, name):
    if type(value) is not int or value < 0:
        raise Denied(name + ' must be a nonnegative integer')
    return value


def scope_key(scope):
    fields = ('component', 'node', 'state', 'check_id', 'revision', 'source_revision', 'dependency_revision')
    if not isinstance(scope, dict) or set(scope) != set(fields):
        raise Denied('scope must contain exactly: ' + ', '.join(fields))
    if any(not isinstance(scope[k], str) or not scope[k].strip() for k in fields):
        raise Denied('identity, state and all revisions must be explicit nonempty strings')
    return json.dumps(scope, sort_keys=True, ensure_ascii=False)


def evidence_files(paths):
    if not paths:
        raise Denied('successful observation requires saved raw evidence')
    files = []
    for value in paths:
        p = Path(value).resolve(strict=True)
        files.append({'path': str(p), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
    return files


def files_valid(raw):
    try:
        records = json.loads(raw)
        return bool(records) and all(hashlib.sha256(Path(e['path']).read_bytes()).hexdigest() == e['sha256'] for e in records)
    except (OSError, ValueError, KeyError, TypeError):
        return False


class Guard:
    def __init__(self, path):
        self.path = Path(path).resolve()

    @contextmanager
    def transaction(self, create=False):
        if not create and not self.path.is_file():
            raise Denied('ledger missing; explicitly initialize its finite budget first')
        if create:
            self.path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(self.path, timeout=20)
        db.row_factory = sqlite3.Row
        try:
            db.execute('BEGIN IMMEDIATE')
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def init(self, batch, calls, rounds=2):
        natural(calls, 'calls'); natural(rounds, 'rounds')
        if not isinstance(batch, str) or not batch.strip() or rounds == 0:
            raise Denied('batch and positive round limit required')
        with self.transaction(create=True) as db:
            db.execute('CREATE TABLE IF NOT EXISTS budget (batch TEXT, calls INTEGER, rounds INTEGER, used_rounds INTEGER)')
            if db.execute('SELECT 1 FROM budget').fetchone():
                raise Denied('existing ledger cannot be reset, renamed or expanded')
            db.execute('INSERT INTO budget VALUES (?, ?, ?, 0)', (batch, calls, rounds))
            db.execute('CREATE TABLE imported (scope TEXT PRIMARY KEY, evidence TEXT, observed_at TEXT)')
            db.execute('CREATE TABLE tickets (id TEXT PRIMARY KEY, scope TEXT, operation TEXT, group_id TEXT, round INTEGER, state TEXT, outcome TEXT, evidence TEXT, observed_at TEXT)')
        return self.status()

    def budget(self, db):
        row = db.execute('SELECT * FROM budget').fetchone()
        if row is None:
            raise Denied('ledger uninitialized')
        return row

    def begin(self):
        with self.transaction() as db:
            b = self.budget(db)
            if b['used_rounds'] >= b['rounds']:
                raise Denied('round budget exhausted; checkpoint, do not reset')
            if db.execute("SELECT 1 FROM tickets WHERE state != 'done'").fetchone():
                raise Denied('pending or unknown calls must be reconciled before a new round')
            db.execute('UPDATE budget SET used_rounds = used_rounds + 1')
        return self.status()

    def reserve(self, scope, operation):
        key = scope_key(scope)
        if operation not in ('read', 'write', 'probe'):
            raise Denied('operation must be read, write or probe')
        ops = ['write', 'readback', 'protection'] if operation == 'write' else [operation]
        with self.transaction() as db:
            b = self.budget(db)
            if b['used_rounds'] == 0:
                raise Denied('begin a bounded validation round first')
            previous = db.execute('SELECT * FROM tickets WHERE scope=? AND operation=? ORDER BY rowid DESC LIMIT 1', (key, operation)).fetchone()
            if previous and not (previous['state'] == 'done' and previous['outcome'] == 'passed' and not files_valid(previous['evidence'])):
                raise Denied('duplicate request for unchanged scope/version; reuse or record changed scope')
            if operation != 'probe' and self.reusable(db, key):
                raise Denied('existing pass: reuse locally instead of remote validation')
            used = db.execute('SELECT COUNT(*) FROM tickets').fetchone()[0]
            if used + len(ops) > b['calls']:
                raise Denied('call budget insufficient, including write readback/protection reserve')
            ids = []; group = str(uuid.uuid4())
            for op in ops:
                ticket = str(uuid.uuid4()); ids.append(ticket)
                db.execute('INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?, NULL, NULL, NULL)',
                           (ticket, key, op, group, b['used_rounds'], 'reserved'))
        return ids

    def claim(self, ticket):
        with self.transaction() as db:
            row = db.execute('SELECT * FROM tickets WHERE id=?', (ticket,)).fetchone()
            if row and row['operation'] in ('readback', 'protection'):
                write = db.execute("SELECT * FROM tickets WHERE group_id=? AND operation='write'", (row['group_id'],)).fetchone()
                if not write or write['state'] != 'done':
                    raise Denied('write outcome must be resolved before claiming followup')
            changed = db.execute("UPDATE tickets SET state='claimed' WHERE id=? AND state='reserved'", (ticket,)).rowcount
            if changed != 1:
                raise Denied('ticket missing or already consumed; never dispatch twice')
        return {'ticket': ticket, 'decision': 'allow-once'}

    def finish(self, ticket, outcome, paths):
        if outcome not in ('passed', 'observed', 'failed', 'unknown'):
            raise Denied('invalid outcome')
        files = evidence_files(paths) if paths or outcome in ('passed', 'observed') else []
        with self.transaction() as db:
            row = db.execute('SELECT * FROM tickets WHERE id=?', (ticket,)).fetchone()
            if row is None or row['state'] != 'claimed':
                raise Denied('only a claimed ticket may be finished once')
            if outcome == 'passed' and row['operation'] in ('write', 'probe'):
                raise Denied('write receipt or version probe cannot certify acceptance')
            # Unknown remains claimed: it still costs budget and blocks round restart.
            state = 'claimed' if outcome == 'unknown' else 'done'
            db.execute('UPDATE tickets SET state=?, outcome=?, evidence=?, observed_at=? WHERE id=?',
                       (state, outcome, json.dumps(files), datetime.now(timezone.utc).isoformat(), ticket))
        return {'ticket': ticket, 'outcome': outcome, 'refunded': False}

    def adopt(self, scope, contract_path, report_path):
        key = scope_key(scope)
        contract_path, report_path = Path(contract_path).resolve(), Path(report_path).resolve()
        contract_hash = hashlib.sha256(contract_path.read_bytes()).hexdigest()
        report = json.loads(report_path.read_text())
        if report.get('contract_sha256') != contract_hash or report.get('revision') != scope['revision']:
            raise Denied('contract digest or report revision mismatch')
        checks = [c for c in report.get('checks', []) if c.get('id') == scope['check_id']]
        if len(checks) != 1:
            raise Denied('check missing or ambiguous')
        check = checks[0]
        if check.get('target') != scope['node'] or check.get('checked_revision') != scope['revision'] or check.get('status') != '已通过':
            raise Denied('target, checked revision or passing status mismatch')
        raw = check.get('evidence', [])
        if not raw:
            raise Denied('raw evidence required')
        files = evidence_files([report_path, contract_path])
        for item in raw:
            if not isinstance(item, dict) or not item.get('path') or not item.get('sha256'):
                raise Denied('invalid evidence reference')
            actual = evidence_files([report_path.parent / item['path']])[0]
            if actual['sha256'] != item['sha256']:
                raise Denied('evidence digest mismatch')
            files.append(actual)
        with self.transaction() as db:
            self.budget(db)
            old = db.execute('SELECT * FROM imported WHERE scope=?', (key,)).fetchone()
            if old:
                raise Denied('evidence already indexed; reuse it or declare the actual changed revision')
            db.execute('INSERT INTO imported VALUES (?, ?, ?)', (key, json.dumps(files),
                       'historical report; index time ' + datetime.now(timezone.utc).isoformat()))
        return {'decision': 'indexed', 'remote_calls': 0, 'boundary': 'local consistency only; provenance and declared source/dependency revisions are not authenticated'}

    def reusable(self, db, key):
        imported = db.execute('SELECT * FROM imported WHERE scope=?', (key,)).fetchone()
        if imported and files_valid(imported['evidence']):
            return dict(imported, id='imported-report')
        rows = db.execute("SELECT * FROM tickets WHERE scope=? AND outcome='passed' ORDER BY rowid DESC", (key,)).fetchall()
        for row in rows:
            group = db.execute('SELECT * FROM tickets WHERE group_id=?', (row['group_id'],)).fetchall()
            if all(r['state'] == 'done' and r['outcome'] in ('passed', 'observed') and files_valid(r['evidence']) for r in group):
                return row
        return None

    def reuse(self, scope, current=False):
        key = scope_key(scope)
        with self.transaction() as db:
            self.budget(db)
            row = self.reusable(db, key)
        if row:
            return {'decision': 'reuse' if current else 'historical-only', 'ticket': row['id'],
                    'observed_at': row['observed_at'], 'evidence': json.loads(row['evidence']),
                    'boundary': 'current version/impact declarations are caller supplied, not remotely authenticated'}
        return {'decision': 'needs-check', 'reason': 'missing pass, changed scope/version, incomplete call group, or missing/tampered evidence'}

    def status(self):
        with self.transaction() as db:
            b = self.budget(db)
            tickets = [dict(r) for r in db.execute('SELECT * FROM tickets ORDER BY rowid')]
        return {'batch_id': b['batch'], 'max_remote_calls': b['calls'], 'used_remote_calls': len(tickets),
                'remaining': b['calls'] - len(tickets), 'round_limit': b['rounds'], 'rounds_used': b['used_rounds'],
                'pending': sum(t['state'] != 'done' for t in tickets), 'call_log': tickets}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ledger', required=True, help='stable task ledger path; reuse across chats')
    sub = p.add_subparsers(dest='action', required=True)
    q = sub.add_parser('init'); q.add_argument('--batch', required=True); q.add_argument('--calls', type=int, required=True); q.add_argument('--rounds', type=int, default=2)
    sub.add_parser('begin'); sub.add_parser('status')
    for action in ('reserve', 'reuse'):
        q = sub.add_parser(action); q.add_argument('--scope', required=True, help='JSON file with all seven scope fields')
        if action == 'reserve': q.add_argument('--operation', choices=('read', 'write', 'probe'), required=True)
        else: q.add_argument('--current-version-confirmed', action='store_true', help='caller has independently confirmed current versions and impact scope')
    q = sub.add_parser('adopt'); q.add_argument('--scope', required=True); q.add_argument('--contract', required=True); q.add_argument('--report', required=True)
    q = sub.add_parser('claim'); q.add_argument('--ticket', required=True)
    q = sub.add_parser('finish'); q.add_argument('--ticket', required=True); q.add_argument('--outcome', choices=('passed', 'observed', 'failed', 'unknown'), required=True); q.add_argument('--evidence', action='append', default=[])
    args = p.parse_args(); g = Guard(args.ledger)
    try:
        if args.action == 'init': result = g.init(args.batch, args.calls, args.rounds)
        elif args.action == 'adopt': result = g.adopt(json.loads(Path(args.scope).read_text()), args.contract, args.report)
        elif args.action == 'begin': result = g.begin()
        elif args.action == 'status': result = g.status()
        elif args.action in ('reserve', 'reuse'):
            scope = json.loads(Path(args.scope).read_text())
            result = g.reserve(scope, args.operation) if args.action == 'reserve' else g.reuse(scope, args.current_version_confirmed)
        elif args.action == 'claim': result = g.claim(args.ticket)
        else: result = g.finish(args.ticket, args.outcome, args.evidence)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if not isinstance(result, dict) or result.get('decision') not in ('needs-check', 'historical-only') else 1
    except (Denied, OSError, ValueError, sqlite3.Error) as exc:
        print(json.dumps({'decision': 'deny', 'reason': str(exc)}, ensure_ascii=False))
        return 1


if __name__ == '__main__':
    sys.exit(main())
