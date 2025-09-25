# schedyt-playground

📋 **Prerequisites**

**Required Software**

* Python 3.8 or higher
* RabbitMQ 3.8 or higher
* Git (for cloning)

**Checking prerequisites**

```bash
# Check Python
python --version
python3 --version

# Check RabbitMQ (must be installed and running)
sudo systemctl status rabbitmq-server  # Linux
brew services list | grep rabbitmq    # Mac
```

---

🛠️ **Installation**

1. **Clone the project**

```bash
git clone 
cd schedyt-playground
```

2. **Create a virtual environment**

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

If you don’t have a requirements.txt file, install manually:

```bash
pip install flask flask-socketio aio-pika python-dotenv
```

4. **Environment configuration**

Create a `.env` file at the root of the project:

```env
# RabbitMQ Configuration
RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
RABBITMQ_VHOST=/
RABBITMQ_USER=guest
RABBITMQ_USER_PASSWORD=guest
RABBITMQ_BINDING_KEY=event.playground.*
RABBITMQ_EXCHANGE_NAME=playground_exchange
RABBITMQ_QUEUE=q.playground

# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your_super_secret_key
```

---

🚀 **Running the Application**

### Development Mode

1. **Start RabbitMQ**

```bash
# Linux (systemd)
sudo systemctl start rabbitmq-server

# Mac (Homebrew)
brew services start rabbitmq

# Docker
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

2. **Start the Flask application**

```bash
# From the project root
flask --app app.main run --debug

# Or with a specific port
flask --app app.main run --debug --port 3000

# Alternative with Python
python -m flask --app app.main run --debug
```

### Production Mode

**With Gunicorn + Eventlet (Recommended)**

```bash
pip install gunicorn eventlet

# Start with Gunicorn
gunicorn --bind 0.0.0.0:5000 --worker-class eventlet -w 1 app.main:app

# With advanced configuration
gunicorn --bind 0.0.0.0:5000 --worker-class eventlet --workers 4 --threads 2 --timeout 120 app.main:app
```

**With Waitress (Cross-platform)**

```bash
pip install waitress
waitress-serve --host 0.0.0.0 --port 5000 app.main:app
```

---

📁 **Project Structure**

```
schedyt-playground/
├── app/
│   ├── main.py              # Main Flask application
│   ├── receiver_message.py  # RabbitMQ consumer
│   ├── rabbit_mq_config.py  # RabbitMQ configuration
│   └── templates/
│       └── index.html       # Web interface
├── .env                     # Environment variables
├── requirements.txt         # Python dependencies
└── README.md
```

---

🌐 **Usage**

**Access the application**

* URL: [http://localhost:5000](http://localhost:5000)
* Web interface: Real-time monitoring dashboard

**Features**

* ✅ Real-time display of RabbitMQ messages
* ✅ History of the last 10 messages
* ✅ Connection status indicator
* ✅ Message counter
* ✅ Visible RabbitMQ configuration

---

🐛 **Troubleshooting**

**Common error:** `ModuleNotFoundError: No module named 'receiver_message'`

* **Solution:** Run from the correct directory:

```bash
cd /path/to/schedyt-playground
source venv/bin/activate
flask --app app.main run
```

**Error: RabbitMQ connection refused**

* **Solution:** Make sure RabbitMQ is running:

```bash
sudo rabbitmq-server start
# Or restart the service
sudo systemctl restart rabbitmq-server
```

**Error: Port already in use**

* **Solution:** Change the port:

```bash
flask --app app.main run --port 3000
```

---

🔒 **Security**

**Sensitive environment variables**
Never commit your secret keys:

```bash
# Add to your .gitignore
.env
*.pyc
__pycache__/
venv/
```

**Production configuration**

```env
FLASK_ENV=production
DEBUG=False
SECRET_KEY=a_very_long_and_random_key
```

---

📊 **Monitoring**

**Application logs**

```bash
# View logs in real-time
tail -f /var/log/your-app.log

# Logs with Gunicorn
gunicorn --bind 0.0.0.0:5000 --worker-class eventlet --access-logfile - app.main:app
```

**RabbitMQ metrics**

* URL: [http://localhost:15672](http://localhost:15672)
* Default credentials: guest/guest

---

🚀 **Deployment**

**With Docker (optional)**

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--worker-class", "eventlet", "app.main:app"]
```

