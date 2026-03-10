from typing import Annotated, Dict

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from data import KNOWLEDGE_BASE, PRODUCTS, USER_DATABASE, TICKET_SYSTEM


@tool
def search_knowledge_base(query: str) -> str:
    """搜索技术知识库，查找解决方案"""
    print(f"进入搜索技术知识库工具")
    query_lower = query.lower()
    print(query_lower)
    results = []
    for issue, solution in KNOWLEDGE_BASE.items():
        if issue in query_lower:
            results.append(f"{issue}: {solution}")

    if results:
        return f"找到以下解决方案:\n" + "\n".join(results)
    else:
        return "未在知识库中找到相关解决方案，建议创建技术工单进行人工处理。"


@tool
def get_product_info(product_query: str) -> str:
    """获取产品信息和价格"""
    print(f"进入查询{product_query}产品信息和价格工具")
    if not product_query:
        # 返回所有产品信息
        result = "我们的产品线包括:\n\n"
        for key, product in PRODUCTS.items():
            result += f"**{product['name']}** - ¥{product['price']}/月\n"
            result += f"功能: {', '.join(product['features'])}\n\n"
        return result

    # 搜索特定产品
    query_lower = product_query.lower()
    for key, product in PRODUCTS.items():
        if key in query_lower or product['name'] in query_lower:
            return f"**{product['name']}**\n价格: ¥{product['price']}/月\n功能: {', '.join(product['features'])}"

    return f"未找到关于'{product_query}'的产品信息。请查看我们的完整产品列表。"


@tool
def get_user_account_info(customer_id: str) -> str:
    """查询用户账户信息"""
    print(f"进入查询{customer_id}的信息工具")
    if not customer_id:
        return "请提供您的用户ID以查询账户信息。"

    if customer_id in USER_DATABASE:
        user_info = USER_DATABASE[customer_id]
        return f"""账户信息:
            用户ID: {customer_id}
            当前套餐: {user_info['plan']}
            账户状态: {user_info['status']}
            支持级别: {user_info['support_level']}
            账户余额: ¥{user_info['balance']}"""
    else:
        return f"未找到用户ID '{customer_id}' 的账户信息。请检查用户ID是否正确。"


@tool
def create_support_ticket(issue_description: str, priority: str,
                          state: Annotated[Dict, InjectedState]) -> str:
    """创建技术支持工单"""
    import uuid
    import datetime
    print(f"进入创建技术支持工单工具")

    ticket_id = f"TICKET-{str(uuid.uuid4())[:8].upper()}"
    customer_id = state.get("customer_id", "anonymous")

    ticket = {
        "id": ticket_id,
        "customer_id": customer_id,
        "issue": issue_description,
        "priority": priority,
        "status": "open",
        "created_at": datetime.datetime.now()  # 模拟时间
    }

    TICKET_SYSTEM.append(ticket)

    # 更新状态
    state["ticket_id"] = ticket_id

    return f"已创建支持工单: {ticket_id}\n问题描述: {issue_description}\n优先级: {priority}\n我们的技术团队将在24小时内处理您的问题。"


@tool
def calculate_upgrade_cost(current_plan: str, target_plan: str) -> str:
    """计算升级费用"""
    print(f"进入计算升级费用的工具")
    if current_plan not in PRODUCTS or target_plan not in PRODUCTS:
        return "无效的套餐类型。请检查套餐名称。"

    current_price = PRODUCTS[current_plan]["price"]
    target_price = PRODUCTS[target_plan]["price"]

    if target_price <= current_price:
        return f"目标套餐 ({PRODUCTS[target_plan]['name']}) 价格不高于当前套餐 ({PRODUCTS[current_plan]['name']})，无需升级费用。"

    upgrade_cost = target_price - current_price
    return f"""升级费用计算:
                当前套餐: {PRODUCTS[current_plan]['name']} (¥{current_price}/月)
                目标套餐: {PRODUCTS[target_plan]['name']} (¥{target_price}/月)
                升级费用: ¥{upgrade_cost}/月
                新增功能: {', '.join(set(PRODUCTS[target_plan]['features']) - set(PRODUCTS[current_plan]['features']))}"""


@tool
def process_refund_request(customer_id: str, reason: str) -> str:
    """处理退款请求"""
    print(f"进入处理退款请求工具")
    if not customer_id or customer_id not in USER_DATABASE:
        return "请提供有效的用户ID以处理退款请求。"

    user_info = USER_DATABASE[customer_id]
    if user_info["status"] != "active":
        return "只有活跃账户才能申请退款。"

    # 模拟退款处理
    refund_amount = PRODUCTS[user_info["plan"]]["price"]

    return f"""退款申请已提交:
            用户ID: {customer_id}
            退款原因: {reason}
            退款金额: ¥{refund_amount}
            处理时间: 3-5个工作日
            退款将原路返回到您的支付账户。"""