# SDR Fundamentals: Modulation, Spread Spectrum and Signal Capture
> Three hands-on studies: digital modulation and direct-sequence spreading in Python, then PlutoSDR capture of FM broadcast, a paired audio link and ADS-B. Each asks the same question: what can an observer see over the air, what does it reveal, and which control changes that.

| | |
|---|---|
| **Domain** | Wireless security: RF physical layer, modulation, spread spectrum, ADS-B surveillance |
| **Environment** | Modulation and DSSS: Python 3 on offline sample files, no radio hardware. SDR reception: PlutoSDR with GNU Radio 3.10.12.0 (a macOS install for ADS-B, a Windows install for the FM and paired-link captures) |
| **Tools** | Python 3, NumPy, Matplotlib, Jupyter; GNU Radio Companion with the PlutoSDR source, WBFM receiver, ADS-B framer, demodulator and decoder blocks; Flightradar24 for one cross-check |
| **Frameworks** | MITRE ATT&CK T1600.001 (Weaken Encryption: Reduce Key Space), T1040 (Network Sniffing, closest Enterprise analogue) / NIST SP 800-53 Rev. 5 SC-40 (with enhancements 1 and 2), SC-5, SC-8, SC-12, SC-13, SI-4, SI-7 |

## Executive summary
Three labs took the work from modulation theory to live radio. The Python labs showed that a passive observer can identify the modulation family of a simple link from one spectrum view, and that a direct-sequence link sitting about 9 dB below the noise floor can be recovered by a receiver that holds the code. The PlutoSDR lab showed that broadcast FM, an unencrypted paired audio link and ADS-B are all readable by any receiver in range, and that the ADS-B CRC confirms that bits arrived intact but not who sent them. The defensive takeaways are to assume the waveform is public, protect content and message origin above the radio layer, use long and secret spreading codes, and monitor the spectrum in ways that do not depend on a power threshold alone.

## Objectives and scope
- **Digital modulation:** build ASK, FSK and PSK transmitters and receivers in Python, identify the modulation of a received file from its spectrum, and decode a receiver-test file.
- **Spread spectrum:** build a direct-sequence spread-spectrum (DSSS) link, measure its processing gain, and relate code length to jamming margin.
- **SDR reception:** set up the PlutoSDR in GNU Radio, receive FM broadcast, run a paired audio link after an occupancy check, and capture ADS-B packets.

Scope boundaries: The modulation and spread-spectrum work used supplied sample files and never touched radio hardware. FM and ADS-B reception were receive-only. Transmission happened only in the paired audio link, on an agreed frequency pair. Decoded message content, aircraft identifiers, precise positions and teammate names are not reproduced.

## Lab setup
| Study | Hardware | Software | Signal under test |
|---|---|---|---|
| Digital modulation | None (supplied sample files) | Python 3, NumPy, Matplotlib, Jupyter | Simulated ASK, FSK and PSK waveforms with a 50 Hz carrier, plus a receiver-test file |
| Spread spectrum | None (supplied sample files) | Python 3, NumPy, Matplotlib, Jupyter | BPSK carrying a message multiplied by a 10-chip pseudo-random code, over a channel set to -30 dB SNR |
| FM broadcast | PlutoSDR | GNU Radio Companion 3.10.12.0 | Commercial FM broadcast at 104.9 MHz, sampled at 2.4 MS/s |
| Paired audio link | PlutoSDR, paired with a second group | GNU Radio Companion | Analog audio link: 910 MHz transmit, 905 MHz receive |
| ADS-B | PlutoSDR (IIO network address 192.168.2.1) | GNU Radio Companion with ADS-B blocks | ADS-B at 1090 MHz, 4 MS/s, manual gain 70, detection threshold 150 u |

## Findings by lab

### Digital modulation (ASK, FSK, PSK)
**What was done.** The Python transmitter maps each text character to 8 bits and each bit to 100 samples of a sine wave. ASK changes the amplitude, FSK changes the tone frequency and PSK changes the phase. The receiver cuts the waveform into bit-length blocks and decides each one: an energy threshold for ASK, a comparison of the two tone strengths for FSK, and a correlation with a reference sine for PSK. Phase-keyed content needed a phase search, and a file with a shifted carrier needed a joint frequency and phase search.

