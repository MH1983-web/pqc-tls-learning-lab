# Post-Quantum Cryptography & Hybrid TLS Learning Roadmap

This roadmap takes you from basic cryptography to a professional PQC migration assessment and a reproducible portfolio experiment. It is designed for your cybersecurity background, beginner Python skills, and Apple Silicon Mac. Work at your own pace; the suggested 12-week schedule assumes 4–6 hours each week. Repeat a stage until its milestone is met.

**Starting point:** no PQC experience required. Use a local lab or systems you own or are explicitly authorized to test. Never put private keys, tokens, internal hostnames, or customer data in a public repository.

# Roadmap and progress tracker

Mark a milestone complete only after producing its evidence and meeting its assessment target. Suggested study rhythm: 2 hours concepts, 2 hours practice, 1 hour notes and review per week.

| Stage | Suggested time | Measurable completion | Status |
| --- | --- | --- | --- |
| 1 Cryptography foundations | Weeks 1–2 | Explain 6 concepts; finish local hash and signature exercises; score 8/10 | Not started |
| 2 Quantum threat | Week 3 | Threat-map 5 algorithms and explain harvest now decrypt later | Not started |
| 3 Standards and algorithms | Weeks 4–5 | Explain KEM and signatures; map 203, 204, 205; score 8/10 | Not started |
| 4 OpenSSL lab | Weeks 6–7 | Run verified classical and hybrid TLS handshakes locally; save logs | Not started |
| 5 Measurement | Weeks 8–9 | Collect 30 successful full handshakes per case and report median, p95 and bytes | Not started |
| 6 Cryptographic discovery | Week 10 | Inventory 10 lab findings with evidence and priorities | Not started |
| 7 Professional portfolio | Weeks 11–12 | Publish reproducible project and migration recommendation; pass final review | Not started |

Weekly log: **Date | Stage | Time spent | What I learned | Evidence link | Assessment score | Next action | Blocker**. Initial progress: 0 of 7 milestones complete. Estimated duration is a guide, not a deadline.

# Stage 1 Cryptography foundations

**Objectives:** distinguish confidentiality, integrity, authentication, and nonrepudiation; explain symmetric encryption, hashing, public and private keys, key exchange, digital signatures, certificates, and TLS.

A shared-key cipher protects data using the same secret at both ends. Public-key mechanisms help establish secrets or verify signatures. Hashes create fixed-length fingerprints; they are not encryption. A signature proves that a matching private key signed the data, subject to key ownership and trust. A certificate binds a public key to an identity through a trusted issuer.

**Practice**
1. Write a one-sentence definition and real example for AES, SHA-256, RSA, ECDHE, digital signatures and TLS.
2. Create a harmless text file, run `shasum -a 256 message.txt`, change one character, and compare hashes.
3. Sketch a website connection showing certificate authentication, key establishment, and encrypted application data as separate steps.
4. Explain why encrypting data with a public key is different from signing it with a private key.

**Milestone:** answer 8/10 foundation questions correctly and explain a TLS connection aloud without confusing a certificate signature with session encryption.

# Stage 2 Quantum threats

**Objectives:** understand qubits and the difference between a theoretical algorithm and a practical attack. Shor's algorithm threatens RSA and common elliptic-curve public-key systems if sufficiently capable quantum computers exist. Grover's algorithm affects generic symmetric search differently; it does not mean AES or all cryptography is suddenly broken. Key size, algorithm, and implementation still matter.

**Harvest now decrypt later:** an attacker may collect encrypted traffic today and decrypt it later if future capabilities compromise its key establishment. Prioritize sensitive data that must remain confidential for many years. Digital-signature risk depends on the period during which forgery matters and on a system's trust model.

**Practice:** classify RSA, ECDHE, AES-128, AES-256, and SHA-256 by use and quantum concern. Build a five-row threat table: asset, algorithm, data lifetime, possible consequence, action. Explain the difference between future decryption and future signature forgery.

**Milestone:** present a 3-minute explanation and correctly classify at least four of five examples, including the qualifications.

# Stage 3 NIST standards and core algorithms

**Objectives:** explain what ML-KEM and ML-DSA do and identify their standards and parameter sets. NIST finalized FIPS 203, 204 and 205 in 2024.

