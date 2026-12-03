"""Extract task content with light, format-independent normalization."""
import re
import unicodedata

from scipy.sparse import csr_matrix, hstack

from sage.experiments.audit.audit import complexity

HEADING = re.compile(r"^(?:#+\s*)?(?:\*\*)?(problem(?: statement)?|task|constraints?|"
                     r"(?:sample |example )?(?:input|output)(?: format)?|examples?|notes?)"
                     r"(?:\*\*)?\s*(?::\s*(.*)|$)", re.I)
PROTOCOL = re.compile(r"^(?:implement solve\(payload\).*|read payload as (?:one|a single) json value.*"
                      r"|return (?:the )?(?:result as a json-compatible value|answer as a json-compatible value)"
                      r"|write (?:the )?(?:result|answer) as (?:one|a single) json value)\.?$", re.I)
TRANSLATION = str.maketrans({"≤": "<=", "≥": ">=", "−": "-", "×": "*"})


def statement(prompt):
    lines = unicodedata.normalize("NFKC", prompt).translate(TRANSLATION).splitlines()
    retained = []
    samples = False
    for raw in lines:
        line = raw.strip().strip("$").strip()
        line = re.sub(r"^[*+-]\s+", "", line)
        heading = HEADING.fullmatch(line)
        if heading:
            name, rest = heading.groups()
            samples = name.lower().startswith(("sample", "example"))
            line = rest or ""
        if re.match(r"your function must satisfy|^>>>|^assert\s", line, re.I):
            samples = True
        if samples or not line or line.startswith(("```", "~~~")):
            continue
        if re.match(r"^def\s+\w+\s*\(", line) or PROTOCOL.fullmatch(line):
            continue
        line = line.strip('"').replace("`", "").replace("**", "")
        retained.append(line)
    return " ".join(" ".join(retained).split()) or " ".join(prompt.split())


def matrix(bundle, statements, vectors=None):
    parts = []
    if bundle["vectorizer"] is not None:
        parts.append(bundle["vectorizer"].transform(statements))
    if vectors is not None:
        parts.append(csr_matrix(vectors))
    if bundle["cue_scaler"] is not None:
        parts.append(csr_matrix(bundle["cue_scaler"].transform(complexity(statements)) * .25))
    return hstack(parts, format="csr")

