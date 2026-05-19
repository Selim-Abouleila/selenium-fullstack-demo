from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

def test_addMilk(driver: WebDriver, live_server):

    # 2. Use live_server instead of hardcoded URL
    driver.get(live_server)
    
    wait = WebDriverWait(driver, 10)
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-testid='page-title']")))

    # 3. Use stable locators (Section 10)
    input_element = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-testid='todo-input']")))
    input_element.click()
    input_element.send_keys("Buy Milk")
    
    # Avoid brittle selectors like just "button"
    driver.find_element(By.CSS_SELECTOR, "[data-testid='add-todo']").click()
    
    # 4. Waiting correctly (Section 11) instead of bare assertions that fail due to race conditions
    wait.until( 
        lambda current_driver: "Buy Milk" in current_driver.find_element( 
            By.CSS_SELECTOR, 
            "[data-testid='todo-list']" 
        ).text 
    ) 
    
    # Final assertion (it's safe now that we explicitly waited for the text to appear)
    assert driver.find_element(By.CSS_SELECTOR, "[data-testid=\"todo-title\"]").text == "Buy Milk"
