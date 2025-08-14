import random
import requests
import threading
import time
from collections import deque

class DynamicProxyManager:
    def __init__(self, proxy_list=None, test_url="http://www.google.com", test_timeout=5, max_failures=3):
        self.lock = threading.Lock()
        self.proxies = deque()
        self.proxy_failures = {} # نقل التهيئة إلى هنا
        if proxy_list:
            for proxy in proxy_list:
                self.add_proxy(proxy)
        self.test_url = test_url
        self.test_timeout = test_timeout
        self.max_failures = max_failures
        self.active_testing = False

    def add_proxy(self, proxy):
        """
        يضيف بروكسي جديد إلى القائمة.
        البروكسي يجب أن يكون بتنسيق \'http://host:port\' أو \'https://host:port\'.
        """
        with self.lock:
            if proxy not in self.proxies:
                self.proxies.append(proxy)
                self.proxy_failures[proxy] = 0
                print(f"تمت إضافة البروكسي: {proxy}")

    def remove_proxy(self, proxy):
        """
        يزيل بروكسي من القائمة.
        """
        with self.lock:
            if proxy in self.proxies:
                self.proxies.remove(proxy)
                if proxy in self.proxy_failures:
                    del self.proxy_failures[proxy]
                print(f"تمت إزالة البروكسي: {proxy}")

    def get_proxy(self):
        """
        يعيد بروكسي عشوائي من القائمة المتاحة.
        """
        with self.lock:
            if not self.proxies:
                print("لا توجد بروكسيات متاحة.")
                return None
            # اختيار بروكسي عشوائي من القائمة
            return random.choice(list(self.proxies))

    def _test_proxy(self, proxy):
        """
        دالة داخلية لاختبار بروكسي واحد.
        """
        try:
            proxies = {
                "http": proxy,
                "https": proxy,
            }
            response = requests.get(self.test_url, proxies=proxies, timeout=self.test_timeout)
            if response.status_code == 200:
                with self.lock:
                    self.proxy_failures[proxy] = 0  # إعادة تعيين عدد الفشل عند النجاح
                return True
            else:
                print(f"البروكسي {proxy} فشل في الاختبار برمز حالة {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"البروكسي {proxy} فشل في الاختبار: {e}")
            return False

    def test_all_proxies(self):
        """
        يختبر جميع البروكسيات في القائمة ويزيل تلك التي تفشل بشكل متكرر.
        """
        if self.active_testing:
            print("اختبار البروكسيات قيد التشغيل بالفعل.")
            return

        self.active_testing = True
        print("بدء اختبار جميع البروكسيات...")
        proxies_to_test = list(self.proxies) # عمل نسخة لتجنب مشاكل التعديل أثناء التكرار
        for proxy in proxies_to_test:
            if not self._test_proxy(proxy):
                with self.lock:
                    self.proxy_failures[proxy] = self.proxy_failures.get(proxy, 0) + 1
                    if self.proxy_failures[proxy] >= self.max_failures:
                        print(f"البروكسي {proxy} تجاوز الحد الأقصى للفشل، تتم إزالته.")
                        self.remove_proxy(proxy)
            time.sleep(0.1) # تأخير بسيط لتجنب إغراق الخادم
        self.active_testing = False
        print("اكتمل اختبار البروكسيات.")

    def start_auto_testing(self, interval_seconds=300):
        """
        يبدأ عملية اختبار تلقائي للبروكسيات في خلفية.
        """
        def auto_test_loop():
            while True:
                self.test_all_proxies()
                time.sleep(interval_seconds)

        if not hasattr(self, '_auto_test_thread') or not self._auto_test_thread.is_alive():
            self._auto_test_thread = threading.Thread(target=auto_test_loop, daemon=True)
            self._auto_test_thread.start()
            print(f"بدء الاختبار التلقائي للبروكسيات كل {interval_seconds} ثانية.")
        else:
            print("الاختبار التلقائي قيد التشغيل بالفعل.")

    def get_all_proxies(self):
        """
        يعيد قائمة بجميع البروكسيات المتاحة حاليًا.
        """
        with self.lock:
            return list(self.proxies)

if __name__ == '__main__':
    # أمثلة على الاستخدام
    initial_proxies = [
        "http://1.1.1.1:8080", # بروكسي وهمي
        "http://2.2.2.2:3128", # بروكسي وهمي
        "http://3.3.3.3:8888", # بروكسي وهمي
    ]
    
    # يمكنك استخدام بروكسيات حقيقية للاختبار الفعلي
    # real_proxies = [
    #     "http://your_real_proxy1:port",
    #     "http://your_real_proxy2:port",
    # ]

    manager = DynamicProxyManager(initial_proxies)

    print("\nالبروكسيات الأولية:", manager.get_all_proxies())

    # جلب بروكسي
    proxy1 = manager.get_proxy()
    print("\nبروكسي تم جلبه:", proxy1)

    # إضافة بروكسي جديد
    manager.add_proxy("http://4.4.4.4:8080")
    print("البروكسيات بعد الإضافة:", manager.get_all_proxies())

    # إزالة بروكسي
    manager.remove_proxy("http://1.1.1.1:8080")
    print("البروكسيات بعد الإزالة:", manager.get_all_proxies())

    # بدء الاختبار التلقائي (يعمل في الخلفية)
    manager.start_auto_testing(interval_seconds=10) # اختبر كل 10 ثوانٍ لأغراض العرض

    print("\nانتظر 15 ثانية للسماح للاختبار التلقائي بالعمل...")
    time.sleep(15)
    print("البروكسيات بعد الاختبار التلقائي:", manager.get_all_proxies())

    # جلب بروكسي آخر
    proxy2 = manager.get_proxy()
    print("\nبروكسي تم جلبه:", proxy2)

    print("\nانتظر 15 ثانية أخرى...")
    time.sleep(15)
    print("البروكسيات بعد الاختبار التلقائي الثاني:", manager.get_all_proxies())

    # إيقاف مؤقت للاختبار التلقائي (لا توجد دالة إيقاف صريحة هنا، يعتمد على إغلاق البرنامج)
    # في تطبيق حقيقي، ستحتاج إلى آلية لإيقاف الخيط بشكل رشيق.

    print("\nاكتملت الأمثلة.")

