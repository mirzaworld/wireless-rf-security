# Fixed-Code 433 MHz Remote: Signal Analysis and Record-and-Replay Exposure
> Captured an over-the-air transmission from a fixed-code wireless doorbell remote with an SDR, decoded its on-off-keyed frame structure from the raw samples, and showed that the recorded signal could ring the receiver without the remote. The defensive takeaway: a fixed, unauthenticated code is replayable by design, so the fix belongs in the transmitter protocol (rolling or authenticated, time-bounded messages), backed by spectrum monitoring.

| | |
|---|---|
| **Domain** | Wireless security: RF signal analysis, record-and-replay exposure of 433 MHz remotes |
| **Environment** | Supervised lab bench: one PlutoSDR, one doorbell remote and receiver per three-person group; transmissions at close range under supervision |
| **Tools** | GNU Radio Companion (PlutoSDR Source and Sink, File Source and Sink, QT GUI Frequency Sink), Inspectrum, offline analysis of the recorded IQ files |
| **Frameworks** | NIST SP 800-53 Rev. 5: SC-5, SC-8, SC-12, SC-13, SC-40, SI-4, AU-6. No MITRE ATT&CK technique ID is cited in the source report, so none is added |

## Executive summary
A software-defined radio captured one doorbell remote and decoded it to a 24-bit fixed code. The code was identical across two separate presses and across all eight complete frames examined. Replaying the recording, and separately a frame rebuilt from the decoded structure, rang the receiver without the remote, and a supervisor witnessed both. A second transmission in the same lab carried a short message in unencrypted on-off keying and was recovered from the raw samples. The root weakness is the fixed code with no freshness or authentication, so the controls to deploy are rolling codes or authenticated, time-bounded messages, with spectrum monitoring for replay and jamming.

## Objectives & scope
- Identify the remote's operating frequency, modulation and frame structure from an over-the-air capture.
- Confirm the decoded code across repeated frames and separate presses.
- Test, under supervision, whether a recording and then a rebuilt frame can trigger the receiver without the remote.
- Characterise a second, reference transmission for the same class of weakness.
- Assess two replay countermeasures and their residual limits.

Scope was one remote and one receiver per group, with transmissions only at the group's own bell and frequency. The agreed transmit rules (short bounded bursts, own device only, high starting attenuation) define the intended scope. Where the recorded procedure departed from them, this is noted under Limitations and Lessons learned.

## Methodology
No command lines are used or reproduced. The work used GUI tools and offline checks on the recorded files.

1. **Frequency search.** Pressed the remote several times while watching a QT GUI Frequency Sink to locate the burst.
2. **Capture.** Recorded the receiver output at 2 Msps to a complex float32 file: 6,000,000 samples (3.0 s, 48 MB). The raw capture was kept unmodified for the later part of the lab.
3. **Inspection.** Used Inspectrum's amplitude and threshold views, with the symbol cursor set to 128 units and aligned to one frame.
4. **Decoding.** Converted pulse durations to bits and compared eight complete frames across three RF-activity trains and two separate presses.
5. **Record-and-replay.** Played the recording back through a PlutoSDR Sink under supervision at close range.
6. **Rebuilt frame.** Generated a frame from the decoded structure and transmitted it under the same supervision.
7. **Second transmission.** Measured the symbol timing of the reference transmission, located its repeated frames, checked twelve frames bit for bit, and decoded the payload.
8. **Countermeasure review.** Compared rolling codes and authenticated timestamps against the attacker capabilities that remain.

## Findings / Results

