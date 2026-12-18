# Cafe Wi-Fi WPA2-PSK Wireless Security Assessment
> A defender's assessment of a two-network lab cafe. A legacy WEP printer network exposed a handover document that listed Wi-Fi passphrases, the customer WPA2-Personal passphrase was recovered offline from a captured handshake, and a burst of forged deauthentication frames was separated from a genuine client departure. The priority fixes are to retire WEP, rotate every exposed secret, and move to WPA3-Personal with Protected Management Frames (PMF) required.

| | |
|---|---|
| **Domain** | Wireless security: WEP and WPA2-Personal, 4-way handshake, management-frame integrity |
| **Environment** | Offline analysis of two lab captures (printer network on channel 1, customer network). No live network access. |
| **Tools** | Wireshark (display filters, protocol statistics, decryption), aircrack-ng |
| **Frameworks** | MITRE ATT&CK T1040, T1110.002, T1499 / NIST SP 800-53 Rev. 5 IA-5, IA-5(1), SC-13, SC-8, AC-18, AC-18(1), SI-4 |

## Executive summary
A small cafe ran a legacy WEP printer network next to a WPA2-Personal customer network, and both were captured during one afternoon of reported connection drops. The printer network could be decrypted offline, and its traffic carried a handover document that listed Wi-Fi passphrases. One of those passphrases verified against a captured handshake on the customer network, so a disclosed secret was still live. The same captures showed 22 forged, unprotected deauthentication frames and plain-HTTP ordering traffic that was readable once decrypted. The priority actions are to retire WEP, rotate every exposed passphrase, move the customer network to WPA3-Personal with PMF required, and serve the ordering page over HTTPS.

## Objectives and scope
- **Objective:** establish what happened to the cafe's Wi-Fi during the afternoon of reported drops, what an observer of the two captures could recover or do, and what the cafe should change.
- **Scope:** two captured traces, one per network. Analysis was offline. The exercise needed no Wi-Fi adapter and no access to any live network.
- **Authorisation:** offline analysis of supplied captures from a simulated cafe scenario. Nothing outside those captures was tested.
- **Out of scope:** RF jamming, WPA3 testing (WPA3 was not deployed), 802.1X, and any test for the KRACK attack itself.

## Background: key reinstallation (KRACK)
KRACK (Key Reinstallation Attacks, ACM CCS 2017) targets the WPA2 4-way handshake rather than the passphrase. A client installs the session key (PTK) after message 3. If message 4 is lost, the access point retransmits message 3, and the standard makes the client reinstall the same key. Each reinstall resets the transmit nonce and replay counter, so an attacker who can sit between client and access point can force nonce and keystream reuse. The same idea reaches the group-key, PeerKey and Fast BSS Transition handshakes. No keys are needed; the attacker must be within radio range of both parties.

The paper's client test table supports the claim that every device it tested was vulnerable to at least one variant. Two limits matter for defenders. The paper reports yes/no results, not success rates or range. And a patched client (wpa_supplicant 2.6) still reinstalled the group key, so patch status has to be verified per device, not assumed.

The mitigation is patched clients and access points, with the paper's countermeasure of installing each key only once. PMF (802.11w) and WPA3 are the wider controls recommended in this report. They address the forged deauthentication and passive cross-client decryption found here, not KRACK itself. This assessment did not test for key reinstallation.

## Lab setup and configuration observed
| Network | Security mode | Management frame protection | Notes |
|---|---|---|---|
| Printer network, SSID `[printer SSID]`, channel 1 | WEP | Not available with WEP | The printer runs its own access point. One host sent a print job to it over TCP port 9100. |
| Customer network, SSID `[cafe SSID]` | WPA2-Personal (pre-shared key) | Not in use. The deauthentication frames carry no protected-frame flag. | Several client devices. One genuine client departure (frame 2139) is recorded. The ordering page is served over plain HTTP. |
| WPA3-Personal | Not deployed | Not applicable | Assessed as the recommended target only. |

![Printer network beacon: SSID [printer SSID] on channel 1](assets/printer-beacon-channel-1.png)

*Figure 1. Printer network beacons in the printer capture: SSID `[printer SSID]` on channel 1. Address columns and the hex pane and network names are blacked out. The access point placeholder is 02:00:00:00:00:01.*

