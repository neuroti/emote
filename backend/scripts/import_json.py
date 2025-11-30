import json, asyncio, os, pickle, faiss, numpy as np, redis
from sqlalchemy import text
from backend.app.db.session import AsyncSessionLocal
from backend.app.models.embedding_model import get_embedding_model

DATA_DIR = "backend/data"

EMAP  = f"{DATA_DIR}/emotion_map.json"
KW    = f"{DATA_DIR}/agent_keywords.json"
PAIR  = f"{DATA_DIR}/emotion_food_pairs.json"
BIN   = f"{DATA_DIR}/faiss_index.bin"
META  = f"{DATA_DIR}/faiss_meta.pkl"

rds = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"))
model = get_embedding_model()

# redis-cli HSET taste_kw spicy "맵다 매콤 얼큰" sweet "달콤 스윗"

async def import_emotion_map():
    dat=json.load(open(EMAP,encoding="utf-8"))
    async with AsyncSessionLocal() as db:
        for r,s in dat.items():
            await db.execute(
              text("MERGE INTO emotion_map m USING dual ON (raw_label=:r)"
                   " WHEN NOT MATCHED THEN INSERT(raw_label,std_label)VALUES(:r,:s)"),
              {"r":r,"s":s})
        await db.commit()

def import_keywords():
    kws=json.load(open(KW,encoding="utf-8"))
    pipe=rds.pipeline()
    for tag,words in kws.items():
        pipe.hset("taste_kw", tag, " ".join(words))
    pipe.execute()

async def build_pairs_index():
    pairs=json.load(open(PAIR,encoding="utf-8"))
    vecs=[]; entries=[]
    async with AsyncSessionLocal() as db:
        for i,p in enumerate(pairs):
            vec=model.embed(f"{p['emotion']} {p['explanation']}")
            vecs.append(vec); entries.append(p)
            await db.execute(
              text("INSERT /*+ ignore_row_on_dupkey_index */ INTO emotion_food"
                   "(id,emotion,food,explanation) VALUES(:i,:e,:f,:x)"),
              {"i":i,"e":p["emotion"],"f":p["food"],"x":p["explanation"]})
        await db.commit()
    arr=np.vstack(vecs).astype("float32")
    idx=faiss.IndexFlatL2(arr.shape[1]); idx.add(arr)
    faiss.write_index(idx,BIN)
    pickle.dump({"entries":entries},open(META,"wb"))

async def main():
    await import_emotion_map()
    import_keywords()
    await build_pairs_index()
    print("✅ JSON → DB/Redis/FAISS 이관 완료")

if __name__=="__main__":
    asyncio.run(main())