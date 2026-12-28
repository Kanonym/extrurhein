# CNC 3 manual, chapters 5 to 7, translated excerpt

| Item | Value |
|---|---|
| Way lubrication, consumption | 0.8 l per 100 h |
| Chip conveyor, message 3204 | empty container |
| Spindle cooling, flow for full compensation accuracy | 20 to 24 l/min |
| Spindle cooling, lowest flow for compensation | 16 l/min, below that message 7041 (note, clears itself) |
| Spindle cooling, shutdown | 8 l/min, message 7042 |
| Coolant supply | 20 C, +/- 0.5 |
| Filter element spindle cooling | 25 um, change yearly |

The control compensates the thermal shift of the overhanging head in Y from spindle speed and running time, not from the measured head temperature. Z is reset by the workpiece probe.
