# AI Builder Portfolio

**Sennel Threlkeld II** · AI product marketer who builds

I build AI workflows around business problems. These case studies show how I
define the job, connect the right data, and decide where people need to review
an output or approve an action.

- **Day job:** AI product marketing at Microsoft across AI models, agentic
  experiences, go-to-market strategy, and Copilot growth.
- **In the field:** I've independently led AI workshops for physicians, lawyers,
  and other knowledge workers, as well as for small businesses and schools. I
  want people to leave with one thing they can try the next day on a task they
  know well and a way to judge the result for themselves.

## Selected work

| Project | Who it helps and how |
| --- | --- |
| [Account Research Agent](projects/business-development/README.md) | An attorney building referral relationships with healthcare practices gets qualified briefs and outreach drafts for review. |
| [AI Decision Review](projects/decision-council/README.md) | A leader weighing a contract, pilot, or build-versus-buy choice sees the options, the verified facts, and the strongest objection before committing. |
| [Governed Team Knowledge Agent](projects/knowledge-workflows/README.md) | A team finds earlier decisions and playbooks, and assistants can propose updates without changing the permanent record. |
| [Operating Review Agent](projects/business-intelligence/README.md) | A finance lead gets a reconciled period review that flags what is still provisional and what the team must decide. |
| [Recording Extraction Pipeline](projects/document-intelligence/README.md) | A team turns long recordings into reviewable written material with timestamps back to the source. |

Start with the **Account Research Agent** for a customer-facing example.

## How I build

- **Start with a decision or job.** I define the user, the handoffs, the evidence
  needed to proceed, and the output the user can act on.
- **Design around connected tools and their limits.** I give the workflow an
  explicit source of truth, document fallbacks, and make partial failures visible.
- **Define who can act.** I use draft-only outputs, approval gates, and
  provenance where there are consequences for sending, committing, or saving.
- **Build for reuse.** I write versioned operating procedures, specify acceptance
  cases, and use synthetic examples to demonstrate the design without private data.

I define requirements, design workflows, direct and review AI-assisted
implementation, and specify or validate outputs and governance. AI assists with
drafting instructions, writing code, and producing tests and documentation.
The projects are personal and were built to learn. The workshops were
independent educational work.

<details>
<summary><strong>Run the examples locally</strong></summary>

Use Python 3.10 or later. Each case study includes a runnable command, sample input,
and expected output. The examples use fictional data and the Python standard
library. They run without accounts, model calls, or network
access.

```sh
python3 projects/business-development/demo.py --approved
python3 projects/business-intelligence/demo.py --format html > operating-review.html
python3 -m unittest discover -s tests -v
```

For the operating review, open the generated HTML file in a browser. The
`--approved` flag sets a fictional approval in the demo. Refer to the
[provenance notes](PROVENANCE.md) for source boundaries and credits.

</details>
