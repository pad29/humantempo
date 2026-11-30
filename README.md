# HumanTempo

HumanTempo studies how to coordinate AI work around human availability. This
repository pairs a live coordinator skill with a discrete-event simulator.
The skill guides how a host presents work, waits for decisions, and resumes.
The simulator evaluates scheduling policies on synthetic tasks under explicit
assumptions. The skill runs independently of the simulator.

## Try the skill

Install the `skills/humantempo/` folder in a host that supports Agent Skills, or
use its instructions in an ordinary chat. Use the fictional two-task exercise
to see how the next action changes.
[Download the skill ZIP](https://github.com/pad29/humantempo/releases/download/v0.1.0/humantempo-skill-0.1.0.zip)
· [Skill setup, prompt, and removal](TRY-THE-SKILL.md)

## Reproduce the paper

Start with the editable two-task scenario. Then run the four frozen studies
and generate Figure 1. The simulator needs Python and SimPy and runs without
AI accounts or credentials. The [artifact index](ARTIFACTS.md) maps the outputs
to the manuscript and explains the evidence behind them.
[Download the reproduction ZIP](https://github.com/pad29/humantempo/releases/download/v0.1.0/humantempo-reproduction-0.1.0.zip)
· [Simulator quickstart and frozen run](REPRODUCE.md)

Use the [citation metadata](CITATION.cff) to cite this source version.
The project-authored code, skill instructions, and original graphics use the
[MIT license](LICENSE). See the [third-party notices](THIRD_PARTY_NOTICES.md)
for upstream data provenance and terms.

For feedback, [open an issue](https://github.com/pad29/humantempo/issues).
Include the command or skill host and version, expected and actual behavior,
and a synthetic example.
