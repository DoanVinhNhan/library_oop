import asyncio
from playwright.async_api import async_playwright
import os

BASE_URL = "http://localhost:5004"
OUTPUT_DIR = "../Báo cáo/Hình"

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

async def login(page, username, password):
    await page.goto(f"{BASE_URL}/")
    print(f"Logging in as {username}...")
    try:
        # Check if already logged in or redirection happens
        if "login" in page.url or await page.query_selector("#landing_username"):
             await page.fill("#landing_username", username)
             await page.fill("#landing_password", password)
             await page.click("button[type='submit']")
             await page.wait_for_load_state('networkidle')
    except Exception as e:
        print(f"Login skip/error: {e}")

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        
        # Standardize Viewport for Laptop/Desktop feel
        VIEWPORT = {'width': 1440, 'height': 900}
        
        # --- 1. GUEST ROLE (Fresh Context) ---
        print("--- Capturing Guest Role ---")
        context_guest = await browser.new_context(viewport=VIEWPORT)
        page_guest = await context_guest.new_page()
        
        # Landing
        await page_guest.goto(f"{BASE_URL}/")
        await page_guest.wait_for_selector(".card") 
        await page_guest.wait_for_timeout(500)
        await page_guest.screenshot(path=f"{OUTPUT_DIR}/guest_landing.png")
        
        # Catalog (Requires Search)
        await page_guest.goto(f"{BASE_URL}/ui/catalog")
        await page_guest.wait_for_selector("#simpleSearchQuery")
        # Search for empty string to hopefully list all books or a common term
        await page_guest.fill("#simpleSearchQuery", "") 
        await page_guest.click("button.btn-primary") # Click Search
        
        try:
            await page_guest.wait_for_selector(".book-card", timeout=10000)
            await page_guest.wait_for_timeout(2000) # Wait for images to load
            await page_guest.screenshot(path=f"{OUTPUT_DIR}/guest_catalog.png")
            
            # Book Details (Click first result)
            btns = await page_guest.query_selector_all(".book-card a")
            
            if btns:
                await btns[0].click()
                await page_guest.wait_for_selector(".header-bar", timeout=5000) 
                await page_guest.wait_for_timeout(500)
                await page_guest.screenshot(path=f"{OUTPUT_DIR}/guest_book_details.png")
            else:
                 print("No buttons found for details")
                 
        except Exception as e:
            print(f"Guest catalog/details error: {e}")
            await page_guest.screenshot(path=f"{OUTPUT_DIR}/guest_catalog_error.png")

        await context_guest.close()

        # --- 2. ADMIN ROLE (Fresh Context) ---
        print("--- Capturing Admin Role ---")
        context_admin = await browser.new_context(viewport=VIEWPORT)
        page_admin = await context_admin.new_page()
        
        await login(page_admin, 'admin', '123456')
        
        # Dashboard
        await page_admin.goto(f"{BASE_URL}/ui/admin")
        await page_admin.wait_for_selector(".card") # .stat-card does not exist, use .card
        await page_admin.wait_for_selector("#loansChart") # Wait for chart to be present
        await page_admin.wait_for_timeout(1500) # Allow chart.js animation
        await page_admin.screenshot(path=f"{OUTPUT_DIR}/admin_dashboard.png") 

        # Members
        await page_admin.goto(f"{BASE_URL}/ui/members")
        try:
             await page_admin.wait_for_selector(".member-card", timeout=5000)
        except:
             print("No members found or timeout waiting for member list")
        await page_admin.wait_for_timeout(500)
        await page_admin.screenshot(path=f"{OUTPUT_DIR}/admin_members.png")
        
        # Manage Books (Admin Inventory)
        await page_admin.goto(f"{BASE_URL}/ui/manage/books")
        try:
             await page_admin.wait_for_selector("table tbody", timeout=5000)
        except:
             pass
        await page_admin.screenshot(path=f"{OUTPUT_DIR}/admin_manage_books.png")
        
        # Circulation
        await page_admin.goto(f"{BASE_URL}/ui/circulation")
        try:
             await page_admin.wait_for_selector("#co_memberId", timeout=5000) 
        except:
             pass
        await page_admin.screenshot(path=f"{OUTPUT_DIR}/admin_circulation.png")
        
        # Settings
        # Assuming settings is header or bottom of dashboard, take another shot if needed or rely on dashboard
        await page_admin.screenshot(path=f"{OUTPUT_DIR}/admin_settings.png")
        
        await context_admin.close()
        
        # --- 3. MEMBER ROLE (Fresh Context) ---
        print("--- Capturing Member Role ---")
        context_member = await browser.new_context(viewport=VIEWPORT)
        page_member = await context_member.new_page()
        
        await login(page_member, 'member1', '123456')
        
        # Dashboard
        await page_member.goto(f"{BASE_URL}/") 
        await page_member.wait_for_selector(".card") 
        await page_member.screenshot(path=f"{OUTPUT_DIR}/member_dashboard.png")
        
        # Holds
        await page_member.goto(f"{BASE_URL}/ui/holds")
        await page_member.wait_for_timeout(500)
        await page_member.screenshot(path=f"{OUTPUT_DIR}/member_holds.png")
        
        # Member Catalog (Same search logic)
        await page_member.goto(f"{BASE_URL}/ui/catalog")
        await page_member.wait_for_selector("#simpleSearchQuery")
        await page_member.fill("#simpleSearchQuery", "Python") 
        await page_member.click("button.btn-primary")
        try:
             await page_member.wait_for_selector(".book-card", timeout=5000)
             await page_member.screenshot(path=f"{OUTPUT_DIR}/member_catalog.png") # Optional if needed
        except:
             pass

        await context_member.close()

        await browser.close()
        print("Done! Screenshots saved to " + OUTPUT_DIR)

if __name__ == "__main__":
    asyncio.run(run())
