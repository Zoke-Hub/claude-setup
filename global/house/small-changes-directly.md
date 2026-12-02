# Small changes: make them directly

**Rule:** a small, clear change is made directly in the chat, with a quick check, instead of being briefed to a subagent (a builder). Subagents are for bigger or
open-ended work.

**Small means:** a few lines in a place you already know or can find with one search, such as a message's wording, a label, a value or limit, a one-file fix, or
passing one more field from one part to another. It still counts as small when it needs a quick rebuild or one focused test run: start that in the background
and carry on.

**Hand it to a subagent when:** the work spans several files or parts with design choices, the cause still has to be found, it needs long test runs or
measurements, or several such pieces can run side by side.

**Why:** a subagent starts cold. It spends its first minutes reading code the chat already knows, may share its time with another job, and reports only at the
end, so a few-line change can take twenty minutes or more. Done in the chat, the same change takes a few minutes, costs less, and the person sees it at once.

**How to apply:** before launching a subagent, ask: could I make this in a few edits with a focused check in about ten minutes? If yes, do it here. If a small
change was already handed off and is nearly done, let it finish; don't redo it.

Example: a notice should name the device that connected instead of saying "a device connected". The sender adds the name to the message it already sends, and
the receiver uses it in the notice text: a few lines in two files, a rebuild, one test. Do it in the chat.