### Signal parameters
| Parameter | Observed |
|---|---|
| Operating frequency | Reported 433.92 MHz (matches the packaging and tuning). The display axis does not confirm it; see Limitations |
| Modulation | On-off keying (ASK). Pulse-width line coding: short and long HIGH intervals carry 0 and 1 |
| Timing unit | 368.875 µs per elementary unit (about 2.71 kBd), from the Inspectrum readout |
| Frame | 128 units: 24 data bits at 4 units each, plus a 32-unit sync interval |
| Frame repeat | 47.216 ms (Inspectrum); about 47.1 ms in offline frame spacing |
| Capture | 2 Msps, complex float32, 6,000,000 samples; three separated RF-activity trains per capture |
| Payload | 24-bit fixed code: a 20-bit address and a 4-bit command field. [withheld] |

| reference transmission | Observed |
|---|---|
| Modulation | On-off keying, about 1 ms per symbol (1,000 baud) |
| Frame | 224 symbols: 32-symbol alternating preamble, 128 payload bits (16 ASCII bytes), 32-symbol alternating trailer, 32-symbol silence |
| Repetition | 12 complete frames, zero bit disagreements |
| Payload | A 16-character ASCII message with a plaintext header followed by a short letter-substitution body. Header, key and recovered text [withheld] |

### Key results
1. **Fixed code.** Two separate presses decoded to the same 24-bit value, and all eight complete frames agreed. No changing counter was observed, so a captured frame remains valid.
2. **Record-and-replay worked.** Transmitting the captured waveform with no remote in use rang the bell at close range; a supervisor witnessed it. The transmit setting and the distance were not measured and are not reproduced.
3. **Rebuilt frame worked.** A frame rebuilt from the decoded structure, including the full sync interval, rang the bell from several metres (witnessed). A shortened reconstruction without the complete sync structure did not.
4. **Clear-text message.** The reference transmission was readable from the raw capture with no key. The payload is withheld.

### Evidence

![Group FFT view of the remote burst](assets/remote-spectrum-fft-peak.png)

Figure 1. GNU Radio QT GUI Frequency Sink view of the remote burst (group screenshot, cropped to the plot). The axis reads about 443 to 445 MHz, while the reported operating frequency is 433.92 MHz. The mismatch is unresolved (see Limitations).

![Offline capture overview](assets/doorbell-capture-envelope.png)

Figure 2. Offline analysis of the bell capture, not a GNU Radio screenshot. Top: three separated RF-activity trains in the 3.0 s recording. Bottom: amplitude of the first complete frame against the decoding threshold.

![Inspectrum timing readout](assets/inspectrum-symbol-timing.png)

Figure 3. Inspectrum timing readout of the bell capture (group screenshot, cropped to the Inspectrum window): 128 symbols selected over one frame, period 47.216 ms, symbol period 368.875 µs.

### Limitations
- **Absolute frequency unresolved.** The FFT axis reads about 443 to 445 MHz with the peak near 443.9 MHz, while the team reported 433.92 MHz. The difference of about 10 MHz was not resolved. Treat the reported frequency as unverified until the display configuration is confirmed.
- **No bell-specific capture screenshot.** The receiver flowgraph screenshot in the source shows the reference recording filename, so it is not a bell capture. It is not shipped because it carries local account and file-path details. The bell capture is evidenced by the raw file and the offline analysis.
- **Replay settings and distance.** The successful transmit settings are not recorded consistently in the source, and no separation distance was measured. The values are withheld.
- **Replay procedure deviation.** The replay flowgraph shows repeat enabled on the source, which conflicts with the agreed bounded-transmission rule. The finding stands as a record of what was configured.
- **Team roles and bell identifier** were not completed in the source report and are not reproduced.

## Detection & mitigation
The lab analysed two countermeasures. Both only work if the transmitter changes.

| Control | Addresses | Residual risk |
|---|---|---|
| Rolling codes with a receiver-side counter window | Reuse of an already accepted code, the identical-frame finding | Counter desynchronisation can lock out the legitimate user and needs a resync procedure. Capture-and-jam (RollJam-style) attacks still work |
| Authenticated, time-bounded messages (timestamp or counter under a shared-key MAC) | Replay outside a freshness window; edited timestamps | Depends on clock synchronisation and key protection. An attacker can still replay within the accepted window. An unsigned timestamp can simply be edited |
| Shared-key management | Key disclosure and rotation for the schemes above | Requires provisioning and a recovery path for lost or desynchronised devices |

