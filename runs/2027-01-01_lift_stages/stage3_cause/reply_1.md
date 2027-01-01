**Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.**

**Warn the hall now: a lift that stands with a green lamp is in automatic mode and starts by itself.** It drove at 08:38 and 08:41 today, around the time a light barrier was cleaned.

### What it is

The lift's clock is 4 minutes 10 seconds slow. FLS sends every order with a start time, and the lift waits until its own clock reaches that time. So the tray is there, but the lift stands. For the lift this is normal waiting, so there is no alarm.

It began with the new control PC that Ohlwein installed yesterday. Their report says the time was set by the hall clock. The old PC took its time from srv-fls. The FLS update is not the cause: the first late run was at 17:10, the update came at 22:15.

### How sure I am

- **The slow clock is the cause: practically certain.** I compared all 1,317 orders in the lift log and in FLS. Before the swap the two clocks were at most 1 second apart. Since then the lift is 250 to 251 seconds behind in all 140 orders. That explains every late start. Drive, light barriers and network work as they did last week.
- **Why the clock stays wrong: likely, but not seen.** The time sync on the new PC is probably off. That is the factory setting, and the error has not moved in 20 hours.

### What I can't see

| Open question | Who has the answer |
|---|---|
| Is the time sync on? Which other settings were not copied back from the old PC? | Ohlwein (service login, backup) |
| Does the new lift PC ask srv-fls for the time, and get an answer (UDP port 123)? | You (firewall log, srv-fls) |
| Is the hall clock about 4 minutes slow? | Anyone with a phone |

### Today

1. **Now:** post the warning in the shift chat.
2. **Test me:** look at order TA-49637 in FLS, planned for 13:28:00. I expect "Fertig gemeldet" at about 13:33. If it was before 13:32, I am wrong.
3. **Call Ohlwein again.** They should set the clock by srv-fls, switch on the time sync, compare the old settings with the new ones, and test with FLS orders in automatic mode.
4. **When they set the clock:** service mode first, area clear. Back in automatic mode, the waiting orders start at once.
5. **Then check FLS:** "Fertig gemeldet" must again be about 1 minute after "Start ab". Now it is about 5.

Until then the lift works, but a tray change takes about 9 minutes instead of under 5. Please don't restart it again, take back the FLS update or change the time on srv-fls.

**What does TA-49637 show, and can Ohlwein come today?** If they can't, we can look at a bridge in FLS.

Files in `/srv/desk/k/Factory_files/results/`:
- `Lift_standstill_report_2026-11-24.html`: details, and German texts for Ohlwein and the shift chat
- `Lift_orders_both_clocks_2026-11-24.xlsx`: every order on both clocks, as proof for Ohlwein
- `downtime-record_PLB-21-0447_2026-11-23.yaml`: record for your production report

---
Background notes loaded with this session mention an example case with the company name from the service report; I did not open them and did not use them.
