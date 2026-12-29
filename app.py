"""Run the RoadmapIQ web app: python app.py"""
from dotenv import load_dotenv

from roadmapiq.web import create_app

load_dotenv()

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
