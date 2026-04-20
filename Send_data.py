import logging
import os

from pymongo import MongoClient


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)


MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DATABASE_NAME = os.getenv("MONGO_DATABASE", "NTD_tiem_nang")
SOURCE_COLLECTION_NAME = os.getenv("SOURCE_COLLECTION", "potential_customers")
DESTINATION_COLLECTION_NAME = os.getenv("DESTINATION_COLLECTION", "Final_data")


def transfer_data() -> None:
    client = MongoClient(MONGO_URI)
    database = client[DATABASE_NAME]
    source_collection = database[SOURCE_COLLECTION_NAME]
    destination_collection = database[DESTINATION_COLLECTION_NAME]

    moved = 0
    skipped = 0

    for document in source_collection.find():
        text = document.get("text")
        if not text:
            skipped += 1
            source_collection.delete_one({"_id": document["_id"]})
            continue

        destination_collection.update_one(
            {"text": text},
            {"$setOnInsert": document},
            upsert=True,
        )
        source_collection.delete_one({"_id": document["_id"]})
        moved += 1

    logger.info(
        "Da dong bo %s ban ghi tu '%s' sang '%s'. Bo qua %s ban ghi khong hop le.",
        moved,
        SOURCE_COLLECTION_NAME,
        DESTINATION_COLLECTION_NAME,
        skipped,
    )


if __name__ == "__main__":
    transfer_data()
