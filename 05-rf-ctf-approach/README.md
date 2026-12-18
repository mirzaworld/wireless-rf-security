# Mock RF CTF: Approach and Defender Takeaways
> Five-challenge mock capture-the-flag across software-defined radio, recorded-signal analysis and WEP-protected Wi-Fi. For each challenge this write-up records the approach, what the signal or protocol revealed, and what a defender would change. Flags, keys and solver code are withheld.

| | |
|---|---|
| **Domain** | Wireless and RF security: software-defined radio, signal analysis, 802.11 protocol analysis |
| **Environment** | macOS lab workstation; remote challenge station; recordings and an offline capture supplied for the challenge |
| **Tools** | GNU Radio Companion, Inspectrum, Python (NumPy, Matplotlib), Wireshark, Aircrack-ng |
| **Frameworks** | MITRE ATT&CK T1040, T1600.001, T0814 (closest fit) / NIST SP 800-53 Rev. 5 SC-5, SC-8, SC-13, SC-40, IA-3, IA-5, SI-4, SI-10 |

## Objective
Choose the right analysis method for each signal or protocol, obtain the flag for each challenge, and document the reasoning well enough that a defender could reproduce the observation and act on it. The five challenges are grouped here by evidence type: two transmit-to-station challenges, two recorded-signal challenges and one offline 802.11 capture.

## Scope and evidence
- All work ran on a macOS lab workstation against a remote challenge station and against recordings and a capture supplied for the challenge. No operational system was accessed.
- Three screenshots are included, each cropped to its analysis window so that menu bars, file paths, account names and unrelated windows are removed. The others are withheld because they show a flag, a key or a decoded value.
- The source report notes that its screenshots evidence the analysis but are not independent proof that every submission was accepted. It also discloses that AI assistance was used to explain the challenges, troubleshoot configurations, write simple analysis scripts and organise the report.
- Solver scripts, command lines, station addresses, recovered keys, decoded payloads and final answers are not reproduced. Each final answer is shown as [withheld].

## Challenge write-ups

## 1. First Transmission
**Objective.** Produce a transmission in software that the remote station can receive and decode, and that it will acknowledge with the challenge result.

**Approach (high level).** The station published its signal parameters on its challenge page. A waveform was generated in Python: the message bits were mapped to two amplitude levels over a fixed carrier, sampled at the published rate and written as raw sample data. The file was then submitted to the station's upload interface, which validated and decoded it.

**Observation.** The station checked the file format, bit length, carrier, amplitude levels and decoded message before responding. The challenge tested whether the transmitter matched the published physical-layer parameters exactly. The only failure in the session was a local filename error.

**Result:** [withheld]

**Defender takeaway.** Publishing modulation parameters is not a control. A receiver that accepts raw, externally supplied waveforms and treats a correctly formed signal as authentic will act on anyone who can reproduce the format. Require a keyed message-authentication code or signature over the decoded payload, validate every field (format, length, level ranges) before processing, protect the upload path with TLS and sender authentication, and log rejected or unusual submissions.
Controls: SI-10, IA-3, IA-9, SC-8, AU-6.

## 2. Over the Air
**Objective.** Transmit recorded narrowband FM audio through a simulated software-defined radio so that the remote station receives it on its listening channel.

**Approach (high level).** A GNU Radio Companion flowgraph connected an audio file source to a narrowband FM transmitter and then to a simulated SDR sink. The station required narrowband rather than wideband FM. The transmit frequency variable was compared against the station's listening channel, and the spectrum was inspected before and after the correction. Repeat playback was enabled so the station heard the audio continuously.

**Observation.** The first flowgraph placed the signal on a channel slightly off the station's, so the receiver could not match it. After the offset was corrected and the flowgraph restarted, the receiver-side spectrum showed the signal on the target channel, and the station confirmed reception.