**Detection (recommendations beyond the lab; not tested here)**
- **Duplicate-frame monitoring.** A fixed code repeats exactly across separate bursts, so a monitor holding recent frame values can flag exact repeats. Every legitimate press also repeats, so this alert shows the device uses a fixed code. It does not stop replay on its own; the protocol change does.
- **Burst baselines.** Record the normal count, timing and duration of bursts per device. Alert on bursts outside the baseline, on continuous transmission, and on activity at the remote's frequency with no matching press.
- **Spectrum monitoring** in the 433 MHz band to catch replay and jamming, with accepted and rejected frames logged and reviewed.

**Mitigation, in priority order**
1. Replace the fixed code with a rolling-code or challenge-response scheme, with a limit on resynchronisation.
2. Authenticate each message with a MAC and bound its freshness. Do not rely on freshness alone.
3. Protect keys: unique per device, held in secure storage, and rotated after loss or resynchronisation.
4. Monitor spectrum and review logs for duplicates and jamming, with a defined response.
5. Accept that interference and denial of service remain possible; cryptography does not prevent them.

### Framework alignment
| NIST SP 800-53 Rev. 5 | Where it applies in this lab |
|---|---|
| SC-5 Denial-of-service protection | Radio interference and jamming remain possible after rolling codes or authenticated frames |
| SC-8 Transmission confidentiality and integrity | The reference message was readable in the clear; timestamped frames need integrity protection |
| SC-12 Cryptographic key establishment and management | Shared keys for rolling-code or MAC schemes, and their resynchronisation |
| SC-13 Cryptographic protection | Authenticated frames (MAC over a counter or timestamp) |
| SC-40 Wireless Link Protection | The RF link itself: protection against interference and unauthorised reuse |
| SI-4 System Monitoring | Spectrum monitoring and baselines of burst activity |
| AU-6 Audit Record Review, Analysis, and Reporting | Review of accepted and rejected frames for duplicates |

## Lessons learned
- **A fixed code is replayable by construction.** A receiver cannot tell the owner's press from a recording of it. The fix belongs in the transmitter's protocol.
- **Decoding is enough.** Once the frame structure is known, the attacker needs neither the original device nor the original recording. The rebuilt frame showed this.
- **Freshness and authentication are different controls.** An unsigned timestamp can be edited, and a fresh but unauthenticated message is still forgeable.
- **Obscurity is not confidentiality.** The second transmission was readable from raw samples, and its letter-substitution body gave no real protection.
- **Lab safety is part of the control set.** Supervised tests should use non-repeating playback, start at high attenuation, and record the settings that actually worked. One replay record shows repeat enabled, which must not recur.

## Skills demonstrated
RF signal analysis, on-off keying and pulse-width decoding, SDR capture with GNU Radio and PlutoSDR, Inspectrum, IQ file analysis, record-and-replay exposure, fixed-code versus rolling-code analysis, authenticated-frame design, replay and freshness controls, spectrum monitoring, NIST SP 800-53 mapping, evidence-led technical writing.

## Artifacts
- `README.md`: this lab report.
- `assets/remote-spectrum-fft-peak.png`: group FFT view of the remote burst, cropped to the plot (Figure 1).
- `assets/doorbell-capture-envelope.png`: offline capture overview, downscaled to 1600 px wide (Figure 2).
- `assets/inspectrum-symbol-timing.png`: Inspectrum timing readout, cropped to the window and downscaled to 1600 px wide (Figure 3).
- Raw IQ captures (about 48 MB each), decoded-bit figures, the flowgraph screenshots and the reference waveform figure are withheld. The raw captures are available on request.
