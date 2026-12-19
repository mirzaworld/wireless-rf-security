# RF and Wi-Fi Capture the Flag: 15 of 16 Challenges in a Timed Session

**Result:** 15 of 16 challenges solved in an 85-minute timed event. The first flag was accepted at 12:02 and the last at 1:13. Every solve was backed by a full-screen proof-of-work screenshot taken at the moment of acceptance, showing the tool output, the accepted flag and the system clock.

The challenges covered live transmission to remote radio stations, decoding recorded signals, spread-spectrum and jamming calculations, and Wi-Fi capture analysis. The approach for each one is below, with the defender's takeaway. No flags, keys or passphrases are published. The author's solver scripts are in [`scripts/`](scripts/); station identifiers and hard-coded answers were taken out, and the flag prefix is a placeholder.

## Approach by challenge

### Live stations: transmitting with an SDR into a remote receiver
| Challenge | What it took | Defender takeaway |
|---|---|---|
| Ring Again | Configured a GNU Radio transmit flowgraph with the station's address, code and frequency, so a remote 433.92 MHz doorbell receiver accepted a forged ring | A receiver that accepts any correctly formatted packet trusts whoever can transmit. It needs authentication, not just a format check |
| Rolling Door | Decoded every 28-bit code in a recorded remote capture, saw that each new code was simply the previous one plus one, and built the next valid code. Did this two ways: generated a fresh on-off-keyed packet, and edited the real recording so its last bit changed, which keeps the genuine transmitter's RF characteristics | A "rolling" code that is only a counter is predictable. Real rolling codes need a keyed cryptographic function (an HMAC or block cipher over the counter) and a receiver-side window |
| Spread It | Spread an ASCII message with the station's spreading code (BPSK, one bit per code period, oversampled per chip) and transmitted it, so the station could despread and decode it | Spread spectrum hides a signal but does not authenticate it. Anyone who has the code can speak on the link |
| Fresh Word | Wrote a live receiver. It re-read a growing capture every second, used an FM discriminator to demodulate frequency-shift keying, searched for bit and byte alignment, and pulled out the station's current word, which changed every few seconds | Time-limited tokens only work if they cannot be read off the air. Short-lived tokens sent in the clear are replayable within their window |
| Jam It | Placed a narrowband jammer on the station's 915 MHz link with enough power inside the channel to bring the link down, while staying under the station's out-of-channel power limit | Targeted in-channel jamming beats crude wideband noise at lower power. Detect it with noise-floor baselines and per-channel power alarms |
| Narrow Escape | Found the station's exact frequency from a scan capture: FFT, then the peak offset added to the 915 MHz centre frequency | A narrowband link is found in seconds. Frequency is not a secret |

### Recorded signals: decoding without the transmitter
| Challenge | What it took | Defender takeaway |
|---|---|---|
| Two Remotes | Smoothed the amplitude envelope, isolated one doorbell packet among two transmitters, measured pulse widths and classed long and short pulses as 1 and 0 (pulse-width on-off keying) | Fixed-code remotes give away their whole credential in one capture |
| Pick a Code | Coherently demodulated a BPSK signal, then correlated it against each candidate spreading code. Only the correct code produced readable ASCII | Spreading codes must be secret and long. A short candidate list falls to trying each one |
| Mixed Signals | Faced with an unknown modulation and an unknown bit rate, demodulated against the carrier and tried each bit length that divides the file evenly until valid text appeared. Identified the modulation as BPSK and recovered the bit rate | Blind demodulation is a solved problem; hiding parameters is not protection |
| Radio Husky | Shifted a wideband 768 kS/s capture by the station offset, decimated, FM-demodulated and resampled to audio to identify the broadcast station | Wideband SDR capture lets one recording be tuned again and again afterwards |
| Jammer Report | Measured clean and jammed captures, worked out jammer power as total power minus signal power, and reported the jammer-to-signal ratio in dB, with power-spectral-density plots for the report | Jamming should be reported as a measured J/S ratio, not as "interference" |

### Calculations
| Challenge | What it took |
|---|---|
| Processing Gain | Processing gain = 10·log₁₀(chip rate ÷ bit rate) = 10·log₁₀(2,000,000 ÷ 1,000) ≈ 33.0 dB. With 9 dB Eb/N₀ needed to decode, the maximum tolerable jammer-to-signal ratio is about 24.0 dB |

### Wi-Fi captures
| Challenge | What it took | Defender takeaway |
|---|---|---|
| Hidden Network | Found the hidden network's name in a management frame in which the access point or a client named it, even though the beacons were blank | Hiding the network name is not a control. Clients and access points reveal it in probe and association traffic |
| Who Kicked Me | Traced the forged deauthentication frames to their transmitter and identified the attacking adapter by its vendor prefix and the probe requests it also sent | Use Protected Management Frames (802.11w, mandatory in WPA3) and wireless intrusion detection for deauthentication floods |
| Guest Network | Recovered a weak WPA2-Personal passphrase by dictionary attack on the captured handshake, then decrypted the CCMP traffic in Wireshark and read the captive-portal page | A guessable passphrase protects nothing. Use long random passphrases or WPA3-SAE, and client isolation on guest networks |

**Not solved:** Find the Bell (receive and decode a station's doorbell signal) was unfinished when submissions closed.

## Scripts
| Script | Challenge |
|---|---|
| `two_remotes.py` | Two Remotes |
| `rolling.py`, `rolling_fix.py` | Rolling Door (synthesised packet; edited recording) |
| `spread.py` | Spread It |
| `fresh.py` | Fresh Word |
| `narrow.py` | Narrow Escape |
| `pick.py` | Pick a Code |
| `mixed.py` | Mixed Signals |
| `husky.py` | Radio Husky |
| `report.py` | Jammer Report |

They were written under time pressure for one-off captures, so sample offsets and thresholds are hard-coded to those files.

## Tools
GNU Radio Companion with a PlutoSDR-style transmit chain, Python (NumPy, SciPy, Matplotlib), Wireshark, aircrack-ng.

## Frameworks
MITRE ATT&CK T1040 (network sniffing), T1110.002 (password cracking), T1499 (endpoint denial of service); MITRE ATT&CK for ICS T0814 (denial of service), T0855 (unauthorized command message); NIST SP 800-53 SC-5, SC-8, SC-13, SC-40, IA-3, IA-5, SI-4.

## What is not published
Flags, the cracked passphrase, station identifiers, the challenge files, the organisers' starter flowgraphs and the proof screenshots, which show flags and local file paths.
