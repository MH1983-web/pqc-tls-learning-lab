#!/usr/bin/env python3
"""Local TLS 1.3 classical/hybrid learning experiment. Python 3.9+."""
import argparse
import csv
import datetime
import os
import pathlib
import re
import socket
import statistics
import subprocess
import sys
import tempfile
import time


def run(*args, **kwargs):
    return subprocess.run(args, text=True, capture_output=True, **kwargs)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--openssl', default='openssl', help='OpenSSL executable')
    p.add_argument('--hybrid', default='X25519MLKEM768', help='Exact supported hybrid TLS group')
    p.add_argument('--samples', type=int, default=30)
    p.add_argument('--warmups', type=int, default=5)
    p.add_argument('--output', default='results.csv')
    p.add_argument('--port', type=int, default=44433)
    args = p.parse_args()
    if args.samples < 1 or args.warmups < 0 or not 1024 <= args.port <= 65535:
        p.error('samples must be positive, warmups nonnegative, port 1024–65535')
    version = run(args.openssl, 'version').stdout.strip()
    print('OpenSSL:', version, flush=True)
    with tempfile.TemporaryDirectory(prefix='pqc-tls-') as tmp:
        key = os.path.join(tmp, 'key.pem')
        cert = os.path.join(tmp, 'cert.pem')
        result = run(args.openssl, 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-keyout', key, '-out', cert, '-days', '1', '-subj', '/CN=localhost', timeout=30)
        if result.returncode:
            raise RuntimeError('Certificate generation failed: ' + result.stderr)
        server = subprocess.Popen([args.openssl, 's_server', '-accept', f'127.0.0.1:{args.port}', '-cert', cert, '-key', key, '-tls1_3', '-www', '-no_ticket'], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        rows = []
        try:
            for _ in range(100):
                if server.poll() is not None:
                    raise RuntimeError('Server failed: ' + server.stderr.read())
                try:
                    with socket.create_connection(('127.0.0.1', args.port), timeout=.1):
                        break
                except OSError:
                    time.sleep(.05)
            else:
                raise RuntimeError('Server failed to start')
            groups = ['X25519', args.hybrid]
            for i in range(args.warmups + args.samples):
                for group in groups if i % 2 == 0 else list(reversed(groups)):
                    start = time.perf_counter()
                    try:
                        res = run(args.openssl, 's_client', '-connect', f'127.0.0.1:{args.port}', '-tls1_3', '-groups', group, '-CAfile', cert, '-verify_return_error', '-verify_hostname', 'localhost', input='GET / HTTP/1.0\r\n\r\n', timeout=15)
                        elapsed = (time.perf_counter() - start) * 1000
                        output = res.stdout + '\n' + res.stderr
                        # OpenSSL versions label the negotiated key exchange differently.
                        match = re.search(r'(?:Server Temp Key|Peer Temp Key|Negotiated TLS1.3 group)\s*:\s*([^\r\n]+)', output, re.I)
                        evidence = match.group(1).strip() if match else ''
                        normalized = re.sub(r'[^a-z0-9]', '', evidence.lower())
                        expected = re.sub(r'[^a-z0-9]', '', group.lower())
                        verified = bool(evidence and expected in normalized)
                        ok = res.returncode == 0 and verified and 'Verify return code: 0 (ok)' in output
                        error = '' if ok else ('negotiated group or certificate unverified; ' + output[-400:].replace('\n', ' '))
                    except subprocess.TimeoutExpired:
                        elapsed = (time.perf_counter() - start) * 1000
                        evidence, ok, error = '', False, 'client timed out'
                    row = {'timestamp_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'openssl': version, 'group_requested': group, 'group_evidence': evidence, 'iteration': i + 1, 'warmup': i < args.warmups, 'elapsed_ms': round(elapsed, 3), 'success': ok, 'error': error}
                    rows.append(row)
                    print(f"{'warmup' if i < args.warmups else 'sample'} {i+1}: {group}: {'OK' if ok else 'FAIL'} {elapsed:.2f} ms ({evidence})", flush=True)
        finally:
            server.terminate()
            try: server.wait(timeout=3)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
            if server.stderr: server.stderr.close()
        with open(args.output, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        for group in groups:
            samples = sorted(row['elapsed_ms'] for row in rows if row['group_requested'] == group and not row['warmup'] and row['success'])
            failures = sum(1 for row in rows if row['group_requested'] == group and not row['warmup'] and not row['success'])
            if samples:
                import math
                print(f'{group}: n={len(samples)}, failed={failures}, median={statistics.median(samples):.3f} ms, p95={samples[math.ceil(.95*len(samples))-1]:.3f} ms')
            else:
                print(f'{group}: no verified samples; failed={failures}')
        print('CSV:', pathlib.Path(args.output).resolve())
        print('Times include client process startup, full connection, HTTP exchange and shutdown; not pure handshake latency. Packet bytes not measured.')
        return 1 if any(not r['success'] for r in rows if not r['warmup']) else 0

if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print('Error:', exc, file=sys.stderr)
        sys.exit(1)
