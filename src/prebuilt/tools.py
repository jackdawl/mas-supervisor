import datetime
import uuid

from langchain_core.tools import tool

from data import MOCK_ORDERS, MOCK_PRODUCTS


@tool
def query_order(order_id: str) -> str:
    """查询订单信息"""
    order_id = order_id.strip().upper()

    if order_id in MOCK_ORDERS:
        order = MOCK_ORDERS[order_id]
        result = f"""📦 订单信息查询结果

            订单号: {order['order_id']}
            客户姓名: {order['customer']}
            商品名称: {order['product']}
            购买数量: {order['quantity']}
            订单金额: ¥{order['price']:,.2f}
            订单状态: {order['status']}
            下单日期: {order['order_date']}"""

        if order['tracking']:
            result += f"\n物流单号: {order['tracking']}\n物流状态: 运输中，预计3-5天送达"

        return result
    else:
        return f"❌ 未找到订单号 {order_id}，请检查订单号是否正确"


@tool
def check_logistics(tracking_number: str) -> str:
    """查询物流信息"""
    return f"""🚚 物流信息查询

        物流单号: {tracking_number}
        当前状态: 运输中
        
        物流轨迹:
        • 2025-12-10 14:30 - 已揽收
        • 2025-12-10 18:45 - 到达转运中心
        • 2025-12-11 08:20 - 运输中
        • 2025-12-11 15:00 - 到达目的地城市
        • 预计送达: 20245-12-12
        
        配送员: 王师傅
        联系电话: 138****5678"""


@tool
def search_products(category: str, max_price: float = None) -> str:
    """搜索产品"""
    if category not in MOCK_PRODUCTS:
        return f"❌ 未找到类别 '{category}'，可选类别: 手机、电脑、耳机"

    products = MOCK_PRODUCTS[category]

    if max_price:
        products = [p for p in products if p['price'] <= max_price]

    if not products:
        return f"❌ 在 {category} 类别中未找到符合条件的产品"

    result = f"🛍️ {category} 产品推荐\n\n"

    for i, product in enumerate(products, 1):
        result += f"{i}. {product['name']}\n"
        result += f"   💰 价格: ¥{product['price']:,}\n"
        result += f"   📦 库存: {product['stock']} 件\n"
        result += f"   ⭐ 评分: {product['rating']}/5.0\n"
        result += f"   {'✅ 推荐' if product['rating'] >= 4.8 else '👍 不错'}\n\n"

    return result


@tool
def compare_products(product_names: str) -> str:
    """比较产品"""
    names = [n.strip() for n in product_names.split(',')]

    result = "📊 产品对比分析\n\n"

    found_products = []
    for category, products in MOCK_PRODUCTS.items():
        for product in products:
            if product['name'] in names:
                found_products.append(product)

    if len(found_products) < 2:
        return "❌ 请提供至少两个有效的产品名称进行对比"

    result += "| 产品名称 | 价格 | 库存 | 评分 |\n"
    result += "|---------|------|------|------|\n"

    for product in found_products:
        result += f"| {product['name']} | ¥{product['price']:,} | {product['stock']} | {product['rating']} |\n"

    best = max(found_products, key=lambda x: x['rating'])
    cheapest = min(found_products, key=lambda x: x['price'])

    result += f"\n💡 推荐建议:\n"
    result += f"• 性价比之选: {cheapest['name']} (¥{cheapest['price']:,})\n"
    result += f"• 口碑最佳: {best['name']} (评分 {best['rating']})\n"

    return result


@tool
def submit_return_request(order_id: str, reason: str) -> str:
    """提交退货申请"""
    order_id = order_id.strip().upper()

    if order_id not in MOCK_ORDERS:
        return f"❌ 订单号 {order_id} 不存在"

    order = MOCK_ORDERS[order_id]
    return_id = f"RET-{uuid.uuid4().hex[:8].upper()}"

    return f"""✅ 退货申请已提交

        退货单号: {return_id}
        订单号: {order_id}
        商品名称: {order['product']}
        退货原因: {reason}
        申请时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}
        
        处理流程:
        1. ✅ 申请已提交
        2. ⏳ 等待审核 (1-2个工作日)
        3. ⏳ 审核通过后安排上门取件
        4. ⏳ 收到商品后退款
        
        预计退款时间: 3-7个工作日
        客服电话: 400-123-4567"""


@tool
def submit_complaint(complaint_type: str, description: str) -> str:
    """提交投诉"""
    complaint_id = f"CMP-{uuid.uuid4().hex[:8].upper()}"

    return f"""📝 投诉已受理

        投诉单号: {complaint_id}
        投诉类型: {complaint_type}
        投诉内容: {description}
        受理时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}
        
        处理承诺:
        • 24小时内专人联系
        • 3个工作日内给出处理方案
        • 全程跟踪直至问题解决
        
        客服热线: 400-123-4567"""