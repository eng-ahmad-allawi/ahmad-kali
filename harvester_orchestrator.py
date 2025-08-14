import threading
import time
from queue import Queue

from harvesters.pastebin_harvester import PastebinHarvester
from harvesters.github_harvester import GitHubHarvester
from analyzer_worker import AnalyzerWorker
from database_handler import create_tables # Ensure database tables are created

def main():
    print("🚀 بدء منسق الحصاد (Hydra Project)...")
    create_tables() # Ensure database tables are created

    # إنشاء قائمة انتظار مركزية للمهام
    tasks_queue = Queue()

    # تهيئة وحدات الحصاد
    # يمكنك تمرير مفاتيح API الحقيقية هنا إذا كانت متوفرة
    pastebin_harvester = PastebinHarvester(tasks_queue=tasks_queue, demo_mode=True)
    github_harvester = GitHubHarvester(tasks_queue=tasks_queue, github_token=None) # استبدل بـ GitHub Token حقيقي إذا كان متوفرًا

    # تهيئة عامل التحليل
    analyzer_worker = AnalyzerWorker(tasks_queue=tasks_queue)

    # بدء وحدات الحصاد في مؤشرات ترابط منفصلة
    harvester_threads = []
    harvester_threads.append(threading.Thread(target=pastebin_harvester.start_harvesting, daemon=True))
    harvester_threads.append(threading.Thread(target=github_harvester.start_harvesting, daemon=True))

    for thread in harvester_threads:
        thread.start()

    # بدء عامل التحليل في مؤشر ترابط منفصل
    analyzer_thread = threading.Thread(target=analyzer_worker.run, daemon=True)
    analyzer_thread.start()

    print("✅ جميع وحدات الحصاد وعامل التحليل قيد التشغيل.")
    print("اضغط Ctrl+C للإيقاف.")

    try:
        # حافظ على تشغيل مؤشر الترابط الرئيسي
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف المنسق بواسطة المستخدم.")
        # إرسال إشارة إيقاف إلى وحدات الحصاد (إذا كانت تحتوي على آليات إيقاف رشيق)
        pastebin_harvester.stop_harvesting()
        github_harvester.stop_harvesting()
        # قد تحتاج إلى آلية لإيقاف عامل التحليل أيضًا إذا كان لا يتوقف تلقائيًا
        print("تم إيقاف جميع المكونات.")

if __name__ == "__main__":
    main()


