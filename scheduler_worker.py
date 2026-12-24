import asyncio
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler

logging.basicConfig(level=logging.INFO)

scheduler = AsyncIOScheduler(
    timezone="Asia/Phnom_Penh",
)


async def main():
    scheduler.start()

    logging.info("Scheduler worker started")

    try:
        while True:
            await asyncio.sleep(60)
    except asyncio.CancelledError:
        raise

    finally:
        scheduler.shutdown(wait=False)
        logging.info("Scheduler worker stopped")


if __name__ == "__main__":
    asyncio.run(main())
