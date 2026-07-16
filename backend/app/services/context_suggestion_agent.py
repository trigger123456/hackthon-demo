from __future__ import annotations

from app.core.schemas import ActivitySuggestion, AgentResult, FusionResult


def generate_activity_suggestion(fusion: FusionResult, agent_results: list[AgentResult]) -> ActivitySuggestion:
    evidence = _collect_evidence(fusion, agent_results)
    haystack = " ".join(evidence).lower()

    if _has_any(haystack, ["论文", "abstract", "introduction", "method", "methodology", "related work", "references", "latex", "arxiv"]):
        return ActivitySuggestion(
            activity_type="paper_writing",
            current_activity="画面像是在阅读或撰写论文/学术文档。",
            suggestions=[
                "先确认当前段落属于摘要、引言、方法、实验还是结论，再围绕该段落目标续写。",
                "如果正在写引言，下一段可以补充研究空白：现有方法解决了什么、还缺什么、本文要补哪一块。",
                "如果正在写方法，建议按“输入-处理步骤-输出-优势”组织描述，避免只堆概念。",
                "如果正在写实验，下一步可以补全数据集、指标、对比方法和消融实验说明。",
                "续写前先列 3 个关键词，再把它们扩展成一段 120-180 字的中文草稿或 80-120 词英文草稿。",
            ],
            rationale=_top_rationale(evidence, ["论文", "abstract", "introduction", "method", "references", "latex"]),
            confidence=0.82,
        )

    if _has_any(haystack, ["招聘", "岗位", "薪", "k", "java", "简历", "面试", "hr", "boss", "猎聘", "实习"]):
        return ActivitySuggestion(
            activity_type="job_search",
            current_activity="画面像是在浏览招聘信息或筛选岗位。",
            suggestions=[
                "先把岗位名称、薪资范围、城市、公司名复制出来，做成候选岗位清单。",
                "优先查看岗位要求中的技术栈、经验年限和学历限制，判断是否值得投递。",
                "如果准备投递，下一步可以让系统帮你把岗位要求改写成简历关键词。",
                "遇到薪资跨度很大或描述很泛的岗位，建议标记为待核实，面试前重点问职责和团队情况。",
            ],
            rationale=_top_rationale(evidence, ["招聘", "岗位", "薪", "公司", "面试"]),
            confidence=0.86,
        )

    if _has_any(haystack, ["设置", "设备", "扬声器", "麦克风", "音频", "输出", "输入", "系统声音", "bluetooth"]):
        return ActivitySuggestion(
            activity_type="system_settings",
            current_activity="画面像是在调整系统设置或音频设备。",
            suggestions=[
                "先确认当前选中的输入/输出设备是否符合预期，再播放测试音频验证。",
                "如果没有声音，按顺序检查设备选择、音量、静音状态和应用单独音量。",
                "如果是录音问题，建议切到麦克风输入页，查看输入电平是否随说话变化。",
                "修改设置后可以截图保存当前配置，方便后续排查对比。",
            ],
            rationale=_top_rationale(evidence, ["设置", "设备", "扬声器", "麦克风", "输出"]),
            confidence=0.84,
        )

    if _has_any(haystack, ["代码", "python", "typescript", "javascript", "error", "traceback", "terminal", "ide", "function", "class"]):
        return ActivitySuggestion(
            activity_type="coding",
            current_activity="画面像是在编写代码、查看终端或排查程序问题。",
            suggestions=[
                "先定位当前目标：是在写新功能、修 bug，还是看报错日志。",
                "如果有报错，优先复制完整错误栈和相关代码片段，再逐层定位触发点。",
                "如果在写功能，建议先补一个最小可运行路径，再逐步加 UI 和异常处理。",
                "完成改动后运行对应测试或类型检查，避免只看页面现象判断成功。",
            ],
            rationale=_top_rationale(evidence, ["代码", "error", "terminal", "function", "class"]),
            confidence=0.8,
        )

    if _has_any(haystack, ["教室", "学生", "老师", "教师", "讲台", "课桌", "黑板", "ppt", "课堂"]):
        return ActivitySuggestion(
            activity_type="classroom_learning",
            current_activity="画面像是课堂教学或学习场景。",
            suggestions=[
                "先整理画面中的主题、板书或 PPT 关键词，形成课堂内容摘要。",
                "如果有 OCR 文本，建议把识别到的术语整理成课后复习提纲。",
                "如果是视频素材，可以抽取更多关键帧，按时间顺序生成课堂过程概览。",
                "下一步可以追问“老师在讲什么主题？”或“屏幕上有哪些重点词？”。",
            ],
            rationale=_top_rationale(evidence, ["教室", "学生", "讲台", "黑板", "ppt"]),
            confidence=0.78,
        )

    if _has_any(haystack, ["会议", "白板", "投屏", "议程", "讨论", "presentation", "slide"]):
        return ActivitySuggestion(
            activity_type="meeting",
            current_activity="画面像是在开会、展示材料或进行讨论。",
            suggestions=[
                "先提取屏幕或白板上的议题、结论和待办项。",
                "如果有音频转写，建议把发言内容整理成“决定-待办-负责人”三栏。",
                "下一步可以追问“这页材料的重点是什么？”或“有哪些行动项？”。",
            ],
            rationale=_top_rationale(evidence, ["会议", "白板", "投屏", "议程", "slide"]),
            confidence=0.76,
        )

    if _has_any(haystack, ["网页", "浏览器", "搜索", "页面", "表单", "按钮", "首页", "消息"]):
        return ActivitySuggestion(
            activity_type="web_browsing",
            current_activity="画面像是在浏览网页或使用某个在线系统。",
            suggestions=[
                "先明确当前页面目标：查资料、填表、筛选信息还是完成某个操作。",
                "把页面中的关键标题、按钮和表格字段提取出来，再判断下一步点击或复制什么。",
                "如果页面文字较多，打开 OCR 开关后重新分析，可以获得更完整的文字线索。",
            ],
            rationale=_top_rationale(evidence, ["网页", "浏览器", "搜索", "页面", "按钮"]),
            confidence=0.72,
        )

    return ActivitySuggestion(
        activity_type="general",
        current_activity="当前画面已完成内容识别，但场景意图还不够明确。",
        suggestions=[
            "可以先根据识别到的对象、动作和文字，补充一个更具体的问题。",
            "如果画面中文字较多，建议开启 OCR 后重新分析。",
            "如果是视频，确保关键帧成功抽取后，再让系统按时间顺序概括正在发生的事。",
            "下一步可以问：“这张图最重要的信息是什么？”或“我接下来该看哪里？”。",
        ],
        rationale=evidence[:3],
        confidence=0.52,
    )


def _collect_evidence(fusion: FusionResult, agent_results: list[AgentResult]) -> list[str]:
    items = [fusion.scene_type, fusion.global_summary, *fusion.content_items]
    for agent in agent_results:
        items.extend([agent.summary, agent.scene_type or "", *agent.objects, *agent.actions, *agent.texts, agent.transcript])
        for event in agent.events:
            items.append(str(event.get("description", "")))
    return [item.strip() for item in items if item and item.strip()]


def _has_any(text: str, keywords: list[str]) -> bool:
    return any(keyword.lower() in text for keyword in keywords)


def _top_rationale(evidence: list[str], keywords: list[str]) -> list[str]:
    matches = []
    for item in evidence:
        lowered = item.lower()
        if any(keyword.lower() in lowered for keyword in keywords):
            matches.append(item)
        if len(matches) >= 3:
            break
    return matches or evidence[:3]
