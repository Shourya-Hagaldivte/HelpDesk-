
import asyncio

from app.db.mongodb import close_mongo_connection, connect_to_mongo, get_database
from app.services.seed import ensure_indexes, seed_historical_tickets


async def main() -> None:
    await connect_to_mongo()
    db = get_database()
    await ensure_indexes(db)
    await seed_historical_tickets(db)
    await close_mongo_connection()
    print("Historical ticket data seeded successfully.")


if __name__ == "__main__":
    asyncio.run(main())
