import requests
import time
import random
import threading
from datetime import datetime
from config import (
    get_enabled_patterns, 
    get_pattern_descriptions,
    DEFAULT_CHECK_INTERVAL,
    API_SETTINGS,
    DISPLAY_SETTINGS,
    SECURITY_SETTINGS,
    MAX_MATCHES_DISPLAY
)
# from database_handler import add_task_to_queue # Removed direct database interaction
from harvesters.base_harvester import BaseHarvester

class PastebinHarvester(BaseHarvester):
    def __init__(self, tasks_queue, api_key=None, demo_mode=True):
        super().__init__(tasks_queue)
        self.api_key = api_key
        self.demo_mode = demo_mode
        self.base_url = API_SETTINGS["base_url"]
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': API_SETTINGS['user_agent']
        })
        
        self.patterns = get_enabled_patterns()
        self.pattern_descriptions = get_pattern_descriptions()
        
        self.processed_pastes = set()
        self.stats = {
            'total_pastes_checked': 0,
            'total_tasks_added': 0,
            'start_time': datetime.now()
        }
        self._stop_event = threading.Event()
        self._harvesting_thread = None

    def get_sample_pastes(self):
        sample_pastes = []
        for i in range(random.randint(1, 4)):
            paste_id = f"demo_{random.randint(1000, 9999)}"
            sample_pastes.append({
                'id': paste_id,
                'url': f"{self.base_url}/{paste_id}",
                'title': f'Demo Paste {i+1}',
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'size': random.randint(500, 5000)
            })
        return sample_pastes
    
    def get_sample_content(self, paste_id):
        sample_contents = [
            """
Configuration backup file:
bitcoin_main_wallet=1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa
ethereum_contract=0x742d35Cc6634C0532925a3b8D4C9db96590c4C5d
backup_date=2024-01-15
admin_email=admin@example.com
server_ip=192.168.1.100
            """,
            """
Wallet addresses for project:
BTC addresses:
- 1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2
- 3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy

ETH addresses:
- 0x8ba1f109551bD432803012645Hac136c22C501e
- 0x5aAeb6053F3E94C9b9A09f33669435E7Ef1BeAed

Contact: support@crypto-project.com
Phone: +1-555-123-4567
            """,
            """
Regular text file with no sensitive patterns.
Just some normal content here for testing.
Random numbers: 12345, 67890
Some text and more text.
Nothing interesting to find in this paste.
            """,
            """
System configuration log:
[2024-01-15 10:30:15] User login: user@company.com
[2024-01-15 10:31:22] BTC transaction: 1JfbZRwdDHKZmuiZgYArJZhcuuzuw2HuMu
[2024-01-15 10:31:25] ETH contract: 0xfB6916095ca1df60bB79Ce92cE3Ea74c37c5d359
[2024-01-15 10:32:10] Server IP: 10.0.0.1
[2024-01-15 10:32:15] API key: abc123def456ghi789jkl012mno345pqr678
            """,
            """
Development environment setup:
database_host=db.example.com
database_user=admin
database_pass=secret123
api_endpoint=https://api.service.com
btc_cold_storage=1Lbcfr7sAHTD9CgdQo3HTMTkV8LK4ZnX71
eth_multisig=0x32Be343B94f860124dC4fEe278FDCBD38C102D88
support_email=help@service.com
            """
        ]
        return random.choice(sample_contents)
    
    def _fetch_and_queue_items(self):
        check_interval = DEFAULT_CHECK_INTERVAL
        if self.demo_mode:
            check_interval = min(check_interval, 30)

        print(f"\n🔄 فحص جديد في {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                
        if self.demo_mode:
            recent_pastes = self.get_sample_pastes()
        else:
            # هنا يمكن إضافة الكود للحصول على اللصق الحقيقي
            # مثال: response = self.session.get(url, proxies=self.proxies, timeout=API_SETTINGS["timeout"])
            recent_pastes = []
        
        if not recent_pastes:
            print("ℹ️  لا توجد لصق جديدة للفحص")
        else:
            print(f"📄 تم العثور على {len(recent_pastes)} لصق للفحص")
        
        for paste_info in recent_pastes:
            paste_id = paste_info['id']
            
            if paste_id in self.processed_pastes:
                continue
            
            self.processed_pastes.add(paste_id)
            self.stats['total_pastes_checked'] += 1
            
            if self.demo_mode:
                content = self.get_sample_content(paste_id)
            else:
                content = ""
            
            if content:
                found_patterns = False
                for pattern_name, pattern_regex in self.patterns.items():
                    if pattern_regex.search(content):
                        found_patterns = True
                        break

                if found_patterns:
                    # Add task to the central queue
                    self.tasks_queue.put({'type': 'pastebin', 'id': paste_id, 'url': paste_info['url'], 'content': content})
                    self.stats['total_tasks_added'] += 1
                    print(f"➕ تم إضافة مهمة جديدة إلى قائمة الانتظار: {paste_id}")
                else:
                    print(f"   ℹ️  لا توجد أنماط في {paste_id}")
            
            if SECURITY_SETTINGS['respect_rate_limits']:
                time.sleep(SECURITY_SETTINGS['min_request_interval'])
        
        if self.stats['total_pastes_checked'] % 10 == 0 and self.stats['total_pastes_checked'] > 0:
            self.display_stats()
        
        print(f"\n⏳ انتظار {check_interval} ثانية قبل الفحص التالي...")
        self._stop_event.wait(check_interval)

    def start_harvesting(self):
        if self._harvesting_thread is None or not self._harvesting_thread.is_alive():
            self._stop_event.clear()
            self._harvesting_thread = threading.Thread(target=self._harvesting_loop)
            self._harvesting_thread.start()
            print(f"🔍 بدء مراقبة Pastebin المحسن")
            if self.demo_mode:
                print("🧪 الوضع: تجريبي (بيانات وهمية)")
            else:
                print(f"🔑 استخدام API Key: {self.api_key[:8] if self.api_key else 'غير محدد'}...")
            
            print("📋 الأنماط المراقبة:")
            for pattern_name, description in self.pattern_descriptions.items():
                print(f"   - {pattern_name}: {description}")
            print("-" * 60)

    def _harvesting_loop(self):
        try:
            while not self._stop_event.is_set():
                self._fetch_and_queue_items()
        except Exception as e:
            print(f"\n❌ خطأ غير متوقع في PastebinHarvester: {e}")

    def stop_harvesting(self):
        self._stop_event.set()
        if self._harvesting_thread and self._harvesting_thread.is_alive():
            self._harvesting_thread.join()
            print("\n🛑 تم إيقاف مراقبة Pastebin.")

    def display_stats(self):
        runtime = datetime.now() - self.stats['start_time']
        print(f"\n📊 إحصائيات المراقبة:")
        print(f"⏱️  مدة التشغيل: {runtime}")
        print(f"📄 إجمالي اللصق المفحوص: {self.stats['total_pastes_checked']}")
        print(f"➕ إجمالي المهام المضافة: {self.stats['total_tasks_added']}")


