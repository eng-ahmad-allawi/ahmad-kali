import time
import requests
from database_handler import (
    create_tables,
    get_pending_task,
    update_task_status,
    insert_harvested_item,
    insert_detection
)
from config import (
    get_enabled_patterns,
    # Assuming you have alerting config in config.py
    # ENABLE_ALERTS,
    # TELEGRAM_BOT_TOKEN,
    # TELEGRAM_CHAT_ID
)

# --- Alerting Function (basic example) ---
# In a real scenario, this would be more robust.
def send_telegram_alert(message):
    # This is a placeholder. You would need to add the actual Telegram API call here.
    # For now, it will just print to the console.
    print("\n" + "="*50)
    print("🚨 CRITICAL ALERT TO BE SENT VIA TELEGRAM 🚨")
    print(message)
    print("="*50 + "\n")
    # token = TELEGRAM_BOT_TOKEN
    # chat_id = TELEGRAM_CHAT_ID
    # url = f"https://api.telegram.org/bot{token}/sendMessage"
    # params = {'chat_id': chat_id, 'text': message, 'parse_mode': 'Markdown'}
    # try:
    #     requests.post(url, params=params)
    # except Exception as e:
    #     print(f"Failed to send Telegram alert: {e}")


class AnalyzerWorker:
    def __init__(self):
        self.patterns = get_enabled_patterns()
        self.session = requests.Session()
        # You can add User-Agent and other headers if needed

    def analyze_item(self, item_id, url, content, source):
        print(f"\n🔬 Analyzing Item: {url} (Source: {source})")
        found_any_pattern = False

        for pattern_name, pattern_regex in self.patterns.items():
            try:
                matches = pattern_regex.findall(content)
                if not matches:
                    continue

                unique_matches = list(set(matches))
                found_any_pattern = True
                print(f"  🔥 Found {len(unique_matches)} match(es) for pattern: {pattern_name}")

                for match in unique_matches:
                    # --- Threat Classification Logic ---
                    threat_level = 3 # Default: Informational
                    if "Private Key" in pattern_name or "Mnemonic" in pattern_name:
                        threat_level = 1 # Critical
                    elif "API Key" in pattern_name:
                        threat_level = 2 # Sensitive
                    
                    detection_data = {
                        'item_id': item_id,
                        'pattern_name': pattern_name,
                        'detected_value': match,
                        'threat_level': threat_level,
                        'timestamp': int(time.time())
                    }
                    insert_detection(detection_data)

                    # --- Alerting Logic ---
                    if threat_level == 1:
                        alert_message = (
                            f"*CRITICAL THREAT DETECTED*\n\n"
                            f"*Threat Level:* 1 (CRITICAL)\n"
                            f"*Pattern:* {pattern_name}\n"
                            f"*Source:* {url}"
                        )
                        # if ENABLE_ALERTS:
                        #     send_telegram_alert(alert_message)
                        send_telegram_alert(alert_message) # For now, we print it

            except Exception as e:
                print(f"  ❌ Error analyzing pattern {pattern_name}: {e}")

        # Insert the main item only if patterns were found, to save space
        if found_any_pattern:
            item_data = {
                'item_id': item_id,
                'source': source,
                'url': url,
                'timestamp': int(time.time()),
                'size': len(content.encode('utf-8')),
                'title': 'N/A', # Title might not be available
                'content': content # Storing content for later analysis
            }
            insert_harvested_item(item_data)
            print(f"  ✅ Item {item_id} and its detections were archived.")
        else:
            print(f"  ℹ️ No patterns found in {item_id}. Item not archived.")


    def run(self):
        print("🚀 Starting Analyzer Worker...")
        create_tables() # Ensure tables exist
        try:
            while True:
                task = get_pending_task()
                if task:
                    # Assuming task format: (id, item_id, url, content, status, created_at, processed_at)
                    task_id, item_id, url, content, status, _, _ = task
                    # We need to know the source. This is a flaw in the current task queue.
                    # We'll assume the source from the URL for now.
                    source = "GitHub" if "github.com" in url else "Pastebin"

                    print(f"\n⚙️ Processing Task ID: {task_id} for Item: {item_id}")
                    self.analyze_item(item_id, url, content, source)
                    update_task_status(task_id, 'completed')
                    print(f"  ✅ Task {task_id} completed.")
                else:
                    print("⏳ No pending tasks. Waiting...")
                    time.sleep(5) # Check for new tasks every 5 seconds
        except KeyboardInterrupt:
            print("\n🛑 Analyzer Worker stopped by user.")
        except Exception as e:
            print(f"\n❌ Unexpected error in Analyzer Worker: {e}")
            # Consider adding a longer sleep here to prevent rapid failure loops
            time.sleep(30)

if __name__ == '__main__':
    worker = AnalyzerWorker()
    worker.run()

