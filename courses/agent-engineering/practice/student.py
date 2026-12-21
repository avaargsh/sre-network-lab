"""Student workspace. Implement one function at a time, then run the public checker."""

def merge_steps(old, updates):
    """第 01 课：追加状态更新；保持顺序和重复值，不修改输入。"""
    raise NotImplementedError("请先完成第 01 课练习")

def validate_search(rows, allowed):
    """第 02 课：检索结果必须属于允许的 KB，且 ID/content 非空；非法返回 None，空结果返回 []。"""
    raise NotImplementedError("请先完成第 02 课练习")

def summary_valid(obj, known):
    """第 03 课：仅接受非空 answer 和非空 citation_ids；每个引用必须在已知证据内，不能有额外字段。"""
    raise NotImplementedError("请先完成第 03 课练习")

def rag_decision(ids, citations, failed):
    """第 04 课：证据为空不生成；有证据但引用不合法返回 unverified；检索失败始终 unavailable。"""
    raise NotImplementedError("请先完成第 04 课练习")

def route_kbs(intents, allowed):
    """第 05 课：意图映射到 hr/finance/legal/it；未知或空意图 clarify，任一未授权 denied，允许时去重保序。"""
    raise NotImplementedError("请先完成第 05 课练习")

def tool_batch_valid(calls, allowed, budget):
    """第 06 课：工具调用批次必须非空、全部在允许列表且不超预算；本函数只做预检查，不执行工具。"""
    raise NotImplementedError("请先完成第 06 课练习")

def memory_key(tenant, user, thread):
    """第 07 课：构建 (tenant,user,thread) 三元组，禁止任一字段为空或全空白；不以拼接字符串作权限校验。"""
    raise NotImplementedError("请先完成第 07 课练习")

def next_retrieval(coverage, quality, attempts, budget, failed):
    """第 08 课：检索故障 unavailable；覆盖且质量好 answer；不足且预算未耗完 rewrite，否则 fallback。"""
    raise NotImplementedError("请先完成第 08 课练习")

def approval_action(decision, seen):
    """第 09 课：None 等待；rejected 拒绝；approved 且未执行 execute，已执行 replay；其他 invalid。"""
    raise NotImplementedError("请先完成第 09 课练习")

def research_next(evidence, passed, attempts, budget):
    """第 10 课：有非空证据且通过评估 write；否则预算内 research，耗尽 hold。"""
    raise NotImplementedError("请先完成第 10 课练习")

def select_policy(rows, region, topic, as_of):
    """第 11 课：按地区/主题/日期筛选（start <= date <= end），仅有唯一有效记录返回 ID，否则 None。日期是 ISO YYYY-MM-DD。"""
    raise NotImplementedError("请先完成第 11 课练习")

def recommend_score(eligible, skills, experience):
    """第 12 课：硬门槛不满足返回 None；满足则技能60%、经验40%加权（float，保留两位小数），维度必须是 0~100 的非布尔数值。"""
    raise NotImplementedError("请先完成第 12 课练习")
