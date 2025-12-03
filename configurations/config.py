import os
from dotenv import load_dotenv

load_dotenv()

API_TOKEN = os.getenv('TOKEN')
ADMIN_IDS = [7950838601]

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

subscribers = []