![Customer network beacons: SSID [cafe SSID]](assets/cafe-beacon-ssid-overview.png)

*Figure 2. Customer network beacons in the customer capture, SSID `[cafe SSID]`. The capture holds 4,422 packets. The source address is blacked out; the access point placeholder is 02:00:00:00:00:02.*

Addresses are replaced with documentation placeholders throughout this report. The mapping is:

| Placeholder | Device |
|---|---|
| 02:00:00:00:00:01 | Printer network access point |
| 02:00:00:00:00:02 | Customer network access point |
| 02:00:00:00:00:03 | Client A (frames 1460 and 2139) |
| 02:00:00:00:00:04 | Client B (frames 1458 and 221) |
| 02:00:00:00:00:05 | Client C (the client whose traffic had no handshake in the capture) |
| 02:00:00:00:00:06 | Client D (frame 1235) |

## Methodology
1. Identified the printer network from its beacon frames: SSID, channel 1, and the access point address.
2. Recovered the printer network's WEP key offline from its capture. The tool reported fully correct decryption. The key is not reproduced.
3. Enabled decryption in Wireshark and reviewed protocol statistics and TCP streams. The decrypted traffic held 30 TCP packets, 12 with data (15,836 bytes). One stream was a print job containing the previous contractor's network handover notes and a list of Wi-Fi passphrases. The content is not reproduced.
4. Built a candidate list from that exposed material and tested it offline against the customer network's capture. One candidate verified against a captured handshake.
5. Identified the verifying exchange from the tool's reported EAPOL HMAC, not from the first complete exchange seen in Wireshark (see F2).
6. Decrypted the customer capture and reviewed its conversations, including one plain-HTTP ordering exchange.
7. Checked per-client decryption by filtering one client's data frames and its EAPOL frames.
8. Analysed the management frames: all 24 deauthentication frames, compared with beacons from the same access point on signal strength, sequence number, direction and reason code.

## Findings
| ID | Finding | Evidence | Primary fix |
|---|---|---|---|
| F1 | WEP printer network decryptable offline; its print traffic held passphrase material | Figure 1; steps 2 and 3 | Retire WEP; rotate exposed passphrases |
| F2 | Customer WPA2-Personal passphrase recovered offline from a captured handshake | Figure 3; steps 4 and 5 | Rotate; WPA3-SAE |
| F3 | Ordering traffic sent over plain HTTP, readable once decrypted | Step 6 | HTTPS with HSTS |
| F4 | Passphrase plus another client's handshake decrypts that client's traffic | Step 7 | WPA3-SAE |
| F5 | 22 forged, unprotected deauthentication frames | Figures 4 to 6; step 8 | PMF required; WIDS alerting |

### F1. The WEP printer network exposed passphrase material
Recovering the printer network's WEP key needed only the capture file. Once decrypted, its TCP traffic contained a print job with the previous contractor's handover notes and a list of old and current Wi-Fi passphrases. The printer network therefore leaked the customer passphrase that F2 depends on. WEP is an obsolete protocol, and a legacy network on the same premises should not be a route into the main one.

### F2. The customer passphrase was recovered offline from a captured handshake
The candidate list built from F1 was tested offline against the customer capture. One candidate verified against a captured handshake, so a passphrase listed in the exposed document was still valid on the live network. The recovery shows that the disclosed secret was current. It does not measure how strong a freshly chosen passphrase would be, because the candidates came from the document.

The verifying exchange was the one whose EAPOL HMAC matched frame 1586, which belongs to the exchange in frames 1584, 1586, 1588 and 1590. The first complete four-way exchange in the capture (frames 176 to 182) was not the one that verified the passphrase. Figure 3 shows the handshake messages in the capture.

![EAPOL handshake messages in the customer capture](assets/cafe-eapol-handshake-sequence.png)

*Figure 3. EAPOL filter on the customer capture, showing the four handshake messages of several exchanges. Source and destination addresses and network names are blacked out. The verifying exchange is the one in frames 1584 to 1590.*

### F3. Ordering traffic used plain HTTP
After decryption, the ordering exchange was readable in full: an HTTP GET for a table's order page and the HTTP 200 response. The response carried an order reference, which is redacted here. The ordering host was `host-b.example.com`. The ordering page had no transport encryption above the Wi-Fi link, so its content was exposed to anyone who could decrypt that link.

