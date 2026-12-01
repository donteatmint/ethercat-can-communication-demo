# EtherCAT-to-CAN Communication Demo

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
![Backend](https://img.shields.io/badge/Hardware-offline%20mock-lightgrey)

A **personal engineering portfolio sample** demonstrating the software concepts behind multi-channel CAN message handling over an EtherCAT process-data image.

![Communication architecture](assets/architecture.svg)

> **Scope:** All code runs offline using an original, intentionally hypothetical PDO layout and a **PySOEM-shaped mock API**. No physical hardware, proprietary firmware, motor commands, or actual PySOEM transport are included. This is **not a production driver** or a safety-rated controller.

## What this repository demonstrates

- Separating **CAN frame validation** from **EtherCAT PDO serialization**.
- Packing 4 independent classical CAN channels into a fixed-length process image.
- Defining explicit ID flags, lengths, byte ordering, and a sequence number for freshness checks.
- Modeling the conceptual PySOEM master lifecycle: `open` → `config_init` → `config_map` → `SAFEOP` → `OP` → process-data exchange → cleanup.
- Using a simulated Working Counter (WKC) check to demonstrate how master-side error handling can be structured.
- Testing standard/extended CAN IDs, invalid frames, decoding, stale sequences, and mock state failures.

## Run the demonstration

Requires **Python 3.10+** only. No root privileges, EtherCAT NIC, motor, gateway, or PySOEM installation.

```bash
python demo.py
python -m unittest discover -s tests -v
```

Example output from `python demo.py`:

```text
BACKEND: offline MockMaster (no NIC/hardware)
PROCESS IMAGE: 4 channels x 24 bytes = 96 bytes
WORKING COUNTER: mock 3/3
RX ch=0 id=0x101 extended=False payload=AC 01 02 03 seq=2 fresh=True
RX ch=2 id=0x1ABCDE extended=True payload=AC 10 20 seq=2 fresh=True
```

The simulated `AC` byte means **illustrative acknowledgment**, not a real CAN acknowledgment or a measured EtherCAT result. The simulated WKC and sequence numbers are not hardware measurements.

## Process-data mapping (intentionally fictional)

Four 24-byte slots form a 96-byte process image in each direction:

| Per-channel offset | Size | Meaning |
|---|---:|---|
| `0–3` | 4 bytes | Arbitration ID, big endian |
| `4` | 1 byte | Classical CAN data length: `0..8` |
| `5` | 1 byte | Flags: valid bit + extended ID bit |
| `6–13` | 8 bytes | CAN payload, zero-padded |
| `14–15` | 2 bytes | Illustrative sequence number, big endian |
| `16–23` | 8 bytes | Reserved (zero) |

This layout is **not claimed to match any EtherCAT-to-CAN adapter**. In actual equipment, PDO offsets and the semantics of a fresh CAN frame are defined by its firmware and ESI.

## Layout

```text
src/ethercat_can_demo/
  pdo.py           # CAN frames, PDO encoding and decoding, freshness detection
  mock_pysoem.py   # Pure Python offline master/slave stand-in
  workflow.py      # Mock-only PySOEM style lifecycle and WKC verification
demo.py            # Fast offline demo
tests/             # Offline unit tests
assets/            # Public-facing vector architecture illustration
docs/              # Portfolio, scope and evidence notes
```

## Why PySOEM is mentioned

PySOEM is a Python wrapper around the Simple Open EtherCAT Master (SOEM) library. The mock mirrors the names of several PySOEM APIs to explain **how an engineer would structure** a master/slave session. It deliberately **does not import PySOEM or open a real network interface**. Read the [official master API](https://pysoem.readthedocs.io/en/stable/master.html) for the actual interface. The mock is intentionally simplified and not behaviorally equivalent to SOEM.

This example does not guarantee real-time 1 ms cycles, handle physical E-stops, implement motor control, or validate PDO layouts against a device.

## Evidence and limitations

The included tests validate only the standalone Python sample. Any historical oscilloscope measurements from a separate project should be documented with **actual measurement conditions and provenance**; they must not be presented as tests of this mock repository. See [`docs/OSCILLOSCOPE_EVIDENCE_TEMPLATE.md`](docs/OSCILLOSCOPE_EVIDENCE_TEMPLATE.md).

## Historical CAN bus measurement evidence

Selected oscilloscope photographs from an earlier **real-hardware CAN integration/debugging project** are documented separately in [Historical CAN-Bus Oscilloscope Observations](docs/CAN_OSCILLOSCOPE_OBSERVATIONS.md). They illustrate real measurement work, **not** performance of this offline simulator. The displayed instrument frequencies are not asserted to be EtherCAT, CAN bitrate, or motor-control rates.

> Photographs are cropped to their oscilloscope displays. They are historical project observations, separate from this simulator.

| Repeated CAN activity (1.20 kHz instrument readout) | Repeated activity (546 Hz instrument readout) | Microsecond-scale pulse detail |
|---|---|---|
| ![CAN oscilloscope capture A](assets/historical-scope/capture-a-1p198khz.jpg) | ![CAN oscilloscope capture B](assets/historical-scope/capture-b-546hz.jpg) | ![CAN oscilloscope capture C](assets/historical-scope/capture-c-bit-pattern.jpg) |


## CI test verification

GitHub Actions runs the offline unit tests on Python 3.10, 3.12 and 3.13. You can review the current [CI results](https://github.com/donteatmint/ethercat-can-communication-demo/actions/workflows/tests.yml). The local test log is saved in [`assets/offline-test-results.txt`](assets/offline-test-results.txt).

## Rights and licensing

This repository was assembled as a new, self-contained demonstration and deliberately avoids device-specific code and parameters. This public sample is provided for portfolio review only. No open-source license is granted. Please do not copy or reuse the code as a production driver.