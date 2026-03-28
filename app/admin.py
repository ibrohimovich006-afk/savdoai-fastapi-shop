from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request

from app.core.database import engine
from app.models.category import Category
from app.models.product import Product
from app.models.order import Order


class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        username = form.get("username")
        password = form.get("password")

        if username == "admin" and password == "12345":
            request.session.update({"admin_logged_in": True})
            return True
        return False

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return bool(request.session.get("admin_logged_in"))


def setup_admin(app):
    auth = AdminAuth(secret_key="super-secret-key")
    admin = Admin(app, engine, authentication_backend=auth)

    class CategoryAdmin(ModelView, model=Category):
        column_list = [Category.id, Category.name]

    class ProductAdmin(ModelView, model=Product):
        column_list = [Product.id, Product.name, Product.price, Product.stock]

    class OrderAdmin(ModelView, model=Order):
        column_list = [Order.id, Order.customer_name, Order.phone, Order.status]

    admin.add_view(CategoryAdmin)
    admin.add_view(ProductAdmin)
    admin.add_view(OrderAdmin)