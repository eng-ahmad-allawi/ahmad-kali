import threading
import time
import collections

class ResourcePoolManager:
    def __init__(self, resources, rate_limit_per_minute=None):
        """
        يهيئ مدير مجمع الموارد.

        Args:
            resources (list): قائمة بالموارد المتاحة (مثل مفاتيح API).
            rate_limit_per_minute (int, optional): الحد الأقصى لعدد مرات استخدام المورد في الدقيقة.
                                                 إذا كان None، فلا يوجد حد للمعدل.
        """
        self.available_resources = collections.deque(resources)
        self.in_use_resources = {}
        self.resource_timestamps = collections.defaultdict(collections.deque)
        self.lock = threading.Lock()
        self.rate_limit_per_minute = rate_limit_per_minute
        # Calculate the minimum interval between uses for a single resource
        self.min_interval_per_resource = 60.0 / rate_limit_per_minute if rate_limit_per_minute else 0

    def acquire_resource(self, timeout=None):
        """
        يحصل على مورد من المجمع.

        Args:
            timeout (float, optional): الحد الأقصى للوقت بالثواني للانتظار للحصول على مورد.
                                     إذا كان None، فإنه ينتظر إلى أجل غير مسمى.

        Returns:
            any or None: المورد المكتسب، أو None إذا انتهت المهلة.
        """
        start_time = time.time()
        while True:
            with self.lock:
                if not self.available_resources:
                    if timeout is not None and (time.time() - start_time) > timeout:
                        return None
                    # لا توجد موارد متاحة، انتظر قليلاً وحاول مرة أخرى
                    time.sleep(0.1)
                    continue

                # حاول الحصول على مورد صالح
                resource_found = False
                for _ in range(len(self.available_resources)): # iterate through available resources
                    resource = self.available_resources.popleft()
                    
                    # تطبيق حد المعدل إذا كان موجودًا
                    if self.rate_limit_per_minute:
                        current_time = time.time()
                        # إزالة الطوابع الزمنية القديمة التي تجاوزت دقيقة واحدة
                        while self.resource_timestamps[resource] and \
                              self.resource_timestamps[resource][0] <= current_time - 60:
                            self.resource_timestamps[resource].popleft()

                        # إذا تجاوز المورد حد المعدل، أعده إلى القائمة وحاول موردًا آخر
                        if len(self.resource_timestamps[resource]) >= self.rate_limit_per_minute:
                            self.available_resources.append(resource) # أعده إلى نهاية القائمة
                            continue # حاول المورد التالي
                        
                        # تحقق من آخر استخدام للمورد
                        if self.resource_timestamps[resource]:
                            time_since_last_use = current_time - self.resource_timestamps[resource][-1]
                            if time_since_last_use < self.min_interval_per_resource:
                                # لم يمر الوقت الكافي، أعد المورد وحاول موردًا آخر
                                self.available_resources.append(resource)
                                continue

                    # إذا وصلنا إلى هنا، فقد حصلنا على مورد صالح
                    self.in_use_resources[resource] = time.time()
                    self.resource_timestamps[resource].append(time.time())
                    resource_found = True
                    return resource
                
                # إذا لم يتم العثور على مورد صالح بعد التكرار على جميع الموارد المتاحة
                if not resource_found:
                    if timeout is not None and (time.time() - start_time) > timeout:
                        return None
                    time.sleep(0.1) # انتظر قليلاً وحاول مرة أخرى

    def release_resource(self, resource):
        """
        يحرر موردًا ويعيده إلى المجمع.

        Args:
            resource (any): المورد المراد تحريره.
        """
        with self.lock:
            if resource in self.in_use_resources:
                del self.in_use_resources[resource]
                self.available_resources.append(resource)
                print(f"تم تحرير المورد: {resource}")
            else:
                print(f"خطأ: المورد {resource} ليس قيد الاستخدام أو غير معروف.")

    def get_status(self):
        """
        يعيد حالة المجمع.

        Returns:
            dict: قاموس يحتوي على عدد الموارد المتاحة والمستخدمة.
        """
        with self.lock:
            return {
                "available": len(self.available_resources),
                "in_use": len(self.in_use_resources),
                "total": len(self.available_resources) + len(self.in_use_resources)
            }

if __name__ == '__main__':
    print("اختبار فئة ResourcePoolManager...")

    # مثال 1: بدون حد للمعدل
    print("\n--- مثال 1: بدون حد للمعدل ---")
    api_keys_no_limit = ["key1", "key2", "key3"]
    manager_no_limit = ResourcePoolManager(api_keys_no_limit)

    print("الحالة الأولية:", manager_no_limit.get_status())

    key_a = manager_no_limit.acquire_resource()
    print(f"تم الحصول على: {key_a}. الحالة: {manager_no_limit.get_status()}")

    key_b = manager_no_limit.acquire_resource()
    print(f"تم الحصول على: {key_b}. الحالة: {manager_no_limit.get_status()}")

    manager_no_limit.release_resource(key_a)
    print(f"تم تحرير: {key_a}. الحالة: {manager_no_limit.get_status()}")

    key_c = manager_no_limit.acquire_resource()
    print(f"تم الحصول على: {key_c}. الحالة: {manager_no_limit.get_status()}")

    # مثال 2: مع حد للمعدل (مفتاح واحد لكل 5 ثوانٍ)
    print("\n--- مثال 2: مع حد للمعدل (مفتاح واحد لكل 5 ثوانٍ) ---")
    api_keys_with_limit = ["limited_key_1", "limited_key_2"]
    manager_with_limit = ResourcePoolManager(api_keys_with_limit, rate_limit_per_minute=12) # 12 استخدام في الدقيقة = 1 استخدام كل 5 ثوانٍ

    print("الحالة الأولية:", manager_with_limit.get_status())

    # الحصول على المفتاح الأول
    lk1 = manager_with_limit.acquire_resource()
    print(f"تم الحصول على: {lk1}. الحالة: {manager_with_limit.get_status()}")

    # محاولة الحصول على نفس المفتاح مباشرة (يجب أن يفشل أو ينتظر)
    print("محاولة الحصول على مفتاح آخر مباشرة...")
    lk_fail = manager_with_limit.acquire_resource(timeout=2) # انتظر 2 ثانية كحد أقصى
    if lk_fail:
        print(f"تم الحصول على: {lk_fail} (بشكل غير متوقع). الحالة: {manager_with_limit.get_status()}")
        manager_with_limit.release_resource(lk_fail)
    else:
        print("فشل الحصول على مفتاح آخر ضمن المهلة (متوقع).")

    print("انتظر 5 ثوانٍ للسماح بانتهاء حد المعدل...")
    time.sleep(5)

    # محاولة الحصول على المفتاح مرة أخرى بعد انتهاء حد المعدل
    lk_success = manager_with_limit.acquire_resource(timeout=2)
    if lk_success:
        print(f"تم الحصول على: {lk_success} (بعد الانتظار). الحالة: {manager_with_limit.get_status()}")
        manager_with_limit.release_resource(lk_success)
    else:
        print("فشل الحصول على مفتاح بعد الانتظار (غير متوقع).")

    manager_with_limit.release_resource(lk1)
    print(f"تم تحرير: {lk1}. الحالة: {manager_with_limit.get_status()}")

    print("\nاكتملت الأمثلة.")


