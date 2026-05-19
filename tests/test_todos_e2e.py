from __future__ import annotations 

import pytest
from selenium.webdriver.common.by import By 
from selenium.webdriver.remote.webdriver import WebDriver 
from selenium.webdriver.support import expected_conditions as EC 
from selenium.webdriver.support.ui import WebDriverWait 

TODO_INPUT = (By.CSS_SELECTOR, "[data-testid='todo-input']") 
ADD_BUTTON = (By.CSS_SELECTOR, "[data-testid='add-todo']") 
ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-testid='error-message']") 
EMPTY_MESSAGE = (By.CSS_SELECTOR, "[data-testid='empty-message']") 
TODO_LIST = (By.CSS_SELECTOR, "[data-testid='todo-list']") 
TODO_ITEMS = (By.CSS_SELECTOR, "[data-testid='todo-item']") 
PAGE_TITLE = (By.CSS_SELECTOR, "[data-testid='page-title']") 

def wait(driver: WebDriver) -> WebDriverWait: 
    return WebDriverWait(driver, 10) 

def open_app(driver: WebDriver, base_url: str) -> None: 
    driver.get(base_url) 
    wait(driver).until(EC.visibility_of_element_located(PAGE_TITLE)) 

def add_todo(driver: WebDriver, title: str) -> None: 
    input_element = wait(driver).until(EC.visibility_of_element_located(TODO_INPUT)) 
    input_element.clear() 
    input_element.send_keys(title) 
    driver.find_element(*ADD_BUTTON).click() 
    wait(driver).until( 
        lambda current_driver: title in current_driver.find_element(*TODO_LIST).text 
    ) 

def get_todo_items(driver: WebDriver): 
    return driver.find_elements(*TODO_ITEMS) 

def test_page_loads(driver: WebDriver, live_server): 
    open_app(driver, live_server) 
    assert driver.find_element(*PAGE_TITLE).text == "Todo App" 
    assert driver.find_element(*EMPTY_MESSAGE).text == "No todos yet." 

def test_user_can_create_todo(driver: WebDriver, live_server): 
    open_app(driver, live_server) 
    add_todo(driver, "Buy milk") 
    items = get_todo_items(driver) 
    assert len(items) == 1 
    assert "Buy milk" in items[0].text 

def test_user_can_complete_todo(driver: WebDriver, live_server): 
    open_app(driver, live_server) 
    add_todo(driver, "Write Selenium test") 
    item = get_todo_items(driver)[0] 
    item.find_element(By.CSS_SELECTOR, "[data-testid='complete-todo']").click() 
    
    from selenium.common.exceptions import StaleElementReferenceException
    def is_completed(current_driver):
        try:
            return current_driver.find_element(*TODO_ITEMS).get_attribute("data-completed") == "true"
        except StaleElementReferenceException:
            return False

    wait(driver).until(is_completed) 
    
    completed_item = get_todo_items(driver)[0] 
    assert completed_item.get_attribute("data-completed") == "true"
