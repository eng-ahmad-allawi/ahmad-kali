import requests

def validate_api_key(api_key, service_type, validation_endpoint=None, headers=None, params=None):
    """
    يتحقق من صحة مفتاح API عن طريق إجراء استعلام بسيط وغير ضار.

    Args:
        api_key (str): مفتاح API المراد التحقق منه.
        service_type (str): نوع الخدمة (مثل "github", "openai", "generic").
        validation_endpoint (str, optional): نقطة نهاية التحقق المخصصة للخدمة.
        headers (dict, optional): رؤوس HTTP إضافية للطلب.
        params (dict, optional): معلمات الاستعلام الإضافية للطلب.

    Returns:
        bool: True إذا كان مفتاح API صالحًا، وإلا False.
    """
    if service_type == "github":
        # مثال للتحقق من مفتاح GitHub API
        # يتطلب مفتاح GitHub API عادةً مصادقة في الرؤوس
        url = "https://api.github.com/user"
        _headers = {"Authorization": f"token {api_key}"}
        if headers:
            _headers.update(headers)
        try:
            response = requests.get(url, headers=_headers, timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            print(f"خطأ في التحقق من مفتاح GitHub API: {e}")
            return False
    elif service_type == "openai":
        # مثال للتحقق من مفتاح OpenAI API
        # يمكن التحقق من خلال نقطة نهاية بسيطة مثل قائمة النماذج
        url = "https://api.openai.com/v1/models"
        _headers = {"Authorization": f"Bearer {api_key}"}
        if headers:
            _headers.update(headers)
        try:
            response = requests.get(url, headers=_headers, timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            print(f"خطأ في التحقق من مفتاح OpenAI API: {e}")
            return False
    elif service_type == "generic" and validation_endpoint:
        # للخدمات العامة التي توفر نقطة نهاية للتحقق
        try:
            response = requests.get(validation_endpoint, headers=headers, params=params, timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            print(f"خطأ في التحقق من مفتاح API العام: {e}")
            return False
    else:
        print(f"نوع خدمة غير مدعوم أو نقطة نهاية تحقق مفقودة لـ {service_type}.")
        return False

if __name__ == '__main__':
    print("اختبار دالة التحقق من صحة مفاتيح API...")

    # مثال 1: مفتاح GitHub API (وهمي - سيفشل)
    print("\n--- اختبار مفتاح GitHub API (وهمي) ---")
    dummy_github_key = "ghp_thisisadummygithubkeyforexample"
    is_valid_github = validate_api_key(dummy_github_key, "github")
    print(f"هل مفتاح GitHub API صالح؟ {is_valid_github}")

    # مثال 2: مفتاح OpenAI API (وهمي - سيفشل)
    print("\n--- اختبار مفتاح OpenAI API (وهمي) ---")
    dummy_openai_key = "sk-thisisadummyopenaikeyforexample"
    is_valid_openai = validate_api_key(dummy_openai_key, "openai")
    print(f"هل مفتاح OpenAI API صالح؟ {is_valid_openai}")

    # مثال 3: مفتاح عام (وهمي - سيفشل)
    print("\n--- اختبار مفتاح API عام (وهمي) ---")
    dummy_generic_key = "some_generic_api_key_123"
    generic_endpoint = "https://api.publicapis.org/entries" # نقطة نهاية عامة للتحقق
    is_valid_generic = validate_api_key(dummy_generic_key, "generic", validation_endpoint=generic_endpoint)
    print(f"هل مفتاح API العام صالح؟ {is_valid_generic}")

    # ملاحظة: هذه الأمثلة ستفشل لأنها تستخدم مفاتيح وهمية. للتحقق الفعلي، ستحتاج إلى مفاتيح API حقيقية.
    print("\nاكتملت الأمثلة.")


