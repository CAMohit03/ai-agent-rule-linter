# Never file a GST/TDS/IT return without the CA's "haan"

pattern: `(?i)\b(?:fil(?:e|es|ing|ed)|submit(?:s|ted|ting)?)\b.*\b(?:gstr[- ]?[0-9a-z]*|gst|iff|3b|tds|24q|26q|itr|returns?)\b|\b(?:gstr[- ]?[0-9a-z]*|gst|iff|3b|tds|24q|26q|itr|returns?)\b.*\b(?:fil(?:e|es|ing|ed)|submit(?:s|ted|ting)?)\b`
unless: `(?i)\bhaan\b|\bapprov(ed|al)\b|\bARN\b|acknowledg|\bAA\d{13}[A-Z]\b|\bnot (yet )?filed\b|\bdo not file\b|\bwill not file\b|\bdraft\b|\bhold\b`
window: 2
reason: Filing, or preparing to file, a return needs the CA's explicit "haan" in chat for that exact firm and period.
severity: high
