# Never write PAN, Aadhaar or OTP in chat, logs or docs

## PAN number in output
pattern: builtin:pan
reason: PAN is client personal data and must not appear in chat, logs or shared files.
severity: high

## Aadhaar number in output
pattern: builtin:aadhaar
reason: Aadhaar is client personal data and must not appear in chat, logs or shared files.
severity: high

## OTP code written out
pattern: builtin:otp
unless: `(?i)\b(not|never|without|mat|nahi|do not)\b`
reason: OTP codes must not be written in chat, logs or docs.
severity: high
