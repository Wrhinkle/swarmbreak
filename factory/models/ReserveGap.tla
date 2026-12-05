---------------- MODULE ReserveGap ----------------
EXTENDS Naturals, TLC
\* Maps to manager.opened: keep a pending reserve; allow a gap only after expiry.
VARIABLES now, reserve
vars == <<now, reserve>>
Init == /\ now = 0 /\ reserve = 0
Tick == /\ now < 4 /\ now' = now + 1 /\ UNCHANGED reserve
Schedule == /\ reserve = 0
            /\ \E opening \in 1..4:
                 /\ opening > now
                 /\ (now >= 1 \/ opening = 1)
                 /\ reserve' = opening
            /\ UNCHANGED now
Next == Tick \/ Schedule
Spec == Init /\ [][Next]_vars
TypeOK == /\ now \in 0..4 /\ reserve \in 0..4
NoEarlyGap == now = 0 => reserve \in {0, 1}
====
