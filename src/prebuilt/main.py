from typing import List

from langchain_core.messages import HumanMessage, ToolMessage
from langgraph_supervisor import create_supervisor
from my_classes import ServiceTask, TaskStatus
from agents import *
from get_models import get_llm

llm = get_llm()

class CustomerServiceSystem:
    """客户服务系统 - 优化版"""

    def __init__(self):
        self.tasks: List[ServiceTask] = []
        self.supervisor = self._create_supervisor()

    def _create_supervisor(self):
        """创建supervisor"""
        return create_supervisor(
            model=llm,
            agents=[
                create_order_agent(),
                create_recommend_agent(),
                create_service_agent(),
                create_complaint_agent()
            ],
            prompt=(
                "你是客户服务主管，协调四个团队:\n"
                "• order_agent - 订单查询、物流追踪\n"
                "• recommend_agent - 产品推荐、产品对比\n"
                "• service_agent - 退换货、售后服务\n"
                "• complaint_agent - 投诉受理、问题反馈\n\n"
                "根据需求选择合适团队，直接转发结果。\n"
                "不要总结或改写，专员完成后任务即结束。"
            ),
            add_handoff_back_messages=False,  # 🔥 关键：禁用回传
            output_mode="full_history"
        ).compile()

    def add_task(self, description: str) -> str:
        """添加任务"""
        task = ServiceTask(
            task_id=f"TASK-{len(self.tasks) + 1:03d}",
            description=description
        )
        self.tasks.append(task)
        print(f"✅ [{task.task_id}] {description[:50]}...")
        return task.task_id

    def add_batch_tasks(self, descriptions: List[str]):
        """批量添加任务"""
        print(f"\n📋 添加 {len(descriptions)} 个任务")
        print("=" * 60)
        for desc in descriptions:
            self.add_task(desc)
        print("=" * 60)

    def process_all_tasks(self):
        """处理所有任务 - 优化版"""
        pending_tasks = [t for t in self.tasks if t.status == TaskStatus.PENDING]

        if not pending_tasks:
            print("📭 没有待处理的任务")
            return

        print(f"\n🎯 处理 {len(pending_tasks)} 个任务")
        print("=" * 60)

        for i, task in enumerate(pending_tasks, 1):
            print(f"\n[{i}/{len(pending_tasks)}] {task.task_id}: {task.description}")
            print("-" * 60)

            try:
                # tool_results = []
                # 会收集到重复信息
                tool_results = set()
                # 只收集工具结果
                for chunk in self.supervisor.stream({"messages": [HumanMessage(content=task.description)]}):

                    if isinstance(chunk, dict):
                        for node_data in chunk.values():
                            if "messages" in node_data:
                                for msg in node_data["messages"]:
                                    # 只提取工具执行结果
                                    if isinstance(msg, ToolMessage):
                                        # 过滤掉 transfer 消息
                                        if "transfer" not in msg.content.lower() and "supervisor" not in msg.content.lower():
                                            # tool_results.append(msg.content)
                                            tool_results.add(msg.content)

                # 保存结果
                task.result = "\n\n".join(tool_results) if tool_results else "任务完成"
                task.status = TaskStatus.COMPLETED

                # 显示最终结果
                print(f"\n📄 最终结果:")
                print(task.result)
                print("\n✅ 完成")
                print("=" * 60)

            except Exception as e:
                print(f"❌ 失败: {e}")
                task.status = TaskStatus.FAILED
                import traceback
                traceback.print_exc()
                print("=" * 60)

        self.print_summary()

    def print_summary(self):
        """打印摘要"""
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in self.tasks if t.status == TaskStatus.FAILED)

        print(f"\n📊 摘要: 总计 {total} | 完成 {completed} | 失败 {failed}")


# ============================================================================
# 演示
# ============================================================================

def run_demo():
    """运行演示"""
    print("🎉 智能客户服务系统")
    print("=" * 60)

    system = CustomerServiceSystem()

    tasks = [
        # "我想查询订单号 ORD001 的物流信息",
        "我想买一部5000-7000元的手机，有什么推荐？",
    ]

    system.add_batch_tasks(tasks)
    system.process_all_tasks()


def main():
    try:
        run_demo()
    except Exception as e:
        print(f"❌ 程序错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()