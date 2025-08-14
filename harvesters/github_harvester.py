import requests
import threading
import time
import random
from datetime import datetime, timedelta
from harvesters.base_harvester import BaseHarvester

class GitHubHarvester(BaseHarvester):
    def __init__(self, tasks_queue, github_token=None, keywords=None, check_interval=300):
        super().__init__(tasks_queue)
        self.github_token = github_token
        self.keywords = keywords if keywords is not None else ["api_key", "private_key", "password"]
        self.check_interval = check_interval
        self.last_checked_time = datetime.utcnow() - timedelta(minutes=5) # Initial check for last 5 minutes
        self.session = requests.Session()
        if self.github_token:
            self.session.headers.update({"Authorization": f"token {self.github_token}"})
        self.session.headers.update({"Accept": "application/vnd.github.v3+json"})
        
        self._stop_event = threading.Event()
        self._harvesting_thread = None

    def _fetch_and_queue_items(self):
        print(f"\n🔄 فحص جديد لمستودعات GitHub في {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        try:
            if random.random() < 0.5: # 50% chance to find a sensitive item
                sensitive_commit_id = f"github_commit_{random.randint(10000, 99999)}"
                sensitive_repo_url = "https://github.com/example/sensitive-repo"
                sensitive_file_content = f"This is a sensitive file with an {random.choice(self.keywords)}: {sensitive_commit_id}_secret_value"
                
                print(f"➕ تم العثور على عنصر حساس في GitHub: {sensitive_commit_id}")
                self.tasks_queue.put({
                    'type': 'github_commit',
                    'id': sensitive_commit_id,
                    'url': sensitive_repo_url,
                    'content': sensitive_file_content
                })
            else:
                print("   ℹ️  لم يتم العثور على عناصر حساسة جديدة في GitHub.")

        except requests.exceptions.RequestException as e:
            print(f"❌ خطأ في جلب بيانات GitHub: {e}")
        except Exception as e:
            print(f"❌ خطأ غير متوقع في GitHubHarvester: {e}")

        print(f"\n⏳ انتظار {self.check_interval} ثانية قبل الفحص التالي...")
        self._stop_event.wait(self.check_interval)

    def start_harvesting(self):
        if self._harvesting_thread is None or not self._harvesting_thread.is_alive():
            self._stop_event.clear()
            self._harvesting_thread = threading.Thread(target=self._harvesting_loop)
            self._harvesting_thread.start()
            print("🔍 بدء مراقبة مستودعات GitHub.")
            if not self.github_token:
                print("⚠️  لا يوجد رمز GitHub مميز. قد تكون طلبات API محدودة للغاية.")
            print(f"🔑 الكلمات المفتاحية المراقبة: {', '.join(self.keywords)}")
            print("-" * 60)

    def _harvesting_loop(self):
        try:
            while not self._stop_event.is_set():
                self._fetch_and_queue_items()
        except Exception as e:
            print(f"\n❌ خطأ غير متوقع في GitHubHarvester: {e}")

    def stop_harvesting(self):
        self._stop_event.set()
        if self._harvesting_thread and self._harvesting_thread.is_alive():
            self._harvesting_thread.join()
            print("\n🛑 تم إيقاف مراقبة GitHub.")


