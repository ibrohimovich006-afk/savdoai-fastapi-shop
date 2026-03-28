from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import or_
from app.core.database import Base, engine, test_connection, SessionLocal
from app.models import Category, Product, Order
from app.admin import setup_admin
from app.services.telegram import send_telegram_message
from starlette.middleware.sessions import SessionMiddleware

app = FastAPI(title="SavdoAI Shop")
app.add_middleware(SessionMiddleware, secret_key="super-secret-key")

Base.metadata.create_all(bind=engine)
setup_admin(app)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
def home_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request, "title": "SavdoAI Shop"},
    )


@app.get("/db-test")
def db_test():
    try:
        test_connection()
        return {"message": "PostgreSQL ulandi"}
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"message": "Database ulanishda xato", "error": str(e)},
        )


@app.get("/catalog", response_class=HTMLResponse)
def catalog(
    request: Request,
    search: str = "",
    category_id: int | None = None,
):
    db = SessionLocal()
    try:
        categories = db.query(Category).all()

        query = db.query(Product).filter(Product.is_active == True)

        if search:
            query = query.filter(Product.name.ilike(f"%{search}%"))

        if category_id:
            query = query.filter(Product.category_id == category_id)

        products = query.all()

        return templates.TemplateResponse(
            request=request,
            name="catalog.html",
            context={
                "request": request,
                "products": products,
                "categories": categories,
                "search": search,
                "selected_category_id": category_id,
                "title": "Mahsulotlar katalogi",
            },
        )
    finally:
        db.close()

@app.get("/product/{product_id}", response_class=HTMLResponse)
def product_detail(product_id: int, request: Request):
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return HTMLResponse(content="Mahsulot topilmadi", status_code=404)

        return templates.TemplateResponse(
            request=request,
            name="product_detail.html",
            context={
                "request": request,
                "product": product,
                "title": product.name,
            },
        )
    finally:
        db.close()


@app.post("/order/{product_id}")
@app.post("/order/{product_id}")
async def create_order(
    product_id: int,
    customer_name: str = Form(...),
    phone: str = Form(...),
    address: str = Form(...),
    quantity: int = Form(...),
):
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return JSONResponse(
                status_code=404,
                content={"message": "Mahsulot topilmadi"}
            )

        if quantity < 1:
            return JSONResponse(
                status_code=400,
                content={"message": "Soni kamida 1 bo‘lishi kerak"}
            )

        total_price = product.price * quantity

        new_order = Order(
            customer_name=customer_name,
            phone=phone,
            address=address,
            product_id=product.id,
            quantity=quantity,
            total_price=total_price,
            status="new"
        )

        db.add(new_order)
        db.commit()
        db.refresh(new_order)

        text = (
            f"📦 Yangi buyurtma!\n\n"
            f"👤 Ism: {customer_name}\n"
            f"📞 Telefon: {phone}\n"
            f"📍 Manzil: {address}\n"
            f"🛍 Mahsulot: {product.name}\n"
            f"🔢 Soni: {quantity}\n"
            f"💰 Jami: {total_price} so'm"
        )

        await send_telegram_message(text)

        return RedirectResponse(url="/success", status_code=303)

    finally:
        db.close()

@app.get("/success", response_class=HTMLResponse)
def success_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="success.html",
        context={"request": request, "title": "Buyurtma qabul qilindi"},
    )
    
    
@app.get("/assistant", response_class=HTMLResponse)
def assistant(request: Request, q: str = ""):
    db = SessionLocal()
    try:
        products = []

        if q.strip():
            search_text = q.strip()

            products = (
                db.query(Product)
                .filter(
                    Product.is_active == True,
                    or_(
                        Product.name.ilike(f"%{search_text}%"),
                        Product.brand.ilike(f"%{search_text}%"),
                        Product.compatible_model.ilike(f"%{search_text}%"),
                        Product.short_description.ilike(f"%{search_text}%"),
                    ),
                )
                .all()
            )

        return templates.TemplateResponse(
            request=request,
            name="assistant.html",
            context={
                "request": request,
                "title": "AI Tavsiya",
                "q": q,
                "products": products,
            },
        )
    finally:
        db.close()