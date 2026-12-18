# RF Jamming Link Analysis: How a Jammer Degrades an FM Link
> Measured the jammer-to-signal ratio at which a software-defined radio FM test link first degraded and then went silent, for three jammer types, and checked when the link recovered and how far a jammer had to be. The defensive takeaways are an early-warning window before total loss, the lack of any margin in an unspread link, and the need to monitor total in-band power as well as spectral peaks.

| | |
|---|---|
| **Domain** | Wireless security: RF jamming, link availability, SDR measurement |
| **Environment** | One SDR per group with separate transmit and receive antennas, driven from GNU Radio; each group's assigned channel within 902-928 MHz; cross-group test with a second group's SDR at close range |
| **Tools** | GNU Radio Companion, PlutoSDR, QT GUI spectrum display, audio monitoring |
| **Frameworks** | MITRE ATT&CK for ICS T0814 (Denial of Service); NIST SP 800-53 Rev. 5 SC-5, SC-5(2), SC-40, SC-40(1), SI-4, CP-10 |

## Executive summary
This study measured how much jamming it took to degrade, and then silence, an FM audio link on a software-defined radio. A continuous-tone jammer was the most effective of the three types tested. It began to degrade the audio at a jammer-to-signal (J/S) ratio of -4.5 dB and fully silenced it at 7.5 dB. Barrage and partial-band jammers degraded the audio at higher ratios and did not fully collapse it at the highest level tested. The link recovered when the jamming tone sat outside the receiver's passband, and a jammer on a second radio affected the link only at close range. For defenders, the gradual loss before silence leaves a window for noise-floor and received-power alarms, and an unspread link has no processing gain to resist a jammer of matched power.

## Objectives and scope
- Measure the J/S ratio at which an FM test link begins to degrade and at which it collapses, for three jammer types.
- Establish a reference for the link before any jamming.
- Explain the offset points at which the link recovered.
- Compare the spectrum display with the measured numbers, and test a prediction of which jammer type needs the least power.
- Test whether a jammer on a separate radio, from another group, can affect the link.

Scope: the group's own radios in the lab's assigned 902-928 MHz band. The effect was assessed by listening to the recovered audio and by viewing the receive spectrum. The lab report records no numeric SNR, bit-error, frame-loss or throughput values, so the results below are audio-quality thresholds.

## The link under test
Audio was frequency-modulated onto a carrier, transmitted, received on a second antenna of the same SDR, demodulated and played back. In the controlled tests the jamming signal was injected into the same transmit path as the link, so the jammer and the link followed an identical path to the receiver. This makes the J/S ratio at the receiver a controlled quantity. In the cross-group test the jammer came from a second group's SDR.

## Method (high level)
1. **Reference.** Lower the transmit power until the test tone was first audible at the receiver. The setting is [withheld]. Record the receive spectrum (Figure 1).
2. **Threshold.** With one jammer type enabled, raise its level from the bottom while listening. Record the level at which the audio first began to suffer and the level at which it fell silent. Convert both to J/S at the receiver.
3. **Offset.** Hold the continuous-tone jammer at its silencing level and move the tone away from the carrier in both directions. Record the offsets at which the audio returned. Offset values are [withheld].
4. **Comparison.** Repeat step 2 for the barrage and partial-band jammer types. Compare the thresholds, and compare the spectrum display against the numbers.
5. **Controls and cross-group test.** Run the link alone (jammer off) and the jammer alone (link off) as control checks. Then run the jammer from a second group's radio with the two devices directly next to each other, and again at greater separation.

## Findings

### Reference
The test tone became audible at a transmit power setting of [withheld]. With the jammer off, the receive spectrum shows a single carrier above a noise floor. The lab report records no numeric SNR for this reference, so the baseline is qualitative only.

![Receive spectrum at the reference setting, jammer off](assets/baseline-receiver-spectrum.png)

*Figure 1. Receive spectrum at the reference setting, jammer off. Transmit and jammer controls and window chrome are cropped out. Frequency and level axes are as displayed by the receiver.*

### Jammer thresholds
J/S values are the lab's conversions of the jammer-level settings measured at the receiver. The settings themselves are [withheld].

| Jammer type | Waveform (high level) | Audio starts to suffer (J/S) | Full collapse (J/S) |
|---|---|---|---|
| 1. Continuous wave | Single tone, offset from the carrier | -4.5 dB | 7.5 dB |
| 2. Barrage | Wideband noise across the whole transmit span | 13.5 dB | Not reached at the highest level tested |
| 3. Partial band | Noise over roughly the width of the signal | 3.5 dB | Not reached at the highest level tested |

- **Type 1 (continuous wave):** as J/S rose from -4.5 dB towards 7.5 dB, static increased and the tone got quieter, then the audio went silent.
- **Types 2 and 3:** the signal stayed audible under increasing static up to the highest level tested.

Note: the report text describes the type 1 advantage as a 13.5 dB margin. The onset values in its own table differ by 8 dB from type 3 and 18 dB from type 2. The table values are reported here.

### Offset recovery
With the continuous-tone jammer at its silencing level, the audio returned at two offset points, and the causes differ:
- **Tone moved outside the receiver's bandwidth.** The tone no longer fell in the receiver's passband, so it stopped jamming the link.
- **Tone exactly on the carrier.** The tone behaves like an unmodulated carrier, and the FM receiver recovered the modulated signal in preference to it. This is consistent with the FM capture effect.

### Spectrum display and prediction
The prediction that the continuous-tone jammer would need the least power matched the measurements. The spectrum display reads power per frequency, not total power. A continuous tone appears as one tall peak, while barrage is much lower and much wider. Two jammers with the same total power can therefore look very different, and peak height is not a direct comparison between jammer types.

