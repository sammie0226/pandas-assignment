from fastapi import FastAPI, Form, HTTPException
from pydantic import BaseModel

app = FastAPI()

products = [
    {"id": 1, "name": "키보드", "price": 35000, "stock": 10},
    {"id": 2, "name": "마우스", "price": 20000, "stock": 15},
    {"id": 3, "name": "모니터", "price": 250000, "stock": 5},
    {"id": 4, "name": "책상", "price": 150000, "stock": 3},
    {"id": 5, "name": "의자", "price": 80000, "stock": 8}
]


#1. 상품 목록 조회 (쿼리스트링)
@app.get("/products")
def product(size:int | None = None):
    if size is None:
        return {
            "count":len(products),
            "products":products
            }
    elif len(products) < size:
        return {
            "count":len(products),
            "products":products
            }
    elif size <= 0:
        raise HTTPException(status_code=400)
    else:
        return {
            "count":len(products[:size]),
            "products":products[:size]
            }



#2. 상품 상세 조회 (경로 변수)
@app.get("/products/{product_id}")
def search(product_id:int):
    for p in products:
        if p["id"] == product_id:
            return p

    raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")



#3. 상품 등록
class Product(BaseModel):
    name: str
    price: int
    stock: int

@app.post("/products", status_code=201)
def insert(x:Product):
    if len(x.name.strip()) == 0:
        raise HTTPException(status_code=400)
    if x.price <= 0:
        raise HTTPException(status_code=400)
    if x.stock < 0:
        raise HTTPException(status_code=400)
    for p in products:
        if x.name == p["name"]:
            raise HTTPException(status_code=409)

    new = {"id":len(products)+1, "name":x.name, "price":x.price, "stock":x.stock}
    products.append(new)
    return  products



#4. 상품 주문
@app.post("/orders")
def order(
        product_id : int = Form(),
        quantity : int = Form(),
        customer : str = Form()
        ):

    if quantity < 1:
        raise HTTPException(status_code=400, detail="주문 수량을 확인하세요.")
    if len(customer.strip()) == 0:
        raise HTTPException(status_code=400, detail="이름을 확인하세요.")

    product = []
    for p in products:
        if p["id"] == product_id:
            product.append(p)

    if len(product) == 0:
        raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")

    if quantity > product[0]["stock"]:
        raise HTTPException(status_code=400, detail="상품 재고가 부족합니다.")

    product[0]["stock"] -= quantity

    form = {
        "message" : "주문이 완료되었습니다.",
        "customer" : customer,
        "product_id" : product_id,
        "product_name": product[0]["name"] ,
        "quantity" : quantity,
        "total_price" : product[0]["price"] * quantity,
        "remaining_stock" : product[0]["stock"]
        }

    return form
