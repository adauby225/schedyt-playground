import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class RabbitMQConfig:
    """RabbitMQ configuration class"""
    host: str = os.getenv('RABBITMQ_HOST','localhost')
    port: str = os.getenv('RABBITMQ_PORT','5672')
    virtual_host: str = os.getenv('RABBITMQ_VHOST','/')
    username: str = os.getenv('RABBITMQ_USER', 'guest')
    password: str = os.getenv('RABBITMQ_USER_PASSWORD', 'guest')
    binding_key: str = os.getenv('RABBITMQ_BINDING_KEY', 'event.playground.*')
    exchange_name: str = os.getenv('RABBITMQ_EXCHANGE_NAME', 'playground_exchange')
    queue: str = os.getenv('RABBITMQ_QUEUE','q.playground')
    
    connection_timeout: int = 30
    heartbeat: int = 600
    
    @property
    def connection_url(self) -> str:
        """Génère l'URL de connexion RabbitMQ"""
        vhost = self.virtual_host if self.virtual_host != '/' else ''
        return f"amqp://{self.username}:{self.password}@{self.host}:{self.port}{vhost}"
        
        
    def __repr__(self) -> str:
        return f"RabbitMQ Connection parameters (host={self.host}, port={self.port}, user={self.username}, binding_key={self.binding_key}), virtual_host={self.virtual_host}"