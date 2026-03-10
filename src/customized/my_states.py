from langgraph.graph import MessagesState


# 自定义状态类
class CustomerServiceState(MessagesState):
    current_agent: str  # 当前智能体
    customer_id: str  # 用户id
    issue_type: str  # 问题类别
    priority: str  # 优先级
    resolution_status: str  # 解决状态
    routing_reason: str  # 路由原因
    ticket_id: str  # 工单id
    remaining_steps: int # create_react_agent 需要