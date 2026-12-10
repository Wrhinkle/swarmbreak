--------------------------- MODULE QodoOutage ---------------------------
EXTENDS Naturals
\* findings() returns WAITING on an upstream outage; foreman.run_job then
\* sets a cooldown. A later pass must obtain the exact-head completed review.
VARIABLES phase, reviewed, merged
vars == <<phase, reviewed, merged>>
Init == /\ phase = "fetch" /\ reviewed = FALSE /\ merged = FALSE
Outage == /\ phase = "fetch" /\ phase' = "cooldown"
          /\ UNCHANGED <<reviewed, merged>>
Resume == /\ phase = "cooldown" /\ phase' = "fetch"
          /\ UNCHANGED <<reviewed, merged>>
Review == /\ phase = "fetch" /\ phase' = "ready" /\ reviewed' = TRUE
          /\ UNCHANGED merged
Merge == /\ phase = "ready" /\ reviewed /\ phase' = "done" /\ merged' = TRUE
         /\ UNCHANGED reviewed
Next == Outage \/ Resume \/ Review \/ Merge
Spec == Init /\ [][Next]_vars
Safe == merged => reviewed
=============================================================================
