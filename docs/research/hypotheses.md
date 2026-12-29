# Hypothesis register

Claims supplied by the project owner, checked on 2026-12-29. "Simulated" evidence is conditional on assumed
demand and signals (EXP-001) and cannot confirm a claim about the real road.

| ID | Claim | Class | Evidence | Still needed |
|---|---|---|---|---|
| H01 | Bridge built in 1976 | CONFIRMED | City bridge inventory: bridge 382.134, 32 Ave/Deerfoot Tr NE, in service 1976-07-01 | – |
| H02 | Three westbound lanes, one a dedicated left | CONFIRMED | City road markings across the bridge show 1 left + 2 through. OSM tags 2 lanes there and is overridden. The bridge markings were last modified in 2018 | Current site photo |
| H03 | About 15 arrivals per cycle | UNTESTED | No source found | Turning counts (B1) |
| H04 | About 7 discharged per cycle | UNTESTED | No source found | Timing (B2) and a discharge count |
| H05 | About 80 queued after ten cycles | UNTESTED | Arithmetic follows from H03 and H04: 10 × (15 − 7) = 80. Simulated: 71 ± 8 at 7.6 discharged per cycle | Field queue count |
| H06 | Queue reaches about 1 km | INCONCLUSIVE | One public comment in the City's 2016 consultation reports a "1 km wait" for this exact movement in the PM. 80 vehicles in one lane at 7.5 m is about 600 m, so H05 and H06 do not match at the same moment. Simulated: 1 km reached in 7 of 10 runs, median about 38 min | Field queue observation |
| H07 | Spillback reaches 12 Street in about 20 min | UNTESTED | There are two 12 Street signals, about 360 m and 520 m from the stop line. Simulated: about 12 min and 18 min | Timed observation |
| H08 | The queue blocks unrelated through traffic | UNTESTED | Mechanism is plausible: the left lane holds about 270 m, then the queue occupies a through lane. Simulated mean through trip: 376 s against 269 s in the control | Travel times by movement |
| H09 | The jughandle would do little for this queue | PARTIALLY_SUPPORTED | The 2020 Deerfoot Trail Study gives its purpose as removing weaving between the northbound off-ramp and the left turn to 12 Street, which is a different movement | Simulation with counts |
| H10 | A dual left discharges about 12 per cycle | UNTESTED | Even if true, 12 is below 15, so the queue still grows. Extra green for this movement can cost eastbound traffic more than it saves (EXP-002) | Lane geometry, receiving lanes, timing |
| H11 | A dual left costs under CAD 500,000 | UNTESTED | No estimate found | Alberta unit costs and a scope |
| H12 | A diverging diamond handles about 15 per cycle | UNTESTED | At 15 arrivals this is a degree of saturation of 1.0, with no margin for variation | Crossover design and simulation |
| H13 | Trip falls from about 30 to 5 min | UNTESTED | No measurement found | Before travel times |
| H14 | The existing bridge can take the changes | UNTESTED | Deck width is missing from the City inventory. The eastbound and westbound left lanes sit back to back on the bridge | Drawings and structural review (B3) |
| H15 | A past package was about CAD 5 million | PARTIALLY_SUPPORTED | CBC reported CAD 5 million for two projects together: the 32 Ave/12 St jughandle and the McKnight/12 St turn restrictions. It is not a figure for this interchange alone | City budget record |

## Sources

- [City of Calgary Bridges](https://data.calgary.ca/d/vchq-db2i), [Road Marking Lines](https://data.calgary.ca/d/5yff-va5a), [Traffic Signals](https://data.calgary.ca/d/qr97-4jvx)
- [Deerfoot Trail Study final report, December 2020](https://www.calgary.ca/content/dam/www/engage/documents/deerfoot-trail/Deerfoot-Trail-Final-Report.pdf), page 28
- [Deerfoot Trail Study Phase 1 mapping tool comments, June 2016](https://www.calgary.ca/content/dam/www/engage/documents/deerfoot-trail/deerfoottrailstudy-onlinemappingfinal.pdf)
- [CBC: Still no money for Deerfoot Trail after "affordable" fixes identified](https://www.cbc.ca/news/canada/calgary/calgary-deerfoot-study-funding-alberta-government-1.4646816)
- [City of Calgary: Deerfoot Trail Improvements, October 2026 update](https://www.calgary.ca/planning/projects/deerfoot-trail-improvements.html)
