"""Build the input fields shared by the order and surrounding-criteria runs."""


DIMENSION_STRATEGIES = {
    "comprehensiveness": """维度专属评审策略：覆盖性检查。

本维度评估文档是否系统覆盖任务和具体准则要求的关键方面。
打分前，请在内部按以下路径检查每条准则：
1. 这条准则要求覆盖哪些关键方面？
2. 文档是否明确覆盖了这些方面？
3. 相关内容只是简单提到、部分展开、基本覆盖，还是充分覆盖？
4. 是否存在会明显降低分数的关键遗漏？

常见误判提醒：不要因为文章篇幅长、章节多、术语多，或信息量大但偏离任务，就给全面性高分。高分必须来自任务关键方面被系统、实质地覆盖。""",
    "insight": """维度专属评审策略：深度与洞察检查。

本维度评估文档的分析深度和判断价值。请在内部区分以下层次：
1. 事实罗列。
2. 分类整理或信息组织。
3. 对关系、机制、原因、权衡或影响的分析。
4. 有支撑的批判性、综合性、前瞻性或独到洞察。

评审时请检查：文档是否解释了“为什么”和“如何”？是否超越资料汇总？结论是否有前文支撑？是否识别机制、趋势、矛盾、局限或未来影响？

常见误判提醒：不要把信息丰富、语言学术化、引用多或术语复杂直接等同于有洞察。本维度应严格评分。""",
    "instruction_following": """维度专属评审策略：硬性要求遵循检查。

本维度只评估文档对用户显式任务要求的遵循程度。请把原始任务和当前准则当作验收清单。
打分前，请在内部检查：
1. 任务明确提出了哪些要求？
2. 要求的范围、对象、数量、格式、理论维度、输出结构和重点是否满足？
3. 是否存在遗漏、偏离、数量错误或跑题内容？

常见误判提醒：内容质量好、表达流畅或分析深入，不能弥补没有遵守指令的问题。本维度只评价任务要求的完成度，不评价观点质量或文字水平。""",
    "readability": """维度专属评审策略：阅读体验与表达结构检查。

本维度从读者体验和表达清晰度出发评分，并与内容覆盖度、分析深度解耦。
打分前，请在内部检查：
1. 结构是否清楚、易于跟随？
2. 标题、段落、列表和表格是否帮助理解？
3. 语言是否准确、简洁、连贯，并符合任务所需的专业程度？
4. 是否存在冗余、逻辑跳跃、无支撑偏见、逻辑谬误，或增加阅读负担的表达方式？

常见误判提醒：不要因为内容全面或观点深刻就给可读性高分；也不要因为观点一般就自动降低可读性。文章可以“内容一般但清楚易读”，也可以“内容丰富但组织混乱”。""",
}


def aeollm2_context(dimension, task, response, scale):
    """Use the recorded strategy and a caller-supplied dimension scale."""
    return {"dimension": dimension, "task": task, "response": response,
            "scale": scale, "strategy": DIMENSION_STRATEGIES[dimension]}


def ruverbench_input(question, response):
    """Wrap the supplied question and AI response without altering either text."""
    return f"<Question>\n{question}\n</Question>\n\n<AI_Response>\n{response}\n</AI_Response>"


def ruverbench_criteria(requirements):
    """Convert (stable criterion ID, point) pairs in original order to render inputs."""
    return [{"id": key, "text": point.replace("\n", " ")} for key, point in requirements]


def helpsteer2_input(prompt, response):
    """Wrap the prompt and final candidate response using the run delimiters."""
    return (
        f"<BEGIN_PROMPT>\n{prompt}\n<END_PROMPT>\n\n"
        f"<BEGIN_CANDIDATE_RESPONSE>\n{response}\n<END_CANDIDATE_RESPONSE>"
    )


# These strings and their order are part of the experimental prompt.
_ATTRIBUTE_GUIDELINES = {
    "helpfulness": (
        "Overall usefulness and alignment with what the prompt asks. "
        "4=completely aligned and extremely helpful; 3=mostly helpful; 2=partially helpful; "
        "1=mostly unhelpful but slightly usable; 0=not helpful at all."
    ),
    "correctness": (
        "Factual correctness and completeness, including following the requested task. "
        "4=fully correct and complete; 3=mostly correct with small omissions; "
        "2=mixed correctness or material omissions; 1=mostly wrong or incomplete; "
        "0=completely wrong, irrelevant, or the requested task was not attempted."
    ),
    "coherence": (
        "Clarity, logical flow, and self-consistency. "
        "4=perfectly clear and coherent; 3=mostly clear; 2=some unclear or inconsistent sections; "
        "1=mostly incoherent or unclear; 0=incomprehensible."
    ),
    "complexity": (
        "Complexity of the language and domain expertise reflected in the response; this is not a quality score. "
        "4=expert technical language; 3=advanced college/domain language; 2=intermediate; "
        "1=simple; 0=basic language understandable to nearly anyone."
    ),
    "verbosity": (
        "Amount of detail and wordiness relative to what the prompt requests; this is not a quality score. "
        "4=particularly verbose or extensive; 3=moderately long; 2=average/adequate length; "
        "1=quite short; 0=maximally succinct and direct."
    ),
}


def helpsteer2_criteria():
    """Return a fresh list of the five attributes and their 0–4 scale anchors."""
    return [{"id": key, "text": text} for key, text in _ATTRIBUTE_GUIDELINES.items()]
