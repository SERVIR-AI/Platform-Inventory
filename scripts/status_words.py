"""One set of status words and colours for Global Risk, Food Security and NRM.

Every tab uses these, so the same colour always means the same thing.
"""

# state: label, colour class, meaning
WORDS = {
    "live": ("Live", "fs-live", "a result of this platform answers questions on the SERVIR MCP"),
    "passed": ("Passes in part", "s-live", "passes its test in some places, and not in others"),
    "test": ("In testing", "fs-test", "has run on real data, with no clear verdict yet"),
    "runs": ("Built, not tested", "s-build", "the code runs, and nobody has tested the results yet"),
    "failed": ("Failed its test", "s-gap", "runs on real data, and is held back because it missed the mark"),
    "tool": ("Existing tool", "s-partner", "a SERVIR or partner tool to start from, not tested by us"),
    "wait": ("Waiting for data", "fs-wait", "the data or the science is not good enough yet"),
    "none": ("Not built yet", "fs-none", "planned, no code yet"),
    "each": ("Tested each time", "s-na", "a helper that sends a test with every answer, or is a test itself"),
}
# where a service sits on its way to the SERVIR MCP
STEPS = [
    ("In code", "someone on the team can run it"),
    ("Callable", "it has a named command or service, on one computer"),
    ("Registered", "it is packaged and listed on the shared platform"),
    ("Data on the MCP", "its map, table or formula can be cited in an answer"),
    ("Runs from the MCP", "a question can start the job"),
]


def word(key: str, label: str = "", meaning: str = "") -> tuple[str, str, str]:
    """A shared status, with a more exact label or meaning where a tab needs one."""
    name, cls, text = WORDS[key]
    return label or name, cls, meaning or text
