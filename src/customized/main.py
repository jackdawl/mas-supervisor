import os

from langchain_core.messages import HumanMessage, AIMessage

from data import TICKET_SYSTEM
from my_graph import create_graph


def run_react_agent_examples():
    """运行ReAct Agent示例"""

    print("🤖 基于create_react_agent的多智能体客户服务系统")
    print("=" * 70)

    # 测试用例
    test_cases = [
        # {
        #     "message": "我的应用login有问题",
        #     "customer_id": "user123"
        # },
        # {
        #     "message": "我想了解专业版和企业版的区别，我们公司大概50人,另外我想查询我的余额",
        #     "customer_id": "user123"
        # },
        {
            "message": "我想查看我的账户余额，另外我想申请退款",
            "customer_id": "user123"
        },
        # {
        #     "message": "系统报错500，数据库连接失败，这是生产环境的紧急问题",
        #     "customer_id": "user456"
        # }
    ]

    try:
        graph = create_graph()

        for i, test_case in enumerate(test_cases, 1):
            print(f"\n--- 测试案例 {i} ---")
            print(f"用户: {test_case['message']}")
            print("-" * 50)
            initial_state = {
                "messages": [HumanMessage(content=test_case['message'])],
                "current_agent": "start",
                "customer_id": test_case['customer_id'],
                "issue_type": "",
                "priority": "normal",
                "resolution_status": "pending",
                "routing_reason": "",
                "ticket_id": "",
                "remaining_steps": 10
            }

            try:
                result = graph.invoke(initial_state, {"recursion_limit": 10})

                # 显示AI回复
                print("🤖 AI回复:")
                for msg in result["messages"]:
                    if isinstance(msg, AIMessage):
                        # 截取长回复以保持可读性
                        content = msg.content
                        if len(content) > 300:
                            content = content[:300] + "..."
                        print(f"  {content}")


            except Exception as e:
                print(f"❌ 处理失败: {e}")

    except Exception as e:
        print(f"❌ 系统创建失败: {e}")


if __name__ == "__main__":
    # 检查API配置
    if not os.getenv("DASHSCOPE_API_KEY"):
        print("⚠️  请设置DASHSCOPE_API_KEY环境变量")
        print("export DASHSCOPE_API_KEY='your-api-key-here'")
    else:
        run_react_agent_examples()

        # 显示工单系统状态
        if TICKET_SYSTEM:
            print(f"\n📋 创建的工单 ({len(TICKET_SYSTEM)} 个):")
            for ticket in TICKET_SYSTEM:
                print(f"  {ticket['id']}: {ticket['issue'][:50]}...")