### F4. A passphrase holder can decrypt another client's traffic
One client's 374 data frames stayed encrypted with the passphrase alone, because the capture held no handshake for that client. Under WPA2-Personal each client derives its own pairwise key (PTK) from the shared passphrase and its own handshake. This assessment's conclusion is that anyone who knows the passphrase and captures another client's handshake can decrypt that client's unicast traffic. WPA3-SAE removes this path. Knowing the password and recording a handshake does not reveal another client's session keys.

### F5. Forged, unprotected deauthentication burst
Frames 1458 to 1510 contain 22 deauthentication frames that claim to come from the cafe access point and target clients A and B. They span about 0.8 seconds (frame 1458 at 83.96 s, frame 1510 at 84.77 s). Two observations suggest a second transmitter:

- **Signal strength.** The suspicious frames measured −38 to −34 dBm. Genuine beacons from the same access point measured −60 to −56 dBm. Frames 1457 and 1462 (beacons) measured −56 and −60 dBm; frames 1458 and 1460 (deauthentication) measured −37 and −34 dBm.
- **Sequence numbers.** The beacons ran 3911 and 3912. The deauthentication frames followed a separate progression from 3431 to 3452.

The frames' flags show no protected-frame bit, so PMF was not protecting them. The one genuine departure is frame 2139: a single client-to-access-point frame with reason code 3 (sending station is leaving or has left the BSS) at −62 dBm. The suspicious frames used reason code 7 (class 3 frame received from a non-associated station). Frame 1235 was a separate deauthentication with reason code 15 (four-way handshake timeout). It is recorded here and not analysed further.

The forged-frame call is an inference from two observations in one capture. No second receiver was used to locate the transmitter.

![Signal strength and sequence numbers of adjacent beacons and deauthentication frames](assets/deauth-signal-sequence-comparison.png)

*Figure 4. Frames 1457, 1458, 1460 and 1462: signal strength and sequence numbers. Source and destination addresses and network names are blacked out.*

![The 24 deauthentication frames, including the 22-frame burst](assets/deauth-burst-frame-list.png)

*Figure 5. All 24 deauthentication frames in the customer capture, including the 22-frame burst between frames 1458 and 1510. Address columns and network names are blacked out.*

![Frame 2139, the genuine client departure with reason code 3](assets/client-departure-reason-code.png)

*Figure 6. Frame 2139, the one genuine client departure, with reason code 3 for comparison with the forged reason-code 7 frames. Addresses and network names are blacked out.*

## Detection and monitoring
**Observed in the lab.** The burst is visible to a passive monitor without decryption. Deauthentication frames are unprotected management frames, so the transmitter's signal and sequence fields are readable in the clear. The F5 comparison needs only those two fields per access point, which a WIDS can compute continuously.

**Recommended monitoring**, as a defender would deploy it:
- **Deauthentication and disassociation flood alerts.** Count management-frame resets per BSSID per interval. A threshold set below 22 frames in under a second would have flagged the F5 burst.
- **Signal and sequence consistency per BSSID.** Alert when beacons and deauthentication frames from one BSSID show different sequence progressions or signal levels.
- **Rogue AP and evil-twin detection.** Alert when one BSSID is heard from more than one transmitter, and when a known SSID is broadcast from an unknown BSSID.
- **4-way handshake anomaly monitoring.** Alert on retransmitted message 3 or message 4 and on handshake timeouts such as the reason code 15 frame in F5. Track these per client.
- **Configuration inventory alerts.** Flag any WEP network found in a site survey, and any plain-HTTP request to the ordering host.
- **WIDS coverage.** Run these checks on sensors that cover each channel in use, so that a burst on one channel is not missed.

