# Local PQC TLS starter lab

This learning experiment runs an ephemeral, localhost-only TLS 1.3 server and compares classical X25519 with the hybrid X25519MLKEM768 group. The server uses a temporary self-signed RSA certificate. Hybrid key exchange does not make that certificate's signature post-quantum.

## Requirements

Python 3.9 or later and OpenSSL with TLS 1.3 and the X25519MLKEM768 group. Tested in a Linux x86-64 environment with OpenSSL 3.5.9; Apple Silicon macOS has not yet been tested. The bundled macOS LibreSSL is not sufficient for this test. Use an independently installed supported OpenSSL 3.5+ or a compatible isolated environment; do not replace the operating system's cryptographic libraries. See [OpenSSL](https://www.openssl.org/) and [Open Quantum Safe](https://github.com/open-quantum-safe/oqs-provider).

OpenSSL 3.5+ supports this hybrid group in its default provider. This script does not install or require liboqs, and the test does not demonstrate that liboqs is in use. For an OQS-provider experiment, follow the provider documentation, configure the chosen compatible build, specify its OpenSSL executable, and independently verify which provider implements each algorithm.

## Run on macOS

In Terminal, clone and enter the project, then inspect the OpenSSL version:

```sh
git clone https://github.com/MH1983-web/pqc-tls-learning-lab.git
cd pqc-tls-learning-lab
python3 --version
openssl version
```

Point to an OpenSSL 3.5+ binary if the default is older. With a current Homebrew OpenSSL formula installed, the following resolves its location; check the installed formula/version first:

```sh
brew list --versions openssl@3
OPENSSL_BIN="$(brew --prefix openssl@3)/bin/openssl"
"$OPENSSL_BIN" version
python3 lab.py --openssl "$OPENSSL_BIN" --samples 30 --warmups 5 --output results.csv
```

If you already have a suitable OpenSSL on PATH, run `python3 lab.py`. For a quick check use `python3 lab.py --samples 2 --warmups 0`. If port 44433 is occupied, pass `--port 44434`.

## What it does

1. Generates a temporary one-day certificate and private key, starts a server bound to 127.0.0.1, and deletes temporary files at exit.
2. Alternates fresh client processes between X25519 and X25519MLKEM768. Each client verifies the temporary certificate and hostname and requires the intended group in OpenSSL output.
3. Records warmups, successes, failures, elapsed milliseconds and group evidence to a CSV. Reports median and nearest-rank p95 for verified samples only. Failure to verify a group is a failed sample; there is no silent fallback.

Each time includes process startup, TCP connection, handshake, HTTP exchange, and shutdown. It is **not isolated handshake latency**. It does not measure packet or handshake size, explicitly record OpenSSL provider details, or test ML-DSA signatures. Record your machine, provider and network setup separately. Use Wireshark and the roadmap's measurement procedure to study message sizes. Never commit keys, private traffic or sensitive logs.

## Troubleshooting

- Unknown group: verify your OpenSSL build and exact supported group name; supply `--hybrid NAME` only for a real supported hybrid group.
- Certificate or group verification fails: inspect the CSV error, OpenSSL version, provider configuration and release-specific output format.
- Port in use: choose a different local port.
- The server stays local and uses an ephemeral test certificate; do not adapt this script directly for production.

The current script is a starter experiment; lab packet-size analysis, a liboqs-specific environment, and an ML-DSA demo remain to be built and validated.
