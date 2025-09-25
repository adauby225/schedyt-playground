from asyncio import Event, run
import logging
import json
from json import JSONDecodeError

from aio_pika import ExchangeType, IncomingMessage, connect

from .rabbit_mq_config import RabbitMQConfig

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EventReceiver:

    def __init__(self):
        self.connection = None
        self.channel = None
        self.exchange = None
        self.queue = None
        self.rabbit_config = RabbitMQConfig()

    async def connect_to_rabbitmq(self):
        try:
            self.connection = await connect(
                self.rabbit_config.connection_url,
                timeout=self.rabbit_config.connection_timeout,
            )
            # Create a channel
            self.channel = await self.connection.channel()
            await self.channel.set_qos(prefetch_count=10)

            # Declare a exchange
            self.exchange = await self.channel.declare_exchange(
                self.rabbit_config.exchange_name,
                ExchangeType.TOPIC,
                durable=True
            )

            # Declaring queue
            self.queue = await self.channel.declare_queue(
                self.rabbit_config.queue
                , durable=True
            )

            # Bind queue to exchange
            await self.queue.bind(
                self.exchange,
                routing_key=self.rabbit_config.binding_key
            )
            logger.info("Connected to RabbitMQ successfully")

        except Exception as e:
            logger.error(f"Failed to connect to RabbitMQ: {e}")
            raise

    async def process_message(self, message: IncomingMessage) -> None:
        """Traite un message reçu de RabbitMQ"""

        async with message.process():
            try:
                payload = json.loads(message.body.decode())
                logger.info(f"Triggered event received: {payload}")
            except JSONDecodeError as e:
                logger.error(f"Invalid JSON in message: {e}")
            except Exception as e:
                logger.error(f"Error processing message: {e}")

    async def start_consuming(self):
        """Start consuming message from RabbitMQ"""
        try:
            await self.connect_to_rabbitmq()

            await self.queue.consume(self.process_message)
            logger.info("Started consuming messages from RabbitMQ")
            logger.info(f"Listening on queue: {self.rabbit_config.queue}")
            logger.info(f"Exchange: {self.rabbit_config.exchange_name}")
        except Exception as e:
            logger.error(f"Error starting consumer: {e}")
            raise

    async def disconnect_rabbitmq(self):
        """Close connection to RabbitMQ"""
        if self.connection:
            await self.connection.close()
            logger.info("Disconnected from RabbitMQ")

    async def stop_consuming(self):
        await self.disconnect_rabbitmq()
        logger.info("Stopped consuming messages")


if __name__ == "__main__":
    async def main():
        event_receiver = EventReceiver()
        await event_receiver.start_consuming()

        try:
            await Event().wait()
        except KeyboardInterrupt:
            logger.info("Shutting down...")
            await event_receiver.stop_consuming()


    run(main())
