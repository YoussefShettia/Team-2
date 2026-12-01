from . import orders, order_details, order_items, resources


def load_routes(app):
    app.include_router(orders.router)
    app.include_router(order_details.router)
    app.include_router(order_items.router)
    app.include_router(resources.router)