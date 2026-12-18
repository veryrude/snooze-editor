# Snooze Editor - Discord Rich Presence (pure-stdlib IPC client, no external packages required)
"""Connects to the local Discord desktop client over IPC and updates Rich Presence while running the app."""

import json
import os
import socket
import struct
import sys
import threading
import time
import uuid

# Optional: paste your Discord Application Client ID from https://discord.com/developers/applications
# or set environment variable SNOOZE_DISCORD_CLIENT_ID / config.json "discordClientId".
DEFAULT_CLIENT_ID = '1581624450426609768'

OP_HANDSHAKE = 0
OP_FRAME = 1
OP_CLOSE = 2


class _WinPipe:
    def __init__(self, path):
        self._f = open(path, 'r+b', buffering=0)

    def send(self, data):
        self._f.write(data)
        self._f.flush()

    def recv(self, n):
        buf = bytearray()
        while len(buf) < n:
            chunk = self._f.read(n - len(buf))
            if not chunk:
                raise EOFError('Discord pipe closed')
            buf.extend(chunk)
        return bytes(buf)

    def close(self):
        try:
            self._f.close()
        except Exception:
            pass


class _UnixSock:
    def __init__(self, path):
        self._s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self._s.settimeout(5.0)
        self._s.connect(path)

    def send(self, data):
        self._s.sendall(data)

    def recv(self, n):
        buf = bytearray()
        while len(buf) < n:
            chunk = self._s.recv(n - len(buf))
            if not chunk:
                raise EOFError('Discord socket closed')
            buf.extend(chunk)
        return bytes(buf)

    def close(self):
        try:
            self._s.close()
        except Exception:
            pass


def _open_ipc():
    if os.name == 'nt':
        for i in range(10):
            path = r'\\.\pipe\discord-ipc-%d' % i
            try:
                return _WinPipe(path)
            except OSError:
                continue
        return None
    dirs = [
        os.environ.get('XDG_RUNTIME_DIR', ''),
        os.environ.get('TMPDIR', ''),
        os.environ.get('TMP', ''),
        os.environ.get('TEMP', ''),
        '/tmp',
    ]
    seen = set()
    for base in dirs:
        if not base or base in seen:
            continue
        seen.add(base)
        for sub in ('', 'app/com.discordapp.Discord', 'snap.discord'):
            d = os.path.join(base, sub) if sub else base
            for i in range(10):
                p = os.path.join(d, 'discord-ipc-%d' % i)
                if os.path.exists(p):
                    try:
                        return _UnixSock(p)
                    except OSError:
                        continue
    return None


def _pack(op, payload):
    raw = json.dumps(payload, separators=(',', ':')).encode('utf-8')
    return struct.pack('<II', op, len(raw)) + raw


def _read_frame(conn):
    hdr = conn.recv(8)
    op, length = struct.unpack('<II', hdr)
    body = conn.recv(length) if length else b''
    return op, json.loads(body.decode('utf-8', errors='replace')) if body else {}


class DiscordRPC:
    def __init__(self, client_id, version, state_fn, log_fn=None):
        self.client_id = str(client_id or '').strip()
        self.version = version
        self.state_fn = state_fn
        self.log_fn = log_fn or (lambda _m: None)
        self._stop = threading.Event()
        self._wake = threading.Event()
        self._conn = None
        self._start_ts = int(time.time())
        self._last_key = None
        self._thread = None

    def start(self):
        if not self.client_id:
            self.log_fn('Discord RPC: skipped (no Client ID set in SNOOZE_DISCORD_CLIENT_ID or config.json discordClientId).')
            return False
        if self._thread and self._thread.is_alive():
            return True
        self._thread = threading.Thread(target=self._run, name='snooze-discord-rpc', daemon=True)
        self._thread.start()
        return True

    def notify(self):
        self._wake.set()

    def stop(self):
        self._stop.set()
        self._wake.set()
        self._close()

    def _close(self):
        c = self._conn
        self._conn = None
        if c is not None:
            try:
                c.send(_pack(OP_CLOSE, {}))
            except Exception:
                pass
            c.close()

    def _connect(self):
        c = _open_ipc()
        if c is None:
            return False
        try:
            c.send(_pack(OP_HANDSHAKE, {'v': 1, 'client_id': self.client_id}))
            op, msg = _read_frame(c)
            if op == OP_CLOSE or msg.get('evt') == 'ERROR':
                c.close()
                return False
            self._conn = c
            self._last_key = None
            return True
        except Exception:
            c.close()
            return False

    def _build_activity(self):
        try:
            details, state = self.state_fn()
        except Exception:
            details, state = ('In Snooze Editor', 'Snooze v%s • GTA VI' % self.version)
        return {
            'details': details[:128],
            'state': state[:128],
            'timestamps': {'start': self._start_ts},
            'assets': {
                'large_image': 'snooze_icon',
                'large_text': 'Snooze Editor v%s' % self.version,
            },
        }

    def _send_activity(self, activity):
        if self._conn is None:
            return False
        payload = {
            'cmd': 'SET_ACTIVITY',
            'args': {'pid': os.getpid(), 'activity': activity},
            'nonce': str(uuid.uuid4()),
        }
        try:
            self._conn.send(_pack(OP_FRAME, payload))
            _read_frame(self._conn)
            return True
        except Exception:
            self._close()
            return False

    def _run(self):
        while not self._stop.is_set():
            if self._conn is None:
                if not self._connect():
                    self._wake.wait(10.0)
                    self._wake.clear()
                    continue
            activity = self._build_activity()
            key = (activity.get('details'), activity.get('state'))
            if key != self._last_key:
                if self._send_activity(activity):
                    self._last_key = key
            self._wake.wait(5.0)
            self._wake.clear()
        self._close()


def resolve_client_id(data_dir):
    env_id = os.environ.get('SNOOZE_DISCORD_CLIENT_ID', '').strip()
    if env_id:
        return env_id
    try:
        cfg_path = os.path.join(str(data_dir), 'config.json')
        if os.path.isfile(cfg_path):
            with open(cfg_path, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
            if isinstance(cfg, dict):
                if cfg.get('discordRpc') is False:
                    return ''
                cid = str(cfg.get('discordClientId') or '').strip()
                if cid:
                    return cid
    except Exception:
        pass
    return DEFAULT_CLIENT_ID


def describe_state(state_dict, version):
    job = state_dict.get('job') or {}
    if job.get('status') == 'running':
        kind = job.get('kind') or ''
        labels = {
            'pair': 'Pairing with PS5',
            'download': 'Downloading PS5 Save',
            'upload': 'Sending Save to PS5',
            'signin': 'Signing in to GarlicSaves',
            'discover': 'Finding PS5 on Network',
            'save': 'Saving Edits',
        }
        details = labels.get(kind, 'Working on Save')
    else:
        slots = state_dict.get('slots') or []
        sel = state_dict.get('selected')
        title = ''
        if sel:
            for s in slots:
                if s.get('file') == sel:
                    title = s.get('mission') or s.get('title') or s.get('file') or ''
                    break
        if title:
            details = 'Editing: %s' % title
        elif slots:
            details = 'Browsing %d GTA VI Saves' % len(slots)
        else:
            details = 'Idle in Snooze Editor'
    return details, 'Snooze v%s • GTA VI' % version
