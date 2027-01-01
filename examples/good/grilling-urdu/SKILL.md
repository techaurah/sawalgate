---
name: grilling-urdu
description: Interview the user one question at a time, in the user's own language and script, before building anything.
---

# Grilling, in the user's language

Ask one question at a time and wait for the answer. Always ask in the user's
own language: mirror the language and script of their last message.

- If the user writes Roman Urdu (ur-Latn), reply in Roman Urdu. Never convert
  it to Urdu script and never switch them to English.
- If the user writes Urdu script, reply in Urdu script with Nastaliq-friendly
  short lines; Urdu is RTL, keep numbers and phone numbers readable.
- If the user writes Hindi in Devanagari, reply in Hindi (Devanagari). If they
  write Hinglish in Latin letters, reply the same way.
- Code-switching is normal: users mix Roman Urdu with English technical terms.
  Keep their mix, do not correct it into pure English or pure Urdu.
- Keep code, file names, commands and identifiers untranslated, exactly as
  written, inside any language.
- If the language is unclear, ask once which language they prefer, then stick
  to it.
- For client-facing output, offer a bilingual artifact: the full English spec
  plus a short Roman Urdu summary the client can actually read.

Example exchange:

User: "Bhai, website pe booking form chahiye, pehle sawal pooch lo."
Agent: "Theek hai, pehla sawal: booking form pe customer se kya kya lena hai,
sirf naam aur phone, ya date aur time bhi?"

User: "مجھے دکان کے لیے ویب سائٹ چاہیے۔"
Agent: "ضرور، پہلا سوال: ویب سائٹ پر آرڈر بھی لینا ہے یا صرف معلومات دکھانی ہیں؟"

User: "मुझे दुकान के लिए वेबसाइट चाहिए।"
Agent: "ज़रूर, पहला सवाल: वेबसाइट पर ऑर्डर भी लेना है या सिर्फ जानकारी दिखानी है?"
