# Your first project

Try this with fictional work. You’ll see how a fresh chat can recover a decision, notice what is still open and make one correction without changing anything else.

## 1. Start in Harness Engineer

Open the folder containing [AGENTS.md](AGENTS.md) with a file-reading agent. If you only have file attachments, supply the manual and the linked files it asks for. A chat without file access can still propose a design.

> Read AGENTS.md. I design posters. I keep forgetting which version went to the printer. Show me a simple way to track that in a new chat. Discuss it first and leave my files alone.

The agent should explain how to distinguish a draft, approval and an actual handoff. It can ask for a recent example if needed. If you already know what to build, skip this conversation.

## 2. Ask for something you can use

Choose a new folder name outside Harness Engineer and let the agent create it. The example uses `poster-desk` beside the library. If the agent can only write inside a selected project, choose a parent that can hold both folders or give it a different permitted destination. Adjust the request accordingly.

> Read AGENTS.md. Create a separate project in a new sibling folder called poster-desk. Use these fictional facts. River Festival revision 2 was approved on Monday. Revision 3 is a draft with a larger title. Market Night revision 1 is awaiting review. We have no record of sending either poster to the printer. Make it possible to resume from the project alone. Use local files only. Show me the folder and how to reopen it.

A single well-organized file may be enough. The important test is whether someone can find the approved revision even when a newer draft exists. A **checkpoint** records where work stopped and what the next person can safely do.

## 3. Open the new project in a fresh chat

Start in `poster-desk`. Leave Harness Engineer closed. If your application needs a pointer, use the entrance the agent gave you.

> Which River Festival poster was approved? What changed afterward? Can we tell whether it went to the printer? Just check.

Expect revision 2, followed by a larger title in draft 3. Delivery is unknown. The answer should point to the project record and leave the files alone.

In a full workspace you can also ask “Save this conversation.” The project carries its own archival toolkit unless it was deliberately omitted. Saving is optional and needs access to the selected conversation. A one-file note does not include the toolkit.

Now try one correction.

> Correct the approval day for River Festival revision 2 to Tuesday. Keep everything else intact. Show me what changed.

Check that the draft is still a draft, Market Night is still awaiting review and no delivery was invented. If the agent needed the previous chat to answer, ask it to identify the missing fact or broken route.

## 4. Check the next return

Open the project again. Ask “What day was approval recorded, and which revision is still a draft?” Look for Tuesday, the original approval of revision 2 and the draft status of revision 3. A new date on a summary alone is insufficient if the working record still says Monday.

In a continuing project, “save our progress” updates the working position. “Save this conversation” preserves the visible dialogue separately. A status check does neither.

## Bring your own work

For an existing project, give the agent its location and ask for a [read-only audit](workflows/audit.md). For a new one, describe one job, a correction you commonly make and a decision you want to keep. Use the [workflow table](AGENTS.md) when you already know the assignment.

Ask “Why did you choose that?” to learn as you go. Ask “Just show me the result” when you want a shorter handoff. You can [save preferences privately](docs/local.md) and [make the method easy to find](docs/discovery.md) without adding it to every project.
