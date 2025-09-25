from flask import Flask, render_template
from flask_socketio import SocketIO
import asyncio
import json
from threading import Thread, Event
from .receiver_message import EventReceiver
from .rabbit_mq_config import RabbitMQConfig
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = '0199818b8ddb7b0bb858a2'
socketio = SocketIO(app, async_mode='threading')

stop_event = Event()
messages_history = []


class FlaskEventReceiver(EventReceiver):
    def __init__(self):
        super().__init__()
        self.socketio = socketio

    async def process_message(self, message):
        """Traite un message reçu de RabbitMQ et l'envoie via WebSocket"""
        async with message.process():
            try:
                payload = json.loads(message.body.decode())
                logger.info(f"Triggered event received: {payload}")

                message_data = {
                    'payload': payload,
                    'timestamp': asyncio.get_event_loop().time()
                }
                messages_history.append(message_data)

                self.socketio.emit('new_message', {
                    'payload': payload,
                    'timestamp': message_data['timestamp']
                })

            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON in message: {e}")
            except Exception as e:
                logger.error(f"Error processing message: {e}")


def run_rabbitmq_consumer():
    """Lance le consommateur RabbitMQ dans un thread séparé"""

    async def start_receiver():
        event_receiver = FlaskEventReceiver()
        await event_receiver.start_consuming()

        # Attendre jusqu'à ce que stop_event soit déclenché
        while not stop_event.is_set():
            await asyncio.sleep(1)

        await event_receiver.stop_consuming()

    # Créer une nouvelle boucle asyncio pour ce thread
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(start_receiver())
    finally:
        loop.close()


# Démarrer le consommateur RabbitMQ au démarrage de l'application
@app.before_request
def start_rabbitmq_consumer():
    if not hasattr(app, 'rabbitmq_thread'):
        app.rabbitmq_thread = Thread(target=run_rabbitmq_consumer, daemon=True)
        app.rabbitmq_thread.start()
        logger.info("RabbitMQ consumer started")


@app.route('/')
def main():
    return render_template('index.html',
                           messages=messages_history[-10:],
                           config=RabbitMQConfig())


@socketio.on('connect')
def handle_connect():
    logger.info('Client connected')
    socketio.emit('message_history', {'messages': messages_history[-10:]})


@socketio.on('disconnect')
def handle_disconnect():
    logger.info('Client disconnected')


if __name__ == '__main__':
    try:
        socketio.run(app, debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        stop_event.set()
