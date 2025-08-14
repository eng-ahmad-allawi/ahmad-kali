from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def fetch_dynamic_content(url, wait_for_element=None, timeout=10):
    """
    يجلب المحتوى الديناميكي من عنوان URL محدد باستخدام Selenium.

    Args:
        url (str): عنوان URL للصفحة المراد جلبها.
        wait_for_element (tuple, optional): زوج (By.STRATEGY, locator) للعنصر الذي يجب انتظاره.
                                            مثال: (By.ID, 'content-div') أو (By.CLASS_NAME, 'post-text').
                                            إذا كان None، فإنه ينتظر تحميل الصفحة بالكامل.
        timeout (int): الحد الأقصى للوقت بالثواني لانتظار تحميل العنصر أو الصفحة.

    Returns:
        str or None: المحتوى الديناميكي للصفحة كـ HTML، أو None في حالة الفشل.
    """
    options = Options()
    options.add_argument('--headless')  # تشغيل المتصفح في الوضع الخفي (بدون واجهة رسومية)
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')

    # تحديد مسار ChromeDriver
    # تأكد من أن chromedriver موجود في المسار أو حدد مساره الكامل هنا
    service = Service(executable_path="/usr/bin/chromedriver")

    driver = None
    try:
        driver = webdriver.Chrome(service=service, options=options)
        driver.get(url)

        if wait_for_element:
            WebDriverWait(driver, timeout).until(
                EC.presence_of_element_located(wait_for_element)
            )
        else:
            # انتظر حتى يتم تحميل الصفحة بالكامل (يمكن تعديل هذا الشرط حسب الحاجة)
            WebDriverWait(driver, timeout).until(
                EC.presence_of_element_located((By.TAG_NAME, 'body'))
            )

        return driver.page_source

    except Exception as e:
        print(f"حدث خطأ أثناء جلب المحتوى الديناميكي من {url}: {e}")
        return None
    finally:
        if driver:
            driver.quit()

if __name__ == '__main__':
    print("اختبار دالة جلب المحتوى الديناميكي...")

    # مثال 1: جلب محتوى صفحة ثابتة (للتأكد من أن Selenium يعمل)
    test_url_static = "https://www.google.com"
    print(f"\nجلب المحتوى من: {test_url_static}")
    content_static = fetch_dynamic_content(test_url_static)
    if content_static:
        print(f"تم جلب {len(content_static)} بايت من المحتوى.")
        # يمكنك حفظ المحتوى في ملف للتحقق منه
        # with open("google_content.html", "w", encoding="utf-8") as f:
        #     f.write(content_static)
        # print("تم حفظ المحتوى في google_content.html")
    else:
        print("فشل جلب المحتوى من الصفحة الثابتة.")

    print("\n" + "=" * 50 + "\n")

    # مثال 2: جلب محتوى من صفحة ديناميكية (مثال افتراضي)
    # ملاحظة: قد تحتاج إلى استبدال هذا بعنوان URL لصفحة تحتوي على محتوى ديناميكي فعلي
    # وانتظار عنصر معين يظهر بعد تحميل JavaScript.
    test_url_dynamic = "https://www.example.com" # استبدل هذا بعنوان URL لصفحة ديناميكية حقيقية
    # مثال على انتظار عنصر بمعرف 'dynamic-data'
    # wait_condition = (By.ID, 'dynamic-data')
    wait_condition = (By.TAG_NAME, 'h1') # انتظار عنصر h1 كاختبار افتراضي

    print(f"جلب المحتوى الديناميكي من: {test_url_dynamic} (انتظار {wait_condition})")
    content_dynamic = fetch_dynamic_content(test_url_dynamic, wait_for_element=wait_condition)
    if content_dynamic:
        print(f"تم جلب {len(content_dynamic)} بايت من المحتوى الديناميكي.")
        # with open("dynamic_content.html", "w", encoding="utf-8") as f:
        #     f.write(content_dynamic)
        # print("تم حفظ المحتوى في dynamic_content.html")
    else:
        print("فشل جلب المحتوى من الصفحة الديناميكية.")

    print("\n" + "=" * 50 + "\n")

    # مثال 3: اختبار حالة الفشل (عنوان URL غير صالح)
    test_url_invalid = "http://invalid-url-example-12345.com"
    print(f"جلب المحتوى من: {test_url_invalid} (عنوان URL غير صالح)")
    content_invalid = fetch_dynamic_content(test_url_invalid)
    if content_invalid:
        print("خطأ: تم جلب محتوى من عنوان URL غير صالح.")
    else:
        print("✅ فشل جلب المحتوى من عنوان URL غير صالح كما هو متوقع.")


