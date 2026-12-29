------------------------------ MODULE SaveRetry ------------------------------
EXTENDS Naturals

CONSTANT Deduplicate
VARIABLES phase, attempt, writes

vars == <<phase, attempt, writes>>

Init ==
    /\ phase = "Ready"
    /\ attempt = 0
    /\ writes = 0

Submit ==
    /\ phase \in {"Ready", "Retryable"}
    /\ attempt < 2
    /\ attempt' = attempt + 1
    /\ phase' = "Pending"
    /\ UNCHANGED writes

FailBeforeCommit ==
    /\ phase = "Pending"
    /\ attempt = 1
    /\ phase' = "Retryable"
    /\ UNCHANGED <<attempt, writes>>

Commit ==
    /\ phase = "Pending"
    /\ phase' = "Committed"
    /\ writes' = IF Deduplicate /\ writes > 0 THEN writes ELSE writes + 1
    /\ UNCHANGED attempt

LoseAcknowledgement ==
    /\ phase = "Committed"
    /\ attempt = 1
    /\ phase' = "Retryable"
    /\ UNCHANGED <<attempt, writes>>

Acknowledge ==
    /\ phase = "Committed"
    /\ phase' = "Saved"
    /\ UNCHANGED <<attempt, writes>>

Finish ==
    /\ phase = "Saved"
    /\ UNCHANGED vars

Next == Submit \/ FailBeforeCommit \/ Commit \/ LoseAcknowledgement
        \/ Acknowledge \/ Finish

TypeOK ==
    /\ phase \in {"Ready", "Pending", "Retryable", "Committed", "Saved"}
    /\ attempt \in 0..2
    /\ writes \in 0..2

AtMostOneWrite == writes <= 1
AcknowledgementHasWrite == phase = "Saved" => writes >= 1

=============================================================================
