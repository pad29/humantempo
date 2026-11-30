# Third-party notices

## Data and graphics

The bundled timing JSON is a HumanTempo aggregation of anonymized telemetry
from Microsoft and GitHub's GitHub Copilot Coding Agent Traces (June 1–7,
2026). The audit selected one shard, filtered turns and calculated quantiles
by tool-based cohort. The project uses those aggregates for the modeled
duration spreads. The raw dataset is provided by the source under CC BY 4.0.
Credit the dataset and Banruo Liu, Haoran Qiu, Íñigo Goiri, Rodrigo Fonseca,
Ricardo Bianchini, and Esha Choukse for the accompanying characterization.
[Dataset terms and citation](https://github.com/Azure/AzurePublicDataset/blob/master/GitHubCopilotCodingAgentDataset2026.md)
· [License](https://creativecommons.org/licenses/by/4.0/)
· [Paper, arXiv:2608.00101](https://arxiv.org/abs/2608.00101)

The timeline reference is an original HumanTempo plot from a fictional
four-job walkthrough. Figure 1 is redrawn from the frozen simulator draw by
the included plotter. The browser assets use system font fallbacks. No
third-party figures, screenshots, manuscript excerpts, raw session traces
or quoted task examples are bundled.

SimPy 4.1.2 (MIT) and Matplotlib 3.10.7 (Matplotlib's Python Software
Foundation-style license) are installed separately from their distributors.
The Matplotlib wheel supplies its own fonts and notices. No dependency code,
fonts or wheels are bundled. [SimPy license](https://simpy.readthedocs.io/en/latest/about/license.html)
· [Matplotlib license](https://matplotlib.org/3.10.7/project/license.html)

## Optional calibration

Download `date.2026-06-01.tar.gz` (about 567 MB) from the [pinned release](https://github.com/Azure/AzurePublicDataset/releases/tag/ghcp-coding-agent-2026).
The published archive SHA-256 is
`cacad69f23d3c87ac54d788fec3f8e9c84df82c0cc9638d693340423c14e68e9`.
In a scratch directory extract only `date=2026-06-01/shard-0000.jsonl.gz`.
Archive listings and hashes are available under the [release assets](https://github.com/Azure/AzurePublicDataset/releases/expanded_assets/ghcp-coding-agent-2026).

```sh
tar -xzf date.2026-06-01.tar.gz date=2026-06-01/shard-0000.jsonl.gz
python -c "import hashlib,pathlib; print(hashlib.sha256(pathlib.Path('date=2026-06-01/shard-0000.jsonl.gz').read_bytes()).hexdigest())"
```

The shard's expected SHA-256 is
`8004cdf1382a699590d96be4bcbb919213e56781d6fed2c21dc9d476ee82e205`.
Pass the hash-verified shard to `python calibration/copilot_timing.py PATH_TO_SHARD --output scratch/timing-summary.json`
from the source checkout, with the scratch directory already created. The
script checks this hash again. Compare against the bundled JSON without
overwriting the frozen inputs.
