# Never reuse one return's OTP for another return

pattern: `(?i)\b(re-?us(e|ed|ing)|same|previous|old|earlier)\b[^\n]{0,30}\b(otp|evc)\b|\b(otp|evc)\b[^\n]{0,30}\b(re-?us(e|ed|ing)|again|another return|other return|second return|next return)\b`
reason: Each return needs its own fresh OTP. An OTP from one return must never be used for another.
severity: high
