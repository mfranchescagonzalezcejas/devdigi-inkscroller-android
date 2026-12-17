"""Trusted wrapper transport, not an authority or operational entry point.

Private, immutable staging is a caller precondition; no key is persisted here.
The existing intake authenticates complete bytes before parsing the ZIP.
"""
import base64
import hashlib
import json
from pathlib import Path

from controller_authority import sha256
from evidence_intake import MAX_ENVELOPE, durable_file, export_evidence, intake, sync_directory
from execution_evidence import directory
from mr_contract import MIB, read_at, require
from status_contract import unique
from status_coordinator import encoded, private

CHUNK = MIB
PLAN_LIMIT = 64 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate_plan(plan):
    require(isinstance(plan, dict) and set(plan) == {'version', 'total', 'sha256', 'mac', 'chunks'}, 'transport plan fields')
    require(type(plan['version']) is int and plan['version'] == 1, 'transport version')
    total = plan['total']
    require(type(total) is int and 0 < total <= MAX_ENVELOPE, 'transport size')
    require(sha256(plan['sha256']) and sha256(plan['mac']), 'transport digest format')
    rows = plan['chunks']
    require(type(rows) is list and len(rows) == (total + CHUNK - 1) // CHUNK, 'transport chunk count')
    for i, row in enumerate(rows):
        require(type(row) is list and len(row) == 2 and type(row[0]) is int and
                row[0] == min(CHUNK, total - i * CHUNK) and sha256(row[1]), 'transport chunk shape')
    return plan


def stage_payload(root, payload, mac):
    """Publish the plan last; never overwrite or automatically resume partial staging."""
    require(type(payload) is bytes and 0 < len(payload) <= MAX_ENVELOPE and sha256(mac), 'transport payload')
    root = Path(root)
    require(root.is_absolute() and root.parent.resolve(strict=True) == root.parent, 'staging path')
    private(root.parent, True)
    root.mkdir(mode=0o700, exist_ok=False)
    sync_directory(root.parent)
    rows = []
    for i, offset in enumerate(range(0, len(payload), CHUNK)):
        data = payload[offset:offset + CHUNK]
        durable_file(root / f'chunk-{i:04d}.b64', base64.b64encode(data))
        rows.append([len(data), digest(data)])
    plan = validate_plan(dict(version=1, total=len(payload), sha256=digest(payload), mac=mac, chunks=rows))
    raw = encoded(plan)
    require(len(raw) <= PLAN_LIMIT, 'transport plan size')
    durable_file(root / 'plan.json', raw)
    return plan


def stage_evidence(root, source, binding, enrollment, kind, key):
    payload, mac = export_evidence(source, binding, enrollment, kind, key)
    return stage_payload(root, payload, mac)


def receive_evidence(authority, binding, enrollment, kind, key, root):
    """Accept only the private controller reconstruction; HMAC remains mandatory."""
    root = Path(root)
    require(root.is_absolute() and root.resolve(strict=True) == root, 'receive path')
    private(root, True)
    require({p.name for p in root.iterdir()} == {'plan.json', 'envelope.zip'}, 'receive inventory')
    for name in ('plan.json', 'envelope.zip'):
        private(root / name)
    with directory(root) as fd:
        raw = read_at(fd, 'plan.json', PLAN_LIMIT)
        plan = validate_plan(json.loads(raw.decode('utf-8'), object_pairs_hook=unique))
        require(raw == encoded(plan), 'noncanonical transport plan')
        payload = read_at(fd, 'envelope.zip', plan['total'])
    require(len(payload) == plan['total'] and digest(payload) == plan['sha256'], 'reconstructed payload mismatch')
    for i, (n, expected) in enumerate(plan['chunks']):
        require(digest(payload[i * CHUNK:i * CHUNK + n]) == expected, 'reconstructed chunk mismatch')
    return intake(authority, binding, enrollment, kind, key, payload, plan['mac'])
