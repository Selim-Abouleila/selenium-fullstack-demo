import socket 
import sys 
import threading 
import time 
from pathlib import Path 
import pytest 
from werkzeug.serving import make_server 
from selenium import webdriver 
from selenium.webdriver.chrome.options import Options as ChromeOptions 
from selenium.webdriver.firefox.options import Options as FirefoxOptions 

ROOT_DIR = Path(__file__).resolve().parents[1] 
sys.path.insert(0, str(ROOT_DIR)) 
from app import create_app 

def get_free_port(): 
    sock = socket.socket() 
    sock.bind(("127.0.0.1", 0)) 
    port = sock.getsockname()[1] 
    sock.close() 
    return port 

def pytest_addoption(parser): 
    parser.addoption( 
        "--browser", 
        action="store", 
        default="chrome", 
        choices=["chrome", "firefox"], 
        help="Browser to run Selenium tests with", 
    ) 

@pytest.fixture(scope="session")
def live_server(): 
    port = get_free_port() 
    url = f"http://127.0.0.1:{port}" 
    flask_app = create_app({"TESTING": True}) 
    server = make_server("127.0.0.1", port, flask_app) 
    thread = threading.Thread(target=server.serve_forever) 
    thread.daemon = True 
    thread.start() 
    time.sleep(0.5) 
    yield url 
    server.shutdown() 
    thread.join(timeout=2) 

import os
import requests

@pytest.fixture(autouse=True)
def reset_test_data(live_server): 
    response = requests.post(f"{live_server}/__test__/reset", timeout=2) 
    response.raise_for_status() 

@pytest.fixture
def driver(request): 
    browser_name = request.config.getoption("--browser") 
    is_headless = os.environ.get("HEADLESS", "1") != "0"
    
    if browser_name == "firefox": 
        options = FirefoxOptions() 
        if is_headless:
            options.add_argument("-headless") 
        browser = webdriver.Firefox(options=options) 
    else: 
        options = ChromeOptions() 
        if is_headless:
            options.add_argument("--headless=new") 
        options.add_argument("--window-size=1280,720") 
        browser = webdriver.Chrome(options=options) 
    
    browser.implicitly_wait(0)
    
    yield browser 
    browser.quit() 