| Standard | Algorithm | Function | Parameter sets |
| --- | --- | --- | --- |
| FIPS 203 | ML-KEM | Establish a shared secret through encapsulation and decapsulation | 512, 768, 1024 |
| FIPS 204 | ML-DSA | Digital signature generation and verification | 44, 65, 87 |
| FIPS 205 | SLH-DSA | Hash-based digital signatures | Multiple SHA-2 and SHAKE parameter sets |

**KEM in plain language:** the recipient generates a public and private key. The sender encapsulates using the public key, creating a ciphertext and shared secret. The recipient decapsulates using the private key to recover the shared secret. The secret can then derive symmetric encryption keys. ML-KEM is not a digital-signature scheme.

**ML-DSA in plain language:** a signer uses a private key to sign a message; a verifier uses the corresponding public key to check it. The signature does not encrypt the message. ML-KEM and ML-DSA use lattice-based constructions; SLH-DSA uses hash-based constructions.

**Practice:** draw key generation, encapsulation, decapsulation, signing and verification; identify each public and private input. Compare size, security and performance tradeoffs from the actual standards. Read NIST SP 800-227 on KEM usage, and the final NIST IR 8547 transition guidance; distinguish federal guidance from requirements applicable to a particular organization. A standardized algorithm is not automatically a validated cryptographic module.

**Milestone:** map all three standards correctly, explain why a KEM and signature solve different problems, and score at least 8/10.

# Stage 4 Local OpenSSL and liboqs environment

**Objectives:** set up an isolated experiment on your Apple Silicon Mac, verify which provider supplies each algorithm, and compare a conventional TLS 1.3 connection with a hybrid connection. A hybrid key exchange combines classical and post-quantum contributions; it does not by itself make certificate signatures post-quantum. Treat experimental software as a learning lab, not a production security recommendation.