**What was observed.**
- In the receiver test, a whole-file FFT showed two peaks of similar height, at 20 Hz (bit 0) and 40 Hz (bit 1). The write-up puts the 40 Hz peak at about 70% of the 20 Hz peak. A single carrier peak would have meant ASK, so the test signal was FSK with the higher tone as bit 1. The full message was recovered and is not reproduced here.
- The other sample files varied the carrier frequency, the tone pair and the starting phase. The receiver recovered frequency from the spectrum where tones were visible. One file needed a correction of about 0.5 Hz in carrier frequency, which the phase search exposed as a steady phase drift per bit.

![Receiver-test FFT: two FSK tones at 20 Hz and 40 Hz](assets/modulation-receiver-test-fft.png)

*Figure 1. Modulation receiver test: whole-file FFT of the test sample. The two peaks are the FSK tones (20 Hz for bit 0, 40 Hz for bit 1). The sample file name has been cropped from the title.*

**Defender view.**
- *What an observer sees:* a passive FFT of a captured waveform shows the modulation family from its peak pattern. One peak suggests amplitude keying; two similar peaks suggest FSK. PSK does not show a clear tone pair, so it takes more analysis, but it is not hidden either.
- *What it reveals:* the carrier, the bit timing and the modulation. If the payload is unencrypted, the message follows once those parameters are estimated.
- *Controls:* encryption above the radio layer (NIST SC-8, SC-13) so that knowing the modulation gives no content; message authentication so that injected or replayed frames fail (SI-7); spectrum monitoring that flags unexpected carriers and tone pairs (SI-4); wireless link protection under SC-40. The modulation itself is not a secret and should not be treated as one.

### Direct-sequence spread spectrum (DSSS)
**What was done.** Each message bit is multiplied by a 10-chip pseudo-random code, so the signal flips at the chip rate rather than the bit rate, then sent as BPSK on the 50 Hz carrier. The receiver rebuilds the same code and carrier and takes one correlation per bit. Four tasks and eight questions covered a receiver parameter fault, the signal level against noise, the effect of code length and bit time, and how hard the code is to guess. The jamming-margin question (Q8) used the figures in the updated handout.

**What was observed.**
- *Receiver parameter fault.* One of three receiver settings, the spreading seed, disagreed with the transmitter. Per-bit correlations collapsed to between 0.12 and 0.29 (against up to 0.85 with the right seed), and one bit was decoded wrongly. A single wrong parameter therefore shows up as small correlations and bit errors, not as an obvious crash.
- *Signal below the noise.* Averaged over 48 to 52 Hz, the DSSS trace sat well under the noise trace, about 9 dB below the noise floor. The stored plots annotate 9.0 to 9.3 dB, depending on the run. The message on its own sat far above the noise.
- *Processing gain.* Changing the code length and bit time, one at a time and then together:

  | Run | Chips per bit | Bit rate | Chip rate | Processing gain | Width | DSSS peak |
  |---|---:|---:|---:|---:|---:|---:|
  | Baseline | 10 | 0.1 b/s | 1 chip/s | 10 (10 dB) | 1.32 Hz | 0.510 |
  | Double code | 20 | 0.1 b/s | 2 chip/s | 20 (13 dB) | 2.32 Hz | 0.177 |
  | Half bit time | 10 | 0.2 b/s | 2 chip/s | 10 (10 dB) | 2.64 Hz | 0.510 |
  | Both | 20 | 0.2 b/s | 4 chip/s | 20 (13 dB) | 4.64 Hz | 0.177 |

  Width is the band over which the DSSS trace stays above a fixed level, as defined in the notebook. Doubling the code doubled the processing gain (+3 dB) and the chip rate, left the bit rate alone, and lowered the peak because the same power spread over a wider band.
- *Code guessing.* An exhaustive search of all 1,024 possible 10-chip codes finished in about 0.4 s and recovered the message for a subset of them. Exactly half the chips wrong gave no recovery, and the right code at a wrong start offset gave nothing. At the same search rate a 31-chip code would take about 10 days, and a 1,023-chip code, the length GPS uses, would take far longer than the age of the universe.
- *Jamming margin (worked example).* A jammer 1,000 times stronger gives a 30 dB margin. With a 10 dB Eb/N0 requirement and negligible losses, the receiver needs 40 dB of processing gain, which is 10,000 chips per bit. At 100 bit/s that implies a 1 Mchip/s chipping rate.

![DSSS baseline run: message, DSSS and noise on one scale](assets/dsss-baseline-below-noise.png)

*Figure 2. DSSS baseline run, baseline run (10 chips per bit). The red DSSS trace stays under the grey noise trace across most of 48 to 52 Hz. Dashed lines mark the average levels. The stored annotation reads 9.3 dB; the write-up quotes about 9 dB.*