![Figure 1. Receiver-side spectrum after the transmit channel was corrected; the signal sits on the station's listening channel. Cropped to the plot window.](assets/over-the-air-receiver-spectrum.png)

**Result:** [withheld]

**Defender takeaway.** A fixed, documented channel with no check on what is actually transmitted is easy to occupy or imitate. A mismatch in frequency or modulation shows on a spectrum analyser long before application traffic fails, so a defender should baseline each channel's centre frequency, occupied bandwidth and modulation and alert on deviation. Wireless link protection (SC-40), spectrum monitoring (SI-4) and a configuration baseline for permitted modulation and bandwidth (CM-6) cover this class. Audio carried over an RF link in the clear needs cryptographic protection (SC-8, SC-13) if confidentiality matters.

## 3. Fan Club
**Objective.** Recover the command carried by a recorded, unencrypted remote-control transmission, read from a sample file at its stated sample rate.

**Approach (high level).** The recording was opened in Inspectrum at the stated sample rate and a transmission was located. The carrier was either on or off, so the signal was treated as on-off keying in which the duration of each active pulse carries the data. Time cursors measured the pulse durations. The samples were then processed in Python (magnitude, smoothing, amplitude threshold, classification of each pulse by duration) and the decoded frame was printed.

**Observation.** The transmission uses two distinct active-pulse durations inside a short, fixed-length frame. The frame is sent in the clear with no challenge, counter or signature, so decoding needed no key material. Once the pulse structure was visible in the spectrogram, the decode was mechanical. The only protection the protocol offered was that the signal was hard to read, and that protection did not hold.

![Figure 2. Inspectrum view of a recorded remote-control transmission at the stated sample rate, with time cursors on pulse durations. Cropped to the analysis window.](assets/fan-club-inspectrum-pulse-timing.png)

**Result:** [withheld]

**Defender takeaway.** A remote that sends the same unauthenticated frame on every press can be recorded and replayed by anyone with a receiver. Defences are rolling codes or challenge-response with a per-message nonce or counter (IA-3, SC-13, SC-23), encryption of the command payload (SC-8, SC-13), and monitoring for repeated identical frames or unexpected retransmissions (SI-4). Obscuring the modulation or timing does not protect the command, because a passive receiver with a recording tool exposes it.
ATT&CK: T1040 (Network Sniffing), closest fit for passive capture of cleartext RF. ATT&CK has no RF-specific technique.

## 4. Name That Jammer
**Objective.** Classify four recordings of the same band by jamming type (no jammer, barrage, partial-band or continuous-wave). The challenge result is a sequence in a fixed order.

**Approach (high level).** Each recording was read as complex samples at the same rate and plotted as a power spectral density with a common FFT length and vertical scale, using NumPy and Matplotlib. The same recordings were checked in GNU Radio Companion with a frequency sink. Each recording was classified by the shape of the noise floor around the legitimate signal.

**Observation.** The four recordings separated cleanly on common axes. One had its noise floor raised across the whole displayed band; one contained only the legitimate signal over a low floor; one had interference confined to a sub-band; and one had a single narrow tone in addition to the signal. Plotting on common axes made these differences easier to see than inspecting each file in isolation.

![Figure 3. Power spectral density of the four recordings on a common scale (NumPy and Matplotlib). Cropped to the plot window.](assets/name-that-jammer-psd-comparison.png)

**Result:** [withheld]

**Defender takeaway.** Jamming is a physical-layer denial of service. Spectrum monitoring can detect it well before application-level failures appear, and the spectral shape indicates the class of jammer: a broadband rise points to a wideband jammer, a sub-band rise to a partial-band jammer and a narrow tone to a continuous-wave jammer. Defences are frequency hopping or direct-sequence spread spectrum to survive narrowband interference (SC-40, SC-5), continuous sensing against a baseline noise floor (SI-4), and an incident playbook keyed to the jamming type (IR-4).
ATT&CK: T0814 (Denial of Service, ICS), closest fit. The Mobile technique T1464 is not used because this link is not a mobile device network.

## 5. Back Office
**Objective.** From an offline 802.11 capture, identify the access point, establish why its data frames were unreadable, and recover the application data needed for the flag.

**Approach (high level).** Beacon frames identified the network. A display filter for protected frames confirmed that the data frames were encrypted and exposed WEP parameters. Aircrack-ng ran offline key recovery against the captured frames. The recovered key was entered into Wireshark's 802.11 decryption settings, and the decrypted HTTP stream was followed to the application data.

**Observation.** The network used WEP, a legacy scheme, and its key was recovered from the capture alone, without credentials or access to the network. Once the frames were decrypted, the file-server exchange was readable as plaintext HTTP. Wi-Fi encryption protected the air link, but the application layer added no protection of its own.

**Result:** [withheld]

**Defender takeaway.** WEP should be retired. Its static key, short initialisation vectors and weak integrity check allow key recovery from captured traffic, so any WEP network should be treated as readable by a capable attacker. Move to WPA3-SAE or, where WPA3 is unavailable, WPA2 with a long random passphrase managed under IA-5. Enable Protected Management Frames (802.11w) so that forged deauthentication frames, which attackers use to force traffic for capture, are rejected (SC-8, SC-40). Use TLS for application data so that a link compromise does not expose content (SC-8(1)). Inventory access point security modes and alert on legacy configurations (CM-8, CM-6, SI-4).
ATT&CK: T1040 (Network Sniffing) for capture of the frames; T1600.001 (Reduce Key Space, under Weaken Encryption) as the closest fit for WEP.

## Weakness classes and defender responses

| Weakness class | Seen in | Defender response | NIST SP 800-53 Rev. 5 |
|---|---|---|---|
| Unauthenticated or unvalidated remote input | 1, 2 | Authenticate the sender, validate every field, protect the upload path | IA-3, IA-9, SI-10, SC-8 |
| Fixed, replayable remote codes | 3 | Rolling codes or challenge-response with an anti-replay counter | IA-3, SC-13, SC-23 |
| Unencrypted remote control or application data | 3, 5 | Encrypt commands and payloads, and do not rely on the link layer alone | SC-8, SC-8(1), SC-13 |
| Weak physical-layer obscurity (fixed channel, documented modulation) | 2, 3 | Do not rely on it; baseline and monitor the RF environment | SC-40, SI-4, CM-6 |
| Jamming and narrowband interference | 4 | Spread spectrum or hopping, spectrum monitoring, jamming playbook | SC-5, SC-40, SI-4, IR-4 |
| Legacy Wi-Fi encryption (WEP) | 5 | Retire WEP; WPA3-SAE; Protected Management Frames; passphrase management | AC-18(1), SC-13, IA-5, SC-8 |
| Unknown or misconfigured wireless devices | 5 | Track access point security modes; alert on legacy settings | CM-8, CM-6, SI-4 |

## Framework mapping

| MITRE ATT&CK | NIST SP 800-53 Rev. 5 | Where it shows in the challenges |
|---|---|---|
| T1040 Network Sniffing (closest fit for RF capture) | SC-8, SC-13 | Fan Club (recorded remote command); Back Office (captured 802.11 frames) |
| T1600.001 Reduce Key Space, under T1600 Weaken Encryption (closest fit) | SC-13, IA-5 | Back Office (legacy WEP) |
| T0814 Denial of Service, ICS (closest fit for RF jamming) | SC-5, SC-40 | Name That Jammer |

## Lessons learned
- Most of the work was measurement: matching the transmitter's parameters to the receiver's, and reading pulse timing or spectral shape. A defender needs the same baseline to notice a change.
- A parameter mismatch is the first failure mode, and it is silent. A small frequency offset or the wrong modulation mode stops a link without any error on the sender's side. A configuration baseline gives the operator the same expected profile the attacker had to discover.
- Hidden is not secure. Published parameters, a fixed channel and unauthenticated commands gave no protection, because each depended on the signal being hard to read.
- Encryption has to sit at the layer that carries the data. WEP protected the air link, but the application traffic inside it was plaintext.
- Record evidence honestly. Screenshots show analysis steps; proof of submission needs the platform's own acceptance record, which the source report did not capture for every challenge.

## Skills demonstrated
Software-defined radio flowgraph design (GNU Radio Companion), RF signal analysis (Inspectrum, spectral and pulse-timing analysis), Python signal processing (NumPy, Matplotlib), jamming classification, replay-risk assessment, 802.11 protocol analysis (Wireshark), legacy Wi-Fi encryption assessment (Aircrack-ng), defender-side control mapping (NIST SP 800-53 Rev. 5, MITRE ATT&CK), technical write-up.

## Artifacts
- `README.md`: this write-up.
- `assets/over-the-air-receiver-spectrum.png`: Figure 1, receiver-side spectrum after the transmit channel was corrected.
- `assets/fan-club-inspectrum-pulse-timing.png`: Figure 2, Inspectrum view of a recorded remote-control transmission with time cursors on pulse durations.
- `assets/name-that-jammer-psd-comparison.png`: Figure 3, power spectral density of the four recordings on a common scale.
- Withheld: recordings and captures, starter flowgraphs and scripts, station and challenge-platform screenshots, and every page showing a flag, a key or a decoded value.
