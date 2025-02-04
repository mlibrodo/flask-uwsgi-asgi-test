from flask import Flask
import time

app = Flask(__name__)

@app.route('/')
def delayed_response():
    time.sleep(5)  # Sleep for 5 seconds
    return "This response was delayed by 5 seconds!"

if __name__ == '__main__':
    app.run(debug=True)
