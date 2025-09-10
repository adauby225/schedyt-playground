import asyncio
import logging

from aio_pika import ExchangeType, connect
from aio_pika.abc import AbstractIncomingMessage

async def receive_message() -> None:
    connection = await connect("amqp://brokerUser:Pas5wr.d@localhost/",)
    #Create a channel
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)
    
    #Declare a exchange 
    topic_event_exchange = await channel.declare_exchange(
        "playground_exchange", ExchangeType.TOPIC,
    )
    
    #Declaring queue
    queue = await channel.declare_queue(
        "q.playground", durable=False ,   
    )
    
    binding_keys = ['event.playground.*','message.playground.*']
    
    for binding_key in binding_keys:
        await queue.bind(topic_event_exchange, routing_key=binding_key)
        
    async with queue.iterator() as iterator:
        message: AbstractIncomingMessage
        async for message in iterator:
            async with message.process():
                print(f" [x] {message.routing_key}:{message.body!r}")
                
                
                
if __name__ == "__main__":
    asyncio.run(receive_message())
    
        
    