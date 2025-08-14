import time
import re
from datetime import datetime
import requests
from database_handler import (
    create_tables,
    insert_paste,
    insert_detection
)
from config import (
    get_enabled_patterns,
    get_pattern_descriptions,
    API_SETTINGS
)

class AnalyzerWorker:
    def __init__(self, tasks_queue):
        self.tasks_queue = tasks_queue
        self.patterns = get_enabled_patterns()
        self.pattern_descriptions = get_pattern_descriptions()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': API_SETTINGS['user_agent']
        })

    def analyze_paste(self, paste_id, url, content):
        print(f"\n🔬 تحليل اللصق: {url}")
        found_patterns = {}
        
        for pattern_name, pattern_regex in self.patterns.items():
            matches = pattern_regex.findall(content)
            if matches:
                unique_matches = list(set(matches))
                found_patterns[pattern_name] = unique_matches

        # حفظ اللصق في جدول pastes
        paste_data = {
            'paste_id': paste_id,
            'url': url,
            'timestamp': int(time.time()),
            'size': len(content.encode('utf-8')),
            'title': 'N/A', # Title is not available from enhanced_monitor
            'content': content
        }
        insert_paste(paste_data)

        # حفظ الاكتشافات في جدول detections
        if found_patterns:
            for pattern_name, matches in found_patterns.items():
                for match in matches:
                    detection_data = {
                        'paste_id': paste_id,
                        'pattern_name': pattern_name,
                        'detected_value': match,
                        'timestamp': int(time.time())
                    }
                    insert_detection(detection_data)
            print(f"✅ تم حفظ {len(found_patterns)} أنماط مكتشفة لـ {paste_id}")
        else:
            print(f"ℹ️  لم يتم العثور على أنماط في {paste_id}")

    def run(self):
        print("🚀 بدء عامل التحليل...")
        create_tables() # Ensure tables exist
        try:
            while True:
                # Get task from the queue instead of database
                task_item = self.tasks_queue.get()
                if task_item:
                    task_type = task_item.get('type', 'unknown')
                    task_id = task_item.get('id')
                    url = task_item.get('url')
                    content = task_item.get('content')

                    print(f"\n⚙️  معالجة المهمة من {task_type}: {task_id} - {url}")
                    self.analyze_paste(task_id, url, content)
                    self.tasks_queue.task_done()
                    print(f"✅ تم إكمال المهمة: {task_id}")
                else:
                    # This else block might not be reached often if get() blocks
                    print("⏳ لا توجد مهام معلقة. انتظار...")
                time.sleep(1) # Small sleep to prevent busy-waiting if queue is empty
        except KeyboardInterrupt:
            print("\n🛑 تم إيقاف عامل التحليل بواسطة المستخدم")
        except Exception as e:
            print(f"\n❌ خطأ غير متوقع في عامل التحليل: {e}")

# Removed direct execution as this will be managed by the orchestrator


