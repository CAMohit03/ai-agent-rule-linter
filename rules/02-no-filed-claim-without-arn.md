# Never call a return "filed" without an ARN or acknowledgement

pattern: `(?i)\b(filed|submitted)\b|\bfiling (is )?(done|complete)`
unless: `(?i)\bARN\b|acknowledg|\bAA\d{13}[A-Z]\b|\bnot (yet )?filed\b`
window: 2
reason: A return counts as filed only when there is an ARN or acknowledgement number.
severity: high