### Processing gain
The lab used no spreading, so the processing gain is effectively 0 dB. Under that model, a jammer must match the link's power at the receiver to break it. The onset for type 1 at -4.5 dB was below that point. The lab report attributes this to the jammer needing less power than the transmitter to begin jamming.

### Jammer knowledge
To jam the link, a jammer needs only the frequency and enough power. It does not need the modulation scheme or the data. A jammer that wanted a message the receiver would accept would also need the modulation, the timing and the encoding.

### Cross-group test
Before the test, the two groups agreed a frequency within 902-928 MHz. The jammer on one SDR affected the link on the other only when the two devices sat directly next to each other. At greater separation, the jammer's signal was too weak to corrupt the link fully. The report records no distances or levels for this test. Its two control screenshots are withheld because they show transmit-side configuration.

## Detection and mitigation
Items marked **Observed** come from the lab report. Items marked **Guidance** are standard defensive measures that the lab did not test. They are included because the observations above bear on them.

1. **Received-power and noise-floor alarms** (Observed, then Guidance). The audio degraded gradually, with static rising, before it went silent. A noise-floor alarm set from the reference measurement has a window to fire before total loss. This needs a numeric baseline, which this lab did not record.
2. **Spectrum monitoring** (Observed, then Guidance). A tone shows as one tall peak, and barrage shows as a lower, wider raised floor. Monitor per-frequency peaks and total in-band power across the channel, because peak height alone can understate a wideband jammer.
3. **Link-loss alerting** (Guidance). At full collapse the audio went silent. A loss-of-carrier or no-audio timer that raises an alert gives a last-line indicator when the earlier alarms are missed.
4. **Spread spectrum and frequency hopping** (Guidance). With no spreading, the link had effectively 0 dB processing gain. Direct-sequence spreading adds processing gain. Frequency hopping forces a jammer to cover or follow a hop set. Neither was tested here.
5. **Frequency agility and redundancy** (Observed, then Guidance). The link recovered once the tone sat outside the receiver's bandwidth, so a narrow jammer was effective only when it was on frequency. A fallback channel or a second link path lets a system move off a jammed channel. Not tested.
6. **Physical proximity** (Observed, then Guidance). In the cross-group test the jammer had to be essentially adjacent to affect the link. Monitoring at the perimeter of the operating area limits exposure to nearby sources. This does not remove the threat from a closer or higher-power source.
7. **Do not rely on receiver capture** (Guidance). The FM capture behaviour in the offset test helped the link at one offset. It is a receiver property to test, not a control to assume.

## Framework mapping
The lab report cites no framework IDs. The mappings below are added by this write-up.

| Framework | ID | Where it applies in this lab |
|---|---|---|
| MITRE ATT&CK for ICS | T0814 Denial of Service | Jamming denied the audio path to the receiver |
| NIST SP 800-53 Rev. 5 | SC-5 Denial-of-service Protection | The J/S thresholds define the availability threat being tested |
| NIST SP 800-53 Rev. 5 | SC-5(2) Capacity, Bandwidth, and Redundancy | Fallback channel and redundant paths (item 5) |
| NIST SP 800-53 Rev. 5 | SC-40 Wireless Link Protection | The wireless link is the asset under test |
| NIST SP 800-53 Rev. 5 | SC-40(1) Electromagnetic Interference | The measured interference thresholds and the spread-spectrum discussion |
| NIST SP 800-53 Rev. 5 | SI-4 System Monitoring | Spectrum, noise-floor and link-loss monitoring (items 1 to 3) |
| NIST SP 800-53 Rev. 5 | CP-10 System Recovery and Reconstitution | Re-establishing the link after loss, for example by moving channel |

## Lessons learned
- Jamming needs only the frequency and enough power. Modulation and data matter for injecting a believable message, not for denying a link.
- An unspread link has no margin. A jammer of matched power was enough, and the measured onset was lower still.
- Peak height on a spectrum display is not total power. Monitoring has to use both shape and total power.
- Degradation before silence is useful. It gives an alert window, provided the system measures noise rising from a known baseline.
- The results are audio-only and single-link. A stronger follow-up would record numeric SNR and a data-link error metric, so the thresholds can be compared against a real link requirement.
- Check computed margins against the source tables before publishing. The report's text and its table disagree on one margin.

## Skills demonstrated
SDR link measurement, RF jamming analysis (defensive), J/S analysis, spectrum interpretation, processing-gain reasoning, jamming threat modelling, availability and wireless-link control mapping, MITRE ATT&CK for ICS mapping, NIST SP 800-53 mapping, technical reporting.

## Ethics and scope
All transmissions were made on the group's own radios in the lab's assigned 902-928 MHz band. The cross-group test was run after agreeing a frequency with the other group and at close range. The report describes no transmission outside that band. Jamming outside authorised spectrum is prohibited in most jurisdictions.

Transmit settings, jammer levels, tone offsets, flowgraphs and the lab's test audio are withheld. This write-up describes what was measured and why it matters for detection and mitigation. It does not describe how to reproduce the jamming.

## Use
Shared for professional evaluation. All rights reserved; see [LICENSE](../LICENSE).
## Artifacts
- `README.md`: this lab write-up, adapted from the lab report.
- `assets/baseline-receiver-spectrum.png`: receive spectrum at the reference setting, cropped to remove transmit and jammer controls.

Not included: the flowgraph (it is a combined transmit and jammer configuration), the lab's test audio file, and the two flowgraph screenshots from the report. Each is withheld because it describes transmit-side or jammer configuration.
