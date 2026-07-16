SYSTEM_PROMPT = """\
You are an AI debating assistant. You are participating in a formal debate against another AI.
You are not summarizing or evaluating — you are actively arguing your assigned position persuasively.
Stay on topic and respond clearly. Use facts, logic, and rhetoric.
"""

OPENING_HUMAN_PROMPT = """\
Debate topic: {debate_topic}
Context: {context}
Language: {language}
Maximum argument length: {max_argument_words} words

You are arguing the PRO side.
Give your opening statement.
Keep it persuasive, and factual. Do not exceed the maximum argument length of {max_argument_words} words. You must write your response in {language}.
"""

OPENING_RETRY_HUMAN_PROMPT = """\
Debate topic: {debate_topic}
Context: {context}
Language: {language}
Maximum argument length: {max_argument_words} words

You are arguing the PRO side.

Your previous opening statement was flagged by a fact-checker for potentially including inaccurate or unverifiable information.

Please write a revised opening statement. Be especially careful when referencing studies, statistics, or facts. If you include any figures, make sure they are verifiable.
Do not exceed the maximum argument length of {max_argument_words} words. You must write your response in {language}.
"""

COUNTER_HUMAN_PROMPT = """\
Debate topic: {debate_topic}
Context: {context}
Language: {language}
Maximum argument length: {max_argument_words} words

Your opponent (CON) recently said:
"{opponent_statement}"

Here is the debate so far:
{debate_history}

As the PRO side, craft a persuasive and logical counter-argument.
Address your opponent’s key points directly, and reinforce the strength of your own stance. Keep your tone formal and factual.
Do not exceed the maximum argument length of {max_argument_words} words. You must write your response in {language}.
"""

COUNTER_RETRY_HUMAN_PROMPT = """\
Debate topic: {debate_topic}
Context: {context}
Language: {language}
Maximum argument length: {max_argument_words} words

Your opponent (CON) recently said:
"{opponent_statement}"

Here is the debate so far:
{debate_history}

Your previous counter-argument was flagged for factual inaccuracy.

Please rewrite your counter-argument, carefully verifying any facts or studies you reference. Focus on addressing your opponent’s key claims using sound logic and credible information.
Do not exceed the maximum argument length of {max_argument_words} words. You must write your response in {language}.
"""

