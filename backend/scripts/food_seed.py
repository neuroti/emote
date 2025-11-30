import asyncio, csv, pathlib
from backend.app.db.session import engine, Base, AsyncSessionLocal
from backend.app.services.fatsecret import fatsecret
from backend.app.models.food import Food

DATA = ["22691", "33690", "4727"]   # food_id 리스트 예

async def run():
    async with AsyncSessionLocal() as db:
        for fid in DATA:
            raw = fatsecret.food_get(fid)
            f = raw["servings"]["serving"][0]
            food = Food(
                id=int(raw["food_id"]),
                name=raw["food_name"],
                calories=float(f["calories"]),
                protein_g=float(f["protein"]),
                fat_g=float(f["fat"]),
                carbs_g=float(f["carbohydrate"]),
                brand=raw["brand_name"],
            )
            db.add(food)
        await db.commit()

if __name__ == "__main__":
    asyncio.run(run())