![DSSS doubled-code run: DSSS trace after doubling the code length](assets/dsss-double-code-length.png)

*Figure 3. DSSS doubled-code run, after doubling the code to 20 chips per bit. The DSSS trace spreads over a wider part of the band, and its peak falls from 0.510 to 0.177 in the notebook table.*

**Defender view.**
- *What an observer sees:* a DSSS signal at an average level below the noise floor does not appear on a power-threshold view. The observer needs the code, or a correlator that searches for it, to confirm the signal exists.
- *What it reveals:* the presence of a spread link, its chip rate, and, if the code is short, its content by exhaustive search.
- *Controls:* a long pseudo-random code kept secret and rotated, treated as key material (SC-12, SC-13); spreading and processing gain sized to the jammer strength (SC-5, SC-40(1)); low detection potential through spreading (SC-40(2)); spectrum monitoring based on correlation or known signatures rather than power alone (SI-4).

### SDR reception (FM broadcast, paired link, ADS-B)
**FM broadcast.** The WBFM receive chain ran from the PlutoSDR source through a low-pass filter, a rational resampler, the WBFM receiver, an audio sink and a WAV file sink. A 10 kHz filter cutoff gave static and muffled audio, as the write-up predicted. A 100 kHz cutoff gave clear audio. Halving the sample rate required the resampler's decimation to be halved as well. The write-up calls 100 kHz the standard commercial bandwidth; broadcast FM channels are normally spaced 200 kHz apart, so that sentence should be read as a simplification. Defender view: a broadcast station is public by design, but the same receive chain reads any unencrypted narrowband service on the same band.

**Paired audio link.** The author's group transmitted on 910 MHz and received on 905 MHz. Before using the receive frequency, the group checked the spectrum graph for large spikes to confirm the channel was idle. Tuned to the paired channel, they recognised the audio at once. The link was unencrypted and unauthenticated, so any receiver on the channel could hear it. Defender view: an occupancy check before use is basic spectrum monitoring (SI-4), and it helps with channel choice, but it adds no confidentiality. Encryption (SC-8) and an authenticated link would be needed for that.

![ADS-B burst magnitude plot](assets/adsb-burst-magnitude.png)

*Figure 4. ADS-B reception: ADS-B magnitude against time from the GNU Radio time sink. The energy arrives as short bursts rather than a continuous carrier, which is the pattern the write-up describes.*

**ADS-B capture.** The receive chain was PlutoSDR source at 1.09 GHz and 4 MS/s, complex-to-magnitude-squared, an ADS-B framer with a detection threshold, an ADS-B demodulator, and a decoder set to accept extended-squitter messages only. Only packets that passed the CRC were accepted. Observations from the write-up:
- ADS-B arrives as short bursts, not as a continuous signal. Many detected packets failed the CRC, and stronger signals decoded more often.
- Antenna placement changed reception.
- The same aircraft sent position, altitude and velocity in separate packets.
- One CRC-valid position report was cross-checked against a public flight tracker and matched. The identifiers and coordinates are withheld.

![ADS-B receive chain in GNU Radio Companion](assets/adsb-receive-flowgraph.png)

*Figure 5. ADS-B reception receive chain (cropped to the canvas and variables). The settings are 1.09 GHz, 4 MS/s, manual gain 70 and a detection threshold of 150 u. The flowgraph has no transmit block.*

**Defender view for ADS-B.** ADS-B messages carry no signature or other authentication. A transmitter can inject a false identity, position, altitude or speed, and a receiver cannot prove who sent a message from its contents. A CRC catches corrupted bits, not forged ones, so a CRC-valid message is evidence of intact transmission only. The write-up notes that comparing ADS-B with other surveillance sources helps but does not prove the sender. Controls are independent cross-checks such as radar and multilateration (a compensating control, not a NIST catalogue entry), plausibility checks on track continuity (SI-7), and monitoring for implausible tracks (SI-4).