## Mitigation
1. **Retire WEP.** Replace or disable the printer network. Connect the printer by a wired link, or put it on a segmented WPA2 or WPA3 network with access controls.
2. **Rotate every passphrase that appeared in the exposed document.** Keep credentials out of handover notes and print queues.
3. **Move the customer network to WPA3-Personal (SAE) with PMF required.** Avoid any transition mode that allows a WPA2 fallback, because a fallback reopens F2 and F4.
4. **If WPA2 must remain,** use a long random passphrase generated by a password manager, require PMF, and keep firmware patched.
5. **For staff or multi-user access,** use WPA2 or WPA3 Enterprise (802.1X with certificates), so that no shared secret is exposed to every user.
6. **Patch clients and access points** against key reinstallation, then verify the patch level on each device.
7. **Serve the ordering page over HTTPS** with HSTS.
8. **Separate the printer and ordering server** from the guest network with access controls.

## Framework mapping
| Framework | Control or technique | Where it shows |
|---|---|---|
| MITRE ATT&CK T1040 Network Sniffing | Passive capture of 802.11 traffic | Both captures were analysed passively; WEP and handshake material made the traffic readable (F1, F2) |
| MITRE ATT&CK T1110.002 Password Cracking | Offline testing of candidates against a captured handshake | F2 |
| MITRE ATT&CK T1499 Endpoint Denial of Service | Forged deauthentication burst that disconnects clients | F5 (availability impact) |
| NIST SP 800-53 IA-5 Authenticator Management | Passphrase disclosed in a print job and still valid | F1, F2; mitigations 2 to 4 |
| NIST SP 800-53 IA-5(1) Password-based Authentication | Passphrase strength and rotation; WPA3-SAE | F2; mitigations 3 and 4 |
| NIST SP 800-53 SC-13 Cryptographic Protection | WEP (broken) on the printer network; WPA2-Personal in use | F1, F4; configuration table |
| NIST SP 800-53 SC-8 Transmission Confidentiality and Integrity | Ordering traffic over plain HTTP | F3; mitigation 7 |
| NIST SP 800-53 AC-18 Wireless Access | Wireless segments and their separation | Configuration table; mitigations 1 and 8 |
| NIST SP 800-53 AC-18(1) Authentication and Encryption | WEP and WPA2-PSK authentication and encryption posture | Configuration table; mitigations 3 to 5 |
| NIST SP 800-53 SI-4 System Monitoring | Deauthentication and handshake monitoring; rogue AP detection | F5; Detection and monitoring |

## Limitations
- Two captures, one pass each. No success rates, timings or repeat runs were measured, and none are claimed.
- The forged-frame attribution rests on two observations in one capture. No second receiver was used.
- The candidate list came from the exposed document, so the result shows that a disclosed passphrase was still valid. It does not measure the strength of an independently chosen passphrase.
- KRACK was not tested. It is background only.
- Frame 1235 (reason code 15) is recorded but not analysed.

## Lessons learned
- **Legacy networks undo modern ones.** A WEP printer network on the same premises exposed the WPA2 passphrase. A network that is weak in isolation is a route into the others.
- **Disclosure is a finding in its own right.** The cracking step confirmed what the print job had already exposed. Rotation and secret handling fix this; passphrase strength guidance still applies to any replacement.
- **Match the right handshake.** The first complete exchange in a capture was not the one that verified the passphrase. The tool's HMAC match identified the correct exchange.
- **WPA2-Personal shares one secret across clients.** WPA3-SAE removes the cross-client decryption path. PMF removes forged deauthentication, but not RF jamming.
- **Use more than one indicator for spoofing.** Signal strength and sequence numbers together supported the forged-frame call. A second receiver would confirm it.
- **Verify patch status per device.** A patched client still reinstalled a key in the KRACK paper's test, so a patch notice is not proof.

## Skills demonstrated
WEP key recovery analysis, WPA2-Personal handshake analysis, offline passphrase testing, Wireshark display filters and decryption, 802.11 management-frame analysis, deauthentication spoofing detection, RSSI and sequence-number triage, WPA3-SAE and PMF design, KRACK background, MITRE ATT&CK mapping, NIST SP 800-53 mapping, technical reporting with redaction.

## Artifacts
- `README.md`: this lab report.
- `assets/`: six figures, cropped from the lab report's Wireshark screenshots and downscaled to 1600 px wide or less. Address columns, detail lines and hex panes that carry addresses and network names are blacked out. Window titles and file names are cropped out.
- Withheld: the WEP key, the passphrase and the handover document's contents, the order reference, the handshake-verification output, decrypted customer traffic, the screenshots that show those values, and the lab captures.
