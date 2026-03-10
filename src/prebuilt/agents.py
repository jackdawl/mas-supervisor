from langgraph.prebuilt import create_react_agent

from get_models import get_llm
from tools import *

llm = get_llm()
def create_order_agent():
    """订单查询智能体"""
    return create_react_agent(
        model=llm,
        tools=[query_order, check_logistics],
        prompt=(
            "你是订单查询专员。\n"
            "使用工具查询实际数据，用中文回复。\n"
            "获得结果后直接回复，不要调用其他工具。"
        ),
        name="order_agent"
    )


def create_recommend_agent():
    """产品推荐智能体"""
    return create_react_agent(
        model=llm,
        tools=[search_products, compare_products],
        prompt=(
            "你是产品推荐专员。\n"
            "使用工具搜索实际产品数据，用中文回复。\n"
            "获得结果后直接回复，不要调用其他工具。"
        ),
        name="recommend_agent"
    )


def create_service_agent():
    """售后服务智能体"""
    return create_react_agent(
        model=llm,
        tools=[submit_return_request],
        prompt=(
            "你是售后服务专员。\n"
            "使用工具提交实际申请，用中文回复。\n"
            "获得结果后直接回复，不要调用其他工具。"
        ),
        name="service_agent"
    )


def create_complaint_agent():
    """投诉处理智能体"""
    return create_react_agent(
        model=llm,
        tools=[submit_complaint],
        prompt=(
            "你是投诉处理专员。\n"
            "使用工具提交实际投诉记录，用中文回复。\n"
            "获得结果后直接回复，不要调用其他工具。"
        ),
        name="complaint_agent"
    )
