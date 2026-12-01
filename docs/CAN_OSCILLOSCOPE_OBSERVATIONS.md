# Historical CAN-Bus Oscilloscope Observations

> **Provenance and scope.** These captures were taken during an earlier real-hardware CAN integration/debugging activity, **not** during the execution of the public, hardware-free EtherCAT-to-CAN simulator. The contributor identifies the probed signal(s) as **CAN-H / CAN-L**. The screenshots show **one enabled oscilloscope channel (CH1)**; the exact probe location, reference/ground connection and whether each capture is CAN-H or CAN-L are not documented. The screenshots alone do not establish differential measurement, message decoding, CAN bus bitrate, EtherCAT cycle frequency, or motor feedback throughput.

## Selected captures

### A. Repeated activity — automatic reading about 1.20 kHz

![Historical capture A](../assets/historical-scope/capture-a-1p198khz.jpg)

- Source image: `IMG_3618.jpeg`, screen date **2026-05-29**.
- Displayed CH1 automatic **period 834.96 µs**, **frequency 1.1976 kHz**.
- Horizontal scale: **1.00 ms/div**.
- Interpretation: a sequence of roughly repeated **CAN-line activity bursts** is visible. The automatic period may be calculated from an edge or pulse pattern; it is **not independently verified as a per-message interval, EtherCAT cycle, or per-motor command frequency**.
- A separate cursor measurement shows ΔX ≈ **6.33 ms**; this refers to the cursor spacing and should not be conflated with the automatic period.

### B. Repeated activity — automatic reading about 546 Hz

![Historical capture B](../assets/historical-scope/capture-b-546hz.jpg)

- Source image: `IMG_3619.jpeg`, screen date **2026-05-29**.
- Displayed CH1 automatic **period 1.8310 ms**, **frequency 546.13 Hz**.
- Horizontal scale: **2.00 ms/div**.
- Interpretation: repeated bus activity is visible across the trace. As above, the automatic measurement is **not proof** of a specific control-loop or message rate without knowing the trigger, test conditions, decoded frame boundaries and test signal.

### C. Microsecond-scale CAN-line pulse pattern

![Historical capture C](../assets/historical-scope/capture-c-bit-pattern.jpg)

- Source image: `IMG_3605.jpeg`, screen date **2026-05-27**.
- Horizontal scale: **20.00 µs/div**.
- Displayed automatic CH1 period **2.0000 µs** and frequency **500.00 kHz**.
- Interpretation: the image shows short transitions within a burst of bus activity. **500 kHz is the instrument's selected automatic pulse-period reading, not a verified CAN bus bitrate.** Bit timing must be established from a correctly captured and decoded frame with the signal/probe setup known.

## What these images support

- Real oscilloscope-based observation of CAN-line activity in a historical hardware project.
- Practical experience changing timebase and examining both burst intervals and microsecond-scale transitions.
- Using measurement readouts as starting points for diagnosing periodic traffic.

## What they do **not** support on their own

- Claims of **1 ms EtherCAT cycle**, **270 Hz per motor**, **12-axis synchronization**, **1 Mbps CAN bitrate**, or a particular throughput / latency specification.
- Proof that the public mock simulator ran on real EtherCAT hardware.
- A calibrated differential CAN-H-minus-CAN-L voltage, because only CH1 is displayed and probe topology is unknown.

## Suggested follow-up if laboratory records become available

Document probe point (CAN-H versus CAN-L), ground/reference, termination, bit-rate configuration, node count, capture trigger, whether the bus was idle or loaded, and a CAN decoder trace with arbitration ID and timestamps. Only then assign an application-level message rate to any visible pattern.

## Publication note

These are historical project photographs. These captures are shared with the contributor’s approval for portfolio display. Avoid inferring any organization or individual from the instruments or background reflections. The photographs were cropped to emphasize the instrument display and minimize surroundings; the waveform and displayed measurement values were not retouched. Images were re-encoded without camera EXIF metadata.
