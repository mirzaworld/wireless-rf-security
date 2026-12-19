# Wireless and RF Security Labs: Defensive Analysis of Radio, Wi-Fi and Jamming Attacks
Five lab write-ups and a timed capture-the-flag result that show how each radio and Wi-Fi weakness looked from the defender's side: what an observer could see over the air, how it was measured, and which controls stop it.

**Author:** Mirza Saad Ali Baig

## Highlights
- Measured a direct-sequence spread-spectrum (DSSS) signal about 9 dB below the noise floor, showed that a 10-chip spreading code falls to exhaustive search in under a second, and mapped the fix to long, secret, rotated codes managed as key material (SC-12, SC-13).
- Measured an FM test link degrading at a jammer-to-signal ratio of -4.5 dB and going silent at 7.5 dB, the most effective of three jammer types tested; mapped noise-floor alarms and spread-spectrum controls to SI-4 and SC-40.
- Decoded a fixed-code 433 MHz doorbell remote from raw SDR captures, showed that a recording could trigger the receiver without the remote, and mapped rolling codes and authenticated, time-bounded messages to SC-8 and SC-13 with their residual risks.
- Assessed a legacy WEP printer network and a WPA2-Personal customer network from offline captures: found passphrase material exposed through a print job, separated a 22-frame forged deauthentication burst from a genuine client departure, and recommended WPA3-SAE with Protected Management Frames required (T1040, T1110.002, IA-5).
- Solved 15 of 16 challenges in a timed 85-minute RF and Wi-Fi capture-the-flag final: forged a predictable rolling code, despread DSSS by code correlation, blind-demodulated an unknown BPSK signal, jammed a live link in-channel under a power limit, and cracked and decrypted a WPA2 guest network.
- Mapped a mock RF capture-the-flag to defender controls across five challenge classes (fixed replayable codes, unauthenticated remote input, WEP, jamming) without reproducing any flag, key or solver code.

## Projects
| # | Project | Focus | Key tools | Frameworks |
|---|---------|-------|-----------|------------|
| 01 | [SDR fundamentals: modulation, spread spectrum and signal capture](01-sdr-fundamentals-signal-capture/) | Modulation identification, DSSS processing gain, receive-only FM and ADS-B capture | Python, NumPy, GNU Radio Companion, PlutoSDR | MITRE ATT&CK T1600.001, T1040 / NIST SP 800-53 SC-40, SC-5, SC-8, SC-13, SI-4 |
| 02 | [RF jamming link analysis](02-rf-jamming-link-analysis/) | Jamming threshold and recovery of an FM test link, defender's view | GNU Radio Companion, PlutoSDR, spectrum display | MITRE ATT&CK for ICS T0814 / NIST SP 800-53 SC-5, SC-5(2), SC-40, SI-4, CP-10 |
| 03 | [Fixed-code 433 MHz remote: signal analysis and replay exposure](03-fixed-code-rf-replay-analysis/) | On-off-keyed decoding of a fixed-code 433 MHz remote; replay exposure and countermeasures | GNU Radio Companion, PlutoSDR, Inspectrum | NIST SP 800-53 SC-5, SC-8, SC-12, SC-13, SC-40, SI-4, AU-6 |
| 04 | [Cafe Wi-Fi WPA2-PSK assessment](04-cafe-wifi-wpa2-assessment/) | WEP and WPA2-Personal offline analysis, deauthentication spoofing triage, KRACK background | Wireshark, aircrack-ng | MITRE ATT&CK T1040, T1110.002, T1499 / NIST SP 800-53 IA-5, IA-5(1), SC-13, SC-8, AC-18, AC-18(1), SI-4 |
| 05 | [Mock RF CTF: approach and defender takeaways](05-rf-ctf-approach/) | SDR transmit, recorded-signal decoding, jamming classification, WEP capture | GNU Radio Companion, Inspectrum, NumPy, Matplotlib, Wireshark, Aircrack-ng | MITRE ATT&CK T1040, T1600.001, T0814 (closest fit) / NIST SP 800-53 SC-5, SC-8, SC-13, SC-40, IA-3, IA-5, SI-4, SI-10 |
| 06 | [Final RF and Wi-Fi CTF: 15 of 16 solved](06-final-rf-wifi-ctf/) | Live SDR transmission to remote stations, rolling-code forgery, DSSS, blind demodulation, jamming, WPA2 cracking | GNU Radio Companion, Python (NumPy, SciPy), Wireshark, aircrack-ng | MITRE ATT&CK T1040, T1110.002; ATT&CK for ICS T0814, T0855 / NIST SP 800-53 SC-5, SC-8, SC-13, SC-40, IA-5 |

Each project folder contains a `README.md` (the lab write-up), an `assets/` folder for evidence figures where they could be cleared for publication, and, where relevant, sanitised `configs/` containing receive-only flowgraphs.

## Skills demonstrated
- **Attack-path understanding (for detection):** RF jamming threshold testing, record-and-replay exposure of a fixed-code remote (described, not reproduced), offline WEP and WPA2 passphrase testing, forged management-frame analysis, CTF-style signal analysis
- **Detection and monitoring:** spectrum monitoring and noise-floor baselines, duplicate-frame and burst-baseline detection, deauthentication flood alerts, rogue AP and 4-way handshake anomaly monitoring, correlation-based detection of spread signals
- **RF and SDR:** GNU Radio Companion receive-side flowgraphs, PlutoSDR, Inspectrum, FFT and power-spectral-density analysis, on-off keying, FSK, PSK, DSSS, ADS-B framing and integrity limits
- **Wi-Fi security:** WEP and WPA2-Personal assessment, 4-way handshake, 802.11 management frames, Protected Management Frames (802.11w), WPA3-SAE, KRACK background
- **Governance and frameworks (GRC):** NIST SP 800-53 Rev. 5 control mapping, MITRE ATT&CK (Enterprise and ICS) mapping, risk-ranked remediation
- **Reporting:** precise, evidence-backed write-ups with figure captions, limitations stated, and sensitive values redacted

## Ethics & scope
All testing was performed in isolated lab environments, on the group's own devices in the lab's assigned radio band, or on authorised targets within authorised training environments. Transmissions were short and at close range, and where the lab handout required supervision, they were made under instructor supervision. No unauthorised systems were accessed. Attack commands, scripts, payloads, wordlists, keys, passphrases, flags and decoded messages are not reproduced; each write-up describes attack steps at a high level and focuses on detection and mitigation. Raw IQ captures and over-the-air recordings are excluded by default. The largest capture (about 48 MB) is available on request.

## Use
Shared for professional evaluation. All rights reserved; see [LICENSE](LICENSE).
