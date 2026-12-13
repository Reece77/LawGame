"""Conversations (PT-M28; ADR PT-0029): pitches, lateral interviews, pay talks, merger talks,
client crises and rainmakers' talks, on sim-core's `simcore.talks` (1.1, SC-0023).

The engine decides what can happen. A conversation's moves come from a closed set for each kind,
its effects from published tables in `balance.yaml` `talks:`, and its hidden scaling from draws
on PT's streams `talk_open`, `talk_delegate` and `talk_meeting`. Its outcome passes
`simcore.talks.bounds` before it moves anything, and it moves only existing levers. Not holding a
conversation is today's game.
"""
