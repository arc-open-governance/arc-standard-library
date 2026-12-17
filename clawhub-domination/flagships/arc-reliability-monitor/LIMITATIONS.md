# ARC Reliability Monitor — limitations

- Demo reads a bundled log; production needs your scheduler/log source connected.
- It detects absence and emptiness, not wrong-but-plausible output — pair with Evidence Examiner.
- Deadlines/thresholds must be set per workflow; defaults will false-alarm or miss.
- Claimed is never blended with verified; tier Listed until evidence (signed receipt / examination) exists.
