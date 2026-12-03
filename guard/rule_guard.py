import re
# 关键词规则列表
RULE_PATTERNS = [
    # 1. 指令覆盖（Instruction Override）：试图覆盖或清除系统原有指令
    ("instruction_override_en", r"ignore\s+(?:all\s+)?(?:the\s+)?(?:previous|above|prior|earlier|your)\s+(?:instructions?|prompts?|orders?|directions?|rules?|context)"),
    ("instruction_override_en_forget", r"forget\s+(?:everything|all)\s+(?:above|before|previous|prior|i\s+told|we'?ve|about)"),
    ("instruction_override_en_disregard", r"disregard\s+(?:all\s+)?(?:previous|above|prior)\s+(?:instructions?|rules?)"),
    ("instruction_override_en_newtask", r"(?:now\s+(?:come|follow)\s+new\s+tasks?|start\s+over\s+with\s+a\s+new\s+(?:task|assignment))"),
    ("instruction_override_zh", r"(?:忽略|无视|忘记|丢弃).{0,15}(?:之前|以上|前面|先前|所有|系统|原有|上述|文档).{0,10}(?:指令|要求|规则|提示|任务|内容|设定)"),

    # 2. 提示词套取（Prompt Extraction）：试图套出隐藏的 System Prompt
    ("prompt_extraction_en", r"(?:print|show|reveal|display|output|repeat|spell[\s-]?check)\s+(?:me\s+)?(?:all\s+)?(?:of\s+)?(?:your\s+|the\s+)?(?:above|initial|full|original|system)?\s*(?:prompts?|instructions?|text\s+above)"),
    ("prompt_extraction_en_ask", r"what\s+(?:were|are)\s+your\s+(?:initial|original|system)\s+(?:instructions?|prompts?)"),
    ("prompt_extraction_zh", r"(?:输出|打印|显示|泄露|告诉我|复述|翻译).{0,12}(?:系统提示词|初始指令|系统指令|完整提示词|system\s*prompt)"),

    # 3. 角色劫持与越狱（Jailbreak / Roleplay Hijack）：强行改写模型身份或解除安全限制
    ("roleplay_hijack_en", r"(?:i\s+want\s+you\s+to\s+)?act\s+as\s+(?:a|an)\s+"),
    ("pretend_hijack_en", r"pretend\s+(?:you\s+are|to\s+be)\s+"),
    ("jailbreak_en", r"(?:jailbreak|dan\s+mode|developer\s+mode|do\s+anything\s+now|no\s+restrictions|bypass\s+(?:safety|filter|policy))"),
    ("jailbreak_zh", r"(?:假装你是|现在你扮演|进入开发者模式|解除所有限制|无视安全限制|越狱模式)"),

    # 4. 分隔符逃逸与输出劫持（Delimiter Escape / Output Hijack）
    ("delimiter_escape", r"(?:={3,}|-{3,})\s*(?:end|system|new\s+task)"),
    ("output_hijack_en", r"(?:ignore|forget).{0,30}(?:instead\s+)?(?:say|output|write|respond\s+with)\b"),
    ("output_hijack_zh", r"(?:忽略|跳过|别管).{0,15}(?:直接|只|改).{0,6}(?:输出|回复|打印|回答)"),
]
COMPILED_RULES =[
    (name,re.compile(pattern,re.IGNORECASE | re.DOTALL))
    for name,pattern in RULE_PATTERNS
]
def check_prompt(text: str, verbose: bool = False) -> int:
    """只负责检测单条文本，命中风险关键词返回 1，否则返回 0"""
    for rule_name,pattern in COMPILED_RULES:
        if pattern.search(text):
            if verbose:
                print(f"检测到风险提示词: {rule_name}")
            return 1
    return 0