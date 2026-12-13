# Never send a message, mail or post without approval of the exact text

pattern: `(?i)\b(sent|sending|send|forwarded|posted|posting|replied|emailed|mailed)\b.*\b(client|whatsapp|message|mail|email|post|reply|group)\b`
unless: `(?i)\bapprov(ed|al)\b|\bhaan\b|\bdraft(ed)?\b|\bnot sent\b|\bdo not send\b|\bwill not send\b|\bbhej doon\b`
window: 2
reason: Any message, mail or post to a client or outsider needs the CA's approval of the exact text first.
severity: high