## Detection and mitigation
| Observation (lab) | What an outside observer can do | Control | NIST SP 800-53 Rev. 5 |
|---|---|---|---|
| Modulation family visible in one FFT (1a) | Classify the waveform without a key | Assume the waveform is public; protect content above the radio | SC-8, SC-13 |
| Message recovered once parameters are estimated (1a) | Read an unencrypted payload | Encryption and message authentication | SC-8, SC-13, SI-7 |
| DSSS below the noise average (1b) | Pass a power-threshold monitor unnoticed | Correlation-based or signature-based detection | SI-4, SC-40(2) |
| 10-chip code searched in under a second (1b) | Recover content by exhaustive search | Long, secret, rotated spreading code managed as key material | SC-12, SC-13 |
| Processing gain set against jammer strength (1b) | Jam a link with insufficient gain | Size processing gain and bandwidth to the threat | SC-5, SC-40(1) |
| Unencrypted paired audio (paired link) | Receive the audio on the channel | Encrypt the link; occupancy check before use | SC-8, SI-4 |
| CRC-valid ADS-B with no sender proof (ADS-B) | Inject or accept forged tracks | Independent cross-checks; plausibility checks | SI-4, SI-7 |

## Framework mapping
| Framework | Identifier | Where it shows in the labs |
|---|---|---|
| MITRE ATT&CK | T1600.001 Weaken Encryption: Reduce Key Space | DSSS: short spreading code searched exhaustively |
| MITRE ATT&CK | T1040 Network Sniffing (closest analogue; no RF-specific technique is cited) | Modulation and SDR reception: passive reception of unencrypted content |
| NIST SP 800-53 Rev. 5 | SC-40 Wireless Link Protection; SC-40(1) Electromagnetic Interference; SC-40(2) Reduce Detection Potential | Lab 1b spreading and jamming margin; Lab 1a modulation visibility |
| NIST SP 800-53 Rev. 5 | SC-5 Denial of Service Protection | DSSS jamming margin |
| NIST SP 800-53 Rev. 5 | SC-8, SC-12, SC-13 | Payload confidentiality; spreading code as key material |
| NIST SP 800-53 Rev. 5 | SI-4 System Monitoring; SI-7 Software, Firmware and Information Integrity | Spectrum occupancy checks; ADS-B integrity and plausibility |

## Lessons learned
- Once a waveform is on the air, its modulation, carrier and timing can be identified from a passive spectrum view without any key. Design on the assumption that the waveform is known.
- Spreading protects in proportion to code length and secrecy. A 10-chip code fell to exhaustive search in under a second, so the code must be long, secret and managed.
- A signal below the average noise floor is invisible to power-threshold monitoring. Detection has to correlate against known structure.
- A CRC shows that bits arrived intact, not who sent them. ADS-B turns on that distinction.
- A receiver with one wrong parameter fails quietly, through small correlations and bit errors. Receiver configuration belongs under change control.
- Broadcast FM and unencrypted paired audio are readable by any tuned receiver. An occupancy check before use is cheap monitoring, but it does not add confidentiality.

## Skills demonstrated
ASK, FSK and PSK modulation analysis, DSSS processing gain and jamming-margin analysis, FFT and power-spectral-density analysis, NumPy signal processing, PlutoSDR and GNU Radio Companion configuration, FM receive chain design (filter cutoff and resampling), ADS-B capture and CRC-based validation, RF threat modelling, MITRE ATT&CK and NIST SP 800-53 mapping, technical lab reporting.

## Artifacts
- `README.md`: this lab report.
- `assets/modulation-receiver-test-fft.png`: Receiver-test FFT, with the sample file name cropped from the title.
- `assets/dsss-baseline-below-noise.png`: DSSS baseline run plot, baseline run.
- `assets/dsss-double-code-length.png`: DSSS doubled-code run plot after doubling the code length.
- `assets/adsb-burst-magnitude.png`: ADS-B reception magnitude plot, cropped to the plot window.
- `assets/adsb-receive-flowgraph.png`: ADS-B reception receive chain, cropped to the canvas and downscaled to 1600 px wide.
- `configs/fm-receive.grc`: FM broadcast receive flowgraph (receive-only). This is an earlier save of the file (94.5 MHz, 2 MS/s) than the one shown in the Task 1 figure in the write-up (104.9 MHz, 2.4 MS/s).
- `configs/adsb-receive.grc`: ADS-B reception ADS-B receive flowgraph (1090 MHz, 4 MS/s, receive-only).

Withheld: raw sample files and IQ captures (`.dat`); the analysis notebooks, which contain third-party scaffold code and a code-search solver; the decoded messages, spreading seeds and per-file parameter tables; any transmit-side flowgraph (the paired-link transmission is described in the write-up only); the FM and paired-link spectrum screenshots, which were not needed for the three figures chosen; ADS-B aircraft identifiers, positions and the tracker screenshot.
