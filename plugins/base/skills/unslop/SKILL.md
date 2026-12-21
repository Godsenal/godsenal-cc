---
name: unslop
description: "Rewrites prose to remove AI writing tells (filler, hedging, AI vocabulary, em dashes, Korean 번역투), keeping meaning and tone. Use on PR titles and bodies, commit messages, docs, or a reply before it goes out, or when asked to unslop."
---

# Unslop

Ported from pstack's `unslop` (MIT), with Korean tells added. Rewrite the text so none of the patterns below remain; keep the meaning, the facts, and the intended tone. Return the rewritten text, not a list of what changed, unless asked.

**Fix the wording, never the content.** Don't bring a fact, number, or claim in from elsewhere in the document, and don't delete, merge, or move a sentence that carries one, a card, or a section. A rule below that would need that becomes a `확인 필요:` line in your reply, never applied. Removing filler words and stock phrases that carry no fact is wording.

## 출력 언어

사용자에게 보이는 텍스트(설명, 요약)는 **한국어**로 쓴다. 다듬는 대상 글은 원래 언어를 유지한다 — 영어 PR은 영어로, 한국어 문서는 한국어로. 코드·식별자·경로·명령어는 그대로 둔다. 사용자가 다른 언어로 요청하면 그 언어를 따른다.

## Content

- **Superficial -ing phrases** ("highlighting…", "ensuring…", "showcasing…"). Delete, or say what actually happens.
- **Vague attributions** ("experts believe", "industry reports suggest"). Name the source if the text names it; otherwise drop the attribution words and flag it.
- **Generic conclusions** ("the future looks bright"). Drop the stock phrase; keep any claim in it.
- **Says how it feels, not what it does.** Use the mechanism or number the same sentence already gives. If the sentence could appear unchanged in another project's docs, flag it.

## Language

- **AI vocabulary**: additionally, crucial, delve, enhance, fostering, garner, intricate, landscape, pivotal, robust, seamless, showcase, tapestry, testament, underscore, vibrant. Use the plain word.
- **Plain words over fancy ones**: use (utilize, leverage), help (facilitate), is/has (serves as, stands as, boasts, features), if (in the event that), because (due to the fact that), to (in order to). Delete filler that carries no fact ("it is important to note that").
- **Abstract metaphor nouns**: substrate, wedge, vector, locus, nexus, primitive (as a noun), harness, surface ("API surface"), scaffolding, paradigm, north star, flywheel, ratchet. Pick the concrete word.
- **Mannered prose**: aphorisms, rhetorical fragments, personified code ("the plan holds it"), figurative verbs ("rides along"). Say it literally.
- **"Not just X, but Y"**, forced groups of three, synonym cycling (pick one name and repeat it), false ranges ("from X to Y" off any real scale).
- **Hedging stacks** ("could potentially be argued") → one hedge or none. **Adverbs propping a weak verb** ("significantly improves") → the stronger verb or the measured number.
- **Passive voice** where the actor is known → name the actor.

## Style

- **No em dashes, en dashes, or hyphen-as-dash**, and no parentheses standing in for one. End the sentence or use a comma.
- **No mid-sentence colon as a connector.** A colon before a list or an example is fine.
- **Inline-header lists** ("**Performance:** Performance improved…") → prose. A bold lead-in ending in a period followed by new detail is fine.
- **Boldface** only on the one thing that must not be missed. Sentence-case headings. No decorative emojis. Straight quotes.
- **Dense or over-compressed sentences.** One idea per sentence; write the articles, verbs, and words that arrows and abbreviations replaced.
- **Tables and bullets are prose too.** A cell or bullet that strings nouns, arrows, or terms only the author's session knows ("줄", "건별 연결", "토큰 추가") becomes a sentence a newcomer understands, saying what changed and why. Keep cells short by moving the explanation into a bullet, not by compressing it.
- **Chatbot and sycophantic phrases** ("I hope this helps!", "Great question!", "Let me know if…"), and openers that praise or agree ("You're right", "좋은 지적입니다"). Delete and answer directly.

## Korean

The same rules apply. **Before rewriting any Korean text, read [references/korean.md](references/korean.md) in full**: it holds the Korean forms with a before and after for each, including the tells a pass without it missed in a real Korean portfolio (formula slogans, forced groups of three, closing sections anyone could have written, long causal chains, monotone 합니다체, too-clean quotes and numbers, self-referential connectors, a sentence title on every small card), and the 번역투 (~에 대해, ~을 통해, ~되어지다, ~를 진행하다). It also says what to leave alone: a passage whose tell you can't name in one line, a weak pattern matched once, a slide's one claim headline, the author's own voice, and a statement's certainty, which is never hedged or hardened (a doubtful one gets `확인 필요:` instead); and it ends with one diff check against the original, not a second rewrite.

What only the author knows (whether a quote is verbatim, whether a number really came out that neat) is never rewritten or invented: list it after the rewritten text as `확인 필요:` lines, in your reply and never inside a file you rewrite in place.