1. Install Apple command line tools and Docker Desktop for Apple Silicon, or use an isolated Linux VM. Confirm the CPU architecture, Docker version, OpenSSL version and available disk space. Use localhost only.
2. Follow the official [OQS provider build and usage guide](https://github.com/open-quantum-safe/oqs-provider) and its current Docker instructions. Pin a documented image digest or specific source tags for OpenSSL, liboqs and oqs-provider; record all versions, architecture and build flags. Avoid replacing macOS system OpenSSL.
3. Inside the lab, run `openssl version -a`, `openssl list -providers -verbose`, and `openssl list -kem-algorithms -provider default -provider oqsprovider`. Confirm the provider path/configuration using that release's documentation. List TLS groups supported by the actual build; names and availability differ by version.
4. OpenSSL 3.5 and newer provide native implementations of several standardized algorithms. The OQS provider may disable its own duplicate implementation. Report the actual provider and group negotiated; do not assume the presence of liboqs means it handled a native algorithm.
5. Create an ephemeral self-signed localhost test certificate and key inside the lab. Start a TLS 1.3 `openssl s_server` restricted to localhost. Connect using `openssl s_client -connect 127.0.0.1:4433 -tls1_3 -groups X25519`. In another run, use a supported hybrid group such as `X25519MLKEM768`, **only after confirming that exact name is available**. Supply equivalent group restrictions to the server if required by the installed OpenSSL version.
6. Capture client and server output and verify the negotiated group from output or a Wireshark/tshark trace. If group output is unavailable, use the release's `-trace` or `-msg` output. A successful TLS connection alone does not prove hybrid negotiation. Record the authentication certificate's algorithm separately.
7. Optional: generate, sign, and verify a test message using an ML-DSA algorithm supported by the installed build, following the provider's current documentation. Modify the message and verify that signature verification fails. PQ signatures in TLS depend on protocol and implementation support.

**Troubleshooting:** provider not found → check version, provider module path and config; unknown group → inspect exact group names and whether the provider/default build supports them; handshake failure → check client/server group overlap, TLS 1.3, certificate, logs and version compatibility. Do not silently fall back to a classical group.

**Milestone:** retain redacted version output, command lines and evidence of one successful X25519 and one successful hybrid full handshake, plus a diagram explaining which portion is hybrid.

# Stage 5 Handshake benchmarking

**Objective:** measure your own environment; do not invent universal performance claims.

**Controlled experiment:** use the same machine, server, certificate and TLS version for both cases; change only the key-exchange group. Run 5 warm-ups then at least 30 successful independent full handshakes for X25519 and 30 for the supported hybrid group. Disable session resumption and connection reuse, and confirm each connection is a full handshake. Alternate cases where feasible. Log failures separately; never discard them silently.

**Latency:** use a monotonic timer around a single client handshake consistently. State whether process startup and connection setup are included. Record milliseconds per run and calculate median and nearest-rank p95; record min/max and failure count. Localhost results are local measurements, not internet user latency.

**Size:** capture traffic using Wireshark or tshark with an explicit loopback capture interface and TCP port filter. Define the measurement before counting: e.g. TLS handshake message bytes by direction, separately from TCP/IP bytes. Record capture filter, method, packet retransmissions and any fields inaccessible due to TLS 1.3 encryption. If measuring aggregate transport bytes, label them as such rather than calling them handshake payload bytes. Compare ClientHello and ServerHello/key-share message sizes where observable; do not treat packet count as bytes.

**Record template:** run ID | timestamp | architecture | OS | OpenSSL/liboqs/provider versions | group | certificate signature algorithm | full/resumed | time ms | client/server bytes | byte definition | success/error.

**Analysis:** report the median and p95 for each group, absolute difference and percentage relative to the classical baseline, with sample counts. Note machine load, warm-up, network RTT, CPU scaling, process startup and capture limitations. Repeat on another machine or network only as an extension.

**Milestone:** publish actual, redacted raw CSV, analysis method, a summary table and a graph; mark results as measured only once collected.

# Stage 6 Cryptographic discovery and migration

**Objectives:** find cryptography across code, certificates, dependencies and network traffic; turn evidence into a prioritized migration plan.

1. In a small sample repository you own, use `rg -n -i 'RSA|ECDSA|ECDHE|TLS|AES|SHA|openssl|crypto'` and inspect surrounding code. A text match is a lead, not proof of an active cryptographic use.
2. Inspect a lab certificate with `openssl x509 -in cert.pem -noout -text`; record public-key type and certificate signature algorithm independently. Certificate details do not reveal the negotiated TLS key exchange.
3. Inspect your own captured TLS traffic. Record observable negotiated TLS version, cipher suite, key exchange group when visible, endpoint and date. A TLS 1.3 cipher suite identifies symmetric protection, not the KEM or certificate signature.
4. Review manifests and SBOM/dependency versions and vendor documentation. Record unknowns and coverage gaps. Optionally try the discovery tools listed in the [NIST NCCoE migration FAQ](https://pages.nist.gov/nccoe-migration-post-quantum-cryptography/).
5. Build an inventory: asset | owner | purpose | location | protocol | key exchange | certificate signature | symmetric cipher | data sensitivity/lifetime | evidence | dependency/vendor | migration priority | uncertainty | next action. Store references and metadata, not private keys.

**Prioritization exercise:** score three sample services by sensitivity, required confidentiality lifetime, exposure, change difficulty and dependency readiness. Recommend discovery, testing, migration and rollback steps, identify an owner and set a review date. Do not claim a system is PQC-ready from a single endpoint scan.

**Milestone:** document 10 distinct lab observations across at least two evidence types, explicitly mark unknowns, and produce a ranked three-service migration plan.

# Stage 7 GitHub portfolio project

Create a separate project called `pqc-tls-learning-lab` with a clear learning purpose. The project should include:

- `README.md`: goals, prerequisites, architecture, safety limits, exact tested versions and reproduction steps.
- `docs/fundamentals.md` and `docs/standards.md`: explanations in your own words and primary sources.
- `lab/`: reproducible setup instructions, configuration and scripts. Keep generated keys and local configuration out of Git.
- `benchmarks/`: collection procedure, redacted raw CSV, analysis script, summary and results graph. Until you run the lab, label results **not yet collected**.
- `discovery/`: sample inventory template and a sanitized example.
- `docs/migration-plan.md`: scope, risks, priorities, dependencies, testing and rollback.
- `.gitignore`: exclude keys, certificates if sensitive, captures with sensitive data, secrets, environment files and generated artifacts.

**Professional completion criteria:** another learner can reproduce the setup from the README; both groups are verified; results are real; scripts validate errors and input; the report distinguishes key exchange from authentication; the repository contains no secrets. Add a short reflection on what you learned and what the experiment cannot prove.

**Milestone:** a public repository with reproducible evidence and a 5-minute explanation. Public publication is separate from a completed experiment; do not mark unperformed labs or measurements as complete.

# Knowledge assessments

Use these checkpoints without looking at the notes first. Write your answers, then verify against the linked standards. Each correct answer earns one point; for multipart answers all key parts must be correct. Passing target: 8/10. Retake missed concepts using new examples.

1. What security property does a digital signature primarily provide? What does it not provide?
2. What is the difference between symmetric encryption and a public-key mechanism?
3. Why does harvest now decrypt later matter for data with a long confidentiality lifetime?
4. Which widely used public-key families are threatened by a sufficiently capable quantum computer running Shor's algorithm?
5. What does ML-KEM establish, and what are encapsulation and decapsulation?
6. Which NIST standards specify ML-KEM, ML-DSA and SLH-DSA?
7. What does a hybrid TLS key exchange combine? Does it automatically make the certificate signature PQC?
8. What evidence shows that a handshake really negotiated the intended group?
9. Name three controls needed for a fair latency comparison and one limitation of localhost testing.
10. Why is a certificate-only inventory insufficient to determine all cryptography used by a service?

**Final practical assessment:** reproduce both local full handshakes, explain verification evidence, present 30 measurements per case with failure counts, review 10 inventory observations, and recommend a prioritized migration for three sample services. A pass requires all five deliverables plus at least 8/10 on the knowledge assessment. Revisit and correct any missing deliverable.

# Your first study session

1. Set aside 30–45 minutes. Write what you currently think encryption, hashing and a digital signature do.
2. Read the foundation section above and create your own three-sentence explanation.
3. Make a text file on your Mac and hash it with `shasum -a 256 message.txt`. Change a character and hash it again.
4. Answer: Did the hash hide the message, encrypt it, or help detect a change? Why?
5. Record the date, your observations, and one question in the weekly log. Ask ChatGPT to quiz you one question at a time and explain wrong answers.

# Primary learning resources

- [NIST FIPS 203 ML-KEM](https://csrc.nist.gov/pubs/fips/203/final)
- [NIST FIPS 204 ML-DSA](https://csrc.nist.gov/pubs/fips/204/final)
- [NIST FIPS 205 SLH-DSA](https://csrc.nist.gov/pubs/fips/205/final)
- [NIST SP 800-227 KEM recommendations](https://csrc.nist.gov/pubs/sp/800/227/final)
- [NIST IR 8547 transition guidance](https://csrc.nist.gov/pubs/ir/8547/final)
- [NIST NCCoE PQC migration and discovery FAQ](https://pages.nist.gov/nccoe-migration-post-quantum-cryptography/)
- [Open Quantum Safe provider documentation](https://github.com/open-quantum-safe/oqs-provider)
- [Open Quantum Safe liboqs](https://github.com/open-quantum-safe/liboqs)
- [OpenSSL documentation](https://docs.openssl.org/)

Standards and provider support evolve. Check the latest official documentation, errata and release notes before implementing or making a compliance claim.

## Explore related public projects

Choose by the task you want to practise. Each project documents its own prerequisites, evidence and limitations.

| Project | What you can do |
|---|---|
| [Learn Kali tools](https://github.com/MH1983-web/kali-linux-hands-on-labs) | 18 tool guides, 8 local labs and repeatable checks |
| [Analyse saved security evidence](https://github.com/MH1983-web/aidid-security-research-toolkit) | Offline Python SOC analysis and synthetic practice |
| [Practise Linux recovery](https://github.com/MH1983-web/aidid-linux-recovery-verifier) | Selected-file recovery, rollback and scoped verification |
| [Learn AI training freelance work](https://github.com/MH1983-web/ai-training-freelance-starter-kit) | Annotation, response evaluation and an offline workbook |
| [Clean CSV files privately](https://github.com/MH1983-web/csv-rescue) | A free browser app that works locally |
| [Fix Kali VM connectivity](https://github.com/MH1983-web/-kali-network-recovery-example-) | A Windows-host and VirtualBox diagnosis guide |
| [Plan a VirtualBox lab](https://github.com/MH1983-web/virtualbox-network-playbook) | Networking choices, snapshots and verification |

Found this useful? Star or share the project, and open an issue if a beginner step is unclear. Include the exact step, expected result and actual result using fictional data. Never post credentials, customer material or private repository content.
