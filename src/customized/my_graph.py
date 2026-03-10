import json
from typing import Literal

from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.constants import END, START
from langgraph.graph import StateGraph
from langgraph.types import Command

from agents import *
from get_models import get_llm
from my_states import CustomerServiceState

llm = get_llm()


def llm_router(state: CustomerServiceState) -> Command[Literal["tech_agent", "sales_agent", "admin_agent", END]]:
    """LLM驱动的智能路由器"""
    messages = state["messages"]
    if not messages:
        return Command(goto=END)

    # 提取用户原始问题
    user_request = "null"
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            user_request = msg.content
            break

    last_agent = state.get("current_agent", "start")

    # 构建对话历史摘要
    conversation_summary = []
    for i, msg in enumerate(messages[-8:]):
        if isinstance(msg, HumanMessage):
            conversation_summary.append(f"[{i}] 用户: {msg.content[:150]}")
        elif isinstance(msg, AIMessage):
            agent_name = getattr(msg, 'name', last_agent)
            content_preview = msg.content[:150] if msg.content else "[使用了工具]"
            conversation_summary.append(f"[{i}] {agent_name}: {content_preview}")

    conversation_context = "\n".join(conversation_summary)

    # 构建路由Prompt - 强化判断标准
    routing_prompt = f"""你是智能客服总控中心。
        
        【用户原始请求】
        "{user_request}"
        
        【对话历史】
        {conversation_context}
        
        【当前状态】
        上一步处理者: {last_agent}
        
        【分析任务】
        严格按以下步骤判断:
        
        1. **任务拆解**
        将用户请求拆分成独立子任务
        例如: "查价格+查余额" = 2个任务
        
        2. **完成度检查 - 严格标准**
        从对话历史找证据,判断每个任务是否**真正完成**:
        
        已完成的标准:
        - 产品查询: 给出了具体价格和功能
        - 余额查询: 给出了具体数字(如"余额500元")
        - 技术问题: 给出了解决方案（视为完成）或创建了工单
        
        未完成的标准:
        - 说"我无法回答XXX"
        - 说"请联系客服"
        - 说"建议等待进一步确认"
        - 完全没有提及该任务
        
        **关键**: 如果某个agent说"我无法处理XXX",这个任务算**未完成**!
        
        3. **决策**
        - 有未完成的任务 → 路由到对应部门
        - 所有任务都有**具体答案** → 返回 "FINISH"
        
        【部门职责】
        - tech_agent: 技术故障、报错
        - sales_agent: 产品、价格、升级费用
        - admin_agent: 账户、余额、退款
        
        【输出格式】
        {{
        "task_breakdown": ["任务1", "任务2"],
        "completed_tasks": ["任务1"],
        "pending_tasks": ["任务2"],
        "analysis": "详细分析每个任务的完成情况",
        "route_to": "admin_agent 或 FINISH",
        "reason": "路由原因"
        }}
        
        【示例】
        用户: "专业版多少钱?查余额,ID是user123"
        Sales回复: "专业版299元... 至于余额,我无法提供"
        
        正确判断:
        {{
        "task_breakdown": ["查询专业版价格", "查询ID是user123的余额"],
        "completed_tasks": ["查询专业版价格"],
        "pending_tasks": ["查询ID是user123的余额"],
        "analysis": "价格已回答(299元),但余额查询Sales说无法提供,算未完成",
        "route_to": "admin_agent",
        "reason": "余额查询未完成,需admin处理"
        }}"""

    try:
        response = llm.invoke([SystemMessage(content=routing_prompt)])

        # 提取JSON
        content = response.content.strip()
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]


        decision = json.loads(content.strip())

        # 提取字段
        task_breakdown = decision.get("task_breakdown", [])
        completed_tasks = decision.get("completed_tasks", [])
        pending_tasks = decision.get("pending_tasks", [])
        analysis = decision.get("analysis", "无分析")
        raw_route = decision.get("route_to", "FINISH").strip()
        reason = decision.get("reason", "智能调度")

        # 详细日志
        print(f"\n{'=' * 70}")
        print(f"[Router 分析报告]")
        print(f"用户原始请求: {user_request[:100]}")
        print(f"上一步处理者: {last_agent}")
        print(f"")
        print(f"任务拆解 (共{len(task_breakdown)}个):")
        for task in task_breakdown:
            status = "✅" if task in completed_tasks else "⏳"
            print(f"  {status} {task}")
        print(f"")
        print(f"分析: {analysis}")
        print(f"决策: {raw_route}")
        print(f"原因: {reason}")
        print(f"{'=' * 70}\n")

        # 1. 结束条件
        if raw_route.upper() in ["END", "FINISH", "STOP"]:
            print("✅ LLM判断: 所有任务已完成,结束对话\n")
            return Command(goto=END)

        # 2. 有效节点检查
        valid_nodes = ["tech_agent", "sales_agent", "admin_agent"]
        if raw_route not in valid_nodes:
            print(f"⚠️  无效节点 '{raw_route}',自动结束\n")
            return Command(goto=END)

        # 3. 防死循环检查
        if raw_route == last_agent and not pending_tasks:
            print(f"⚠️  检测到重复路由 ({raw_route}) 且无待处理任务,强制结束\n")
            return Command(goto=END)

        # 4. 正常跳转
        print(f"→ 路由到: {raw_route}\n")
        return Command(
            goto=raw_route,
            update={
                "current_agent": raw_route,
                "issue_type": raw_route.replace("_agent", ""),
                "routing_reason": reason
            }
        )

    except json.JSONDecodeError as e:
        print(f"JSON解析失败: {e}")
        print(f"LLM原始回复:\n{response.content}\n")
        return Command(goto=END)
    except Exception as e:
        print(f"路由异常: {e}\n")
        import traceback
        traceback.print_exc()
        return Command(goto=END)



def create_graph():
    tech_agent = get_tech_agent(llm)
    sales_agent = get_sales_agent(llm)
    admin_agent = get_admin_agent(llm)

    builder = StateGraph(CustomerServiceState)

    builder.add_node("llm_router", llm_router)
    builder.add_node("tech_agent", tech_agent)
    builder.add_node("sales_agent", sales_agent)
    builder.add_node("admin_agent", admin_agent)

    builder.add_edge(START, "llm_router")
    builder.add_edge("tech_agent", "llm_router")
    builder.add_edge("sales_agent", "llm_router")
    builder.add_edge("admin_agent", "llm_router")

    return builder.compile()