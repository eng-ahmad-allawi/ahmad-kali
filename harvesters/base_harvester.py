from abc import ABC, abstractmethod

class BaseHarvester(ABC):
    def __init__(self, tasks_queue):
        self.tasks_queue = tasks_queue

    @abstractmethod
    def start_harvesting(self):
        """
        تبدأ عملية جمع البيانات.
        يجب أن يتم تنفيذ هذه الدالة في مؤشر ترابط منفصل.
        """
        pass

    @abstractmethod
    def stop_harvesting(self):
        """
        توقف عملية جمع البيانات بشكل رشيق.
        """
        pass

    @abstractmethod
    def _fetch_and_queue_items(self):
        """
        دالة داخلية لجلب العناصر من المصدر وإضافتها إلى قائمة الانتظار.
        """
        pass


