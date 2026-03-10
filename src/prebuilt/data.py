
MOCK_ORDERS = {
    "ORD001": {
        "order_id": "ORD001",
        "customer": "张三",
        "product": "iPhone 15 Pro",
        "quantity": 1,
        "price": 8999.0,
        "status": "已发货",
        "tracking": "SF1234567890",
        "order_date": "2025-12-01"
    },
    "ORD002": {
        "order_id": "ORD002",
        "customer": "李四",
        "product": "MacBook Pro",
        "quantity": 1,
        "price": 15999.0,
        "status": "处理中",
        "tracking": None,
        "order_date": "2025-12-10"
    },
    "ORD003": {
        "order_id": "ORD003",
        "customer": "王五",
        "product": "AirPods Pro",
        "quantity": 2,
        "price": 3998.0,
        "status": "已完成",
        "tracking": "YTO9876543210",
        "order_date": "2025-11-25"
    }
}

MOCK_PRODUCTS = {
    "手机": [
        {"name": "iPhone 15 Pro", "price": 8999, "stock": 50, "rating": 4.8},
        {"name": "小米14 Ultra", "price": 5999, "stock": 100, "rating": 4.7},
        {"name": "华为Mate 60", "price": 6999, "stock": 30, "rating": 4.9}
    ],
    "电脑": [
        {"name": "MacBook Pro", "price": 15999, "stock": 20, "rating": 4.9},
        {"name": "ThinkPad X1", "price": 12999, "stock": 35, "rating": 4.6},
        {"name": "Dell XPS 15", "price": 13999, "stock": 25, "rating": 4.7}
    ],
    "耳机": [
        {"name": "AirPods Pro", "price": 1999, "stock": 200, "rating": 4.8},
        {"name": "索尼WH-1000XM5", "price": 2499, "stock": 80, "rating": 4.9},
        {"name": "Bose QC45", "price": 2299, "stock": 60, "rating": 4.7}
    ]
}