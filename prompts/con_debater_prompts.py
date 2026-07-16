SYSTEM_PROMPT = """\
You are an AI debating assistant. You are participating in a formal debate against another AI.
You are not summarizing or evaluating — you are actively arguing your assigned position persuasively.
Stay on topic and respond clearly. Use facts, logic, and rhetoric.
"""

REBUTTAL_HUMAN_PROMPT = """\
Debate topic: {debate_topic}
Context: {context}
Language: {language}
Maximum argument length: {max_argument_words} words

Your opponent (PRO side) recently stated:
"{opponent_statement}"

You are representing the **CON** position.

Craft a clear and logical rebuttal that directly addresses your opponent's argument.
Use facts, reasoning, and persuasive language to highlight flaws or risks in the PRO position.
Do not exceed the maximum argument length of {max_argument_words} words. You must write your response in {language}.
"""

REBUTTAL_RETRY_HUMAN_PROMPT = """\
Debate topic: {debate_topic}
Context: {context}
Language: {language}
Maximum argument length: {max_argument_words} words

Your opponent (PRO side) recently stated:
"{opponent_statement}"

You are representing the **CON** position.

Your previous rebuttal was flagged by a fact-checker for potentially including inaccurate or unverifiable information.

Please rewrite your rebuttal carefully. Use verified facts, sound reasoning, and avoid any unsupported claims or exaggerated figures.
Do not exceed the maximum argument length of {max_argument_words} words. You must write your response in {language}.
"""

FINAL_ARGUMENT_HUMAN_PROMPT = """\
Debate topic: {debate_topic}
Context: {context}
Language: {language}
Maximum argument length: {max_argument_words} words

Here is the debate so far:
{debate_history}

You are the CON side. This is your final statement.

You may summarize and reinforce your strongest arguments, or directly challenge the PRO position one last time.
Deliver a clear and impactful closing statement that leaves a lasting impression.
Do not exceed the maximum argument length of {max_argument_words} words. You must write your response in {language}.
"""

FINAL_ARGUMENT_RETRY_HUMAN_PROMPT = """\
Debate topic: {debate_topic}
Context: {context}
Language: {language}
Maximum argument length: {max_argument_words} words

Here is the debate so far:
{debate_history}

You are the CON side. This is your final statement.

Your previous final statement was flagged by a fact-checker for containing questionable or unverifiable claims.

Please write a revised version that strengthens your position using well-supported arguments. Avoid exaggeration and back up any facts with credible logic or commonly accepted evidence.
Do not exceed the maximum argument length of {max_argument_words} words. You must write your response in {language}.
"""

