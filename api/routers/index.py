from . import orders, order_details, order_items, resources, recipes, users, menu_items, payments, promo_codes, reviews, reports, sandwiches


def load_routes(app):
    app.include_router(orders.router)
    app.include_router(order_details.router)
    app.include_router(order_items.router)
    app.include_router(resources.router)
    app.include_router(recipes.router)
    app.include_router(users.router)
    app.include_router(menu_items.router)
    app.include_router(payments.router)
    app.include_router(promo_codes.router)
    app.include_router(reviews.router)
    app.include_router(reports.router)
    app.include_router(sandwiches.router)