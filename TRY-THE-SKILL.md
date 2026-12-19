# Try HumanTempo

HumanTempo coordinates reviews around your availability.
[Download the skill ZIP](https://github.com/pad29/humantempo/releases/latest/download/humantempo-skill.zip)
or copy the `skills/humantempo/` folder from this repository. The same folder
works with hosts that support the Agent Skills format.

| Host | Install and invoke |
|---|---|
| Claude Code | Extract `humantempo/` into the project's `.claude/skills/` and run `/humantempo`. [Claude Code skills](https://code.claude.com/docs/en/skills#choose-where-skills-load) |
| OpenAI Codex | Extract the same folder into the project's `.agents/skills/` and select `$humantempo` or choose it from `/skills`. [Codex skills](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) |
| ChatGPT with skill uploads enabled | Go to **Plugin Directory → Skills → Add → Upload from your computer**. Use the skill-only ZIP if your uploader accepts it, then select the installed skill with `@`. Availability depends on the workspace. [ChatGPT Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| Another Agent Skills host | Follow its install instructions with the unchanged `humantempo/` folder. [Agent Skills format](https://agentskills.io/specification) |
| Chat without skill installation | Attach or paste the contents of `SKILL.md` and ask the assistant to follow it in the current conversation. Include the optional timeline reference if the host accepts images. |

For a local project, check that the installed folder contains `SKILL.md`,
`LICENSE`, and `assets/timeline-reference.png`. If the skill is missing, check the directory
and start a fresh project session. To uninstall, remove only that installed
skill folder, or use your host's skill manager for an uploaded skill.
The host's support for editable files, links, images, workers and wake-ups
determines which features are available. A chat-only host can keep the agenda
and a resume cue in the conversation and refresh it when you return.

Open the linked `HUMANTEMPO-agenda.md` alongside chat if your host can create
and show it. Otherwise use the in-chat agenda. At kickoff, look for the
timeline, as-of time and next action.

> Use HumanTempo for a fictional two-task review. Use a simulated local clock at
> 4:00 PM, a 4:00–4:15 PM review window, and a hard stop at 4:15. A is a draft
> briefing ready for me to inspect. B is an independent source check. A needs a
> final consistency check after I report my inspection. Give me a timeline and
> an agenda. Simulate the work from my reports. The final approval is mine.

Reply with each update in the same conversation:

- “At 4:04, I inspected A and it passed. Its final check is running. B is still
  checking.” A should be waiting, and the inspection should leave the active agenda.
- “At 4:08, the final check passed on the same draft. B is still checking.”
  A should offer the owner's approval decision. Check that the timeline and
  next action agree. If you have a live agenda, keep its link open for both updates.

An earlier candidate was tested in Claude Code CLI, and the author used review
timelines in Agent Orchestrator. Those observations cover those configurations.
Check installation and the agenda on your own host. A text timeline is usable
when the host has no inline image support.

For feedback, [open an issue](https://github.com/pad29/humantempo/issues) with
your host and version, the expected and actual behavior, and a fictional example.

## Optional Slack replies

Start with the usual review plan. To opt in, agree on a dedicated private
channel, who sends and who may answer, and which decisions qualify during
which times. The default is quiet time. A host with Slack sending, thread and
channel reads, and same-session scheduling can follow the
[native Slack workflow](skills/humantempo/references/slack-mcp.md). It checks
for replies only while an authorized question is open. Replies can go in
the original thread or in the designated channel.

Example request to give the coordinator once your route is ready:

> Keep my time protected until 3 PM Central. From 3 to 3:30, you may send
> one high-value question in our agreed private Slack channel if it meets
> the interruption criteria. I'll answer there if convenient. Otherwise,
> save it for our next review at 4 PM.

For a personal Windows setup with Agent Orchestrator, the optional
[local bridge](skills/humantempo/references/slack-replies.md#personal-windows-setup)
handles replies in the original thread. The
[one-way webhook](skills/humantempo/references/exceptions.md#optional-one-way-windows-slack-webhook)
can send alerts with answers handled in your coordinator session.
