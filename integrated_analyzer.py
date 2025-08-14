#!/usr/bin/env python3
"""
محلل متكامل - للأغراض البحثية والتعليمية
سكربت يدمج مراقبة Pastebin مع فحص الأرصدة لتحليل شامل
"""

import time
import re
from datetime import datetime
from balance_checker import BalanceChecker
from config import get_enabled_patterns

class IntegratedAnalyzer:
    def __init__(self, etherscan_api_key=None):
        """
        تهيئة المحلل المتكامل
        
        Args:
            etherscan_api_key: مفتاح API للـ Etherscan (اختياري)
        """
        self.etherscan_api_key = etherscan_api_key
        self.balance_checker = BalanceChecker()
        self.patterns = get_enabled_patterns()
        
        # إحصائيات
        self.stats = {
            'total_pastes_analyzed': 0,
            'total_addresses_found': 0,
            'total_addresses_checked': 0,
            'active_addresses': 0,
            'empty_addresses': 0,
            'failed_checks': 0,
            'btc_addresses': 0,
            'eth_addresses': 0,
            'total_btc_balance': 0.0,
            'total_eth_balance': 0.0,
            'start_time': datetime.now()
        }
        
        # قائمة العناوين المكتشفة
        self.discovered_addresses = []
        self.balance_results = []
    
    def analyze_paste_content(self, paste_content, paste_url=""):
        """
        تحليل محتوى لصق واستخراج العناوين
        
        Args:
            paste_content: محتوى اللصق
            paste_url: رابط اللصق (اختياري)
            
        Returns:
            dict: نتائج التحليل
        """
        self.stats['total_pastes_analyzed'] += 1
        found_addresses = []
        
        # البحث عن الأنماط
        for pattern_name, pattern_regex in self.patterns.items():
            matches = pattern_regex.findall(paste_content)
            if matches:
                unique_matches = list(set(matches))
                for address in unique_matches:
                    found_addresses.append({
                        'address': address,
                        'type': pattern_name,
                        'source_url': paste_url,
                        'discovered_at': datetime.now().isoformat()
                    })
        
        self.stats['total_addresses_found'] += len(found_addresses)
        self.discovered_addresses.extend(found_addresses)
        
        return {
            'addresses_found': len(found_addresses),
            'addresses': found_addresses
        }
    
    def check_address_balance(self, address_info):
        """
        فحص رصيد عنوان مكتشف
        
        Args:
            address_info: معلومات العنوان
            
        Returns:
            dict: نتائج فحص الرصيد
        """
        address = address_info['address']
        self.stats['total_addresses_checked'] += 1
        
        print(f"🔍 فحص رصيد: {address}")
        
        # تحديد نوع العنوان وفحص الرصيد
        address_type, balance = self.balance_checker.check_balance(address, self.etherscan_api_key)
        
        result = {
            'address': address,
            'original_type': address_info['type'],
            'detected_type': address_type,
            'balance': balance,
            'source_url': address_info.get('source_url', ''),
            'discovered_at': address_info.get('discovered_at', ''),
            'checked_at': datetime.now().isoformat(),
            'status': 'unknown'
        }
        
        if address_type and balance is not None:
            # تحديث الإحصائيات
            if address_type == 'btc':
                self.stats['btc_addresses'] += 1
                self.stats['total_btc_balance'] += balance
            elif address_type == 'eth':
                self.stats['eth_addresses'] += 1
                self.stats['total_eth_balance'] += balance
            
            if balance > 0:
                result['status'] = 'active'
                self.stats['active_addresses'] += 1
                print(f"✅ نشط: {balance:.8f} {'BTC' if address_type == 'btc' else 'ETH'}")
            else:
                result['status'] = 'empty'
                self.stats['empty_addresses'] += 1
                print(f"⚪ فارغ: 0 {'BTC' if address_type == 'btc' else 'ETH'}")
        else:
            result['status'] = 'failed'
            self.stats['failed_checks'] += 1
            print(f"❌ فشل في الفحص")
        
        self.balance_results.append(result)
        return result
    
    def analyze_sample_data(self):
        """
        تحليل بيانات تجريبية للاختبار
        """
        print("🧪 تشغيل التحليل المتكامل على بيانات تجريبية")
        print("=" * 60)
        
        # بيانات تجريبية تحاكي محتوى Pastebin
        sample_pastes = [
            {
                'url': 'https://pastebin.com/demo1',
                'content': """
Configuration backup:
bitcoin_wallet=1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa
ethereum_address=0x742d35Cc6634C0532925a3b8D4C9db96590c4C5d
backup_date=2024-01-15
                """
            },
            {
                'url': 'https://pastebin.com/demo2',
                'content': """
Wallet addresses:
BTC: 1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2
ETH: 0x8ba1f109551bD432803012645Hac136c22C501e
Random text without addresses.
                """
            },
            {
                'url': 'https://pastebin.com/demo3',
                'content': """
Just some normal text here.
No cryptocurrency addresses.
Some numbers: 12345, 67890
                """
            }
        ]
        
        # تحليل كل لصق
        for i, paste in enumerate(sample_pastes, 1):
            print(f"\n📄 تحليل اللصق {i}: {paste['url']}")
            
            # استخراج العناوين
            analysis = self.analyze_paste_content(paste['content'], paste['url'])
            
            if analysis['addresses_found'] > 0:
                print(f"🎯 تم العثور على {analysis['addresses_found']} عنوان")
                
                # فحص رصيد كل عنوان
                for address_info in analysis['addresses']:
                    self.check_address_balance(address_info)
                    time.sleep(2)  # تأخير بين الفحوصات
            else:
                print("ℹ️  لا توجد عناوين في هذا اللصق")
    
    def display_comprehensive_report(self):
        """
        عرض تقرير شامل للنتائج
        """
        runtime = datetime.now() - self.stats['start_time']
        
        print("\n" + "=" * 60)
        print("📊 التقرير الشامل للتحليل المتكامل")
        print("=" * 60)
        
        # إحصائيات عامة
        print(f"⏱️  مدة التشغيل: {runtime}")
        print(f"📄 إجمالي اللصق المحلل: {self.stats['total_pastes_analyzed']}")
        print(f"🔍 إجمالي العناوين المكتشفة: {self.stats['total_addresses_found']}")
        print(f"💰 إجمالي العناوين المفحوصة: {self.stats['total_addresses_checked']}")
        print()
        
        # إحصائيات حسب النوع
        print(f"🪙 عناوين Bitcoin: {self.stats['btc_addresses']}")
        print(f"💎 عناوين Ethereum: {self.stats['eth_addresses']}")
        print()
        
        # إحصائيات النشاط
        print(f"🟢 عناوين نشطة: {self.stats['active_addresses']}")
        print(f"⚪ عناوين فارغة: {self.stats['empty_addresses']}")
        print(f"❌ فحوصات فاشلة: {self.stats['failed_checks']}")
        print()
        
        # إجمالي الأرصدة
        if self.stats['total_btc_balance'] > 0 or self.stats['total_eth_balance'] > 0:
            print("💰 إجمالي الأرصدة المكتشفة:")
            if self.stats['total_btc_balance'] > 0:
                print(f"   Bitcoin: {self.stats['total_btc_balance']:.8f} BTC")
            if self.stats['total_eth_balance'] > 0:
                print(f"   Ethereum: {self.stats['total_eth_balance']:.8f} ETH")
            print()
        
        # العناوين النشطة
        active_results = [r for r in self.balance_results if r['status'] == 'active']
        if active_results:
            print("🔥 العناوين النشطة المكتشفة:")
            print("-" * 40)
            for result in active_results:
                currency = 'BTC' if result['detected_type'] == 'btc' else 'ETH'
                print(f"  {result['address'][:20]}... : {result['balance']:.8f} {currency}")
                print(f"    المصدر: {result['source_url']}")
        
        print("\n" + "=" * 60)
    
    def save_results(self, filename=None):
        """
        حفظ النتائج في ملف
        
        Args:
            filename: اسم الملف (اختياري)
        """
        if filename is None:
            filename = f"integrated_analysis_{int(time.time())}.csv"
        
        try:
            with open(filename, 'w', encoding='utf-8') as file:
                file.write("# نتائج التحليل المتكامل\n")
                file.write("العنوان,النوع_المكتشف,النوع_الفعلي,الرصيد,الحالة,المصدر,تاريخ_الاكتشاف,تاريخ_الفحص\n")
                
                for result in self.balance_results:
                    balance_str = str(result['balance']) if result['balance'] is not None else 'N/A'
                    file.write(f"{result['address']},{result['original_type']},{result['detected_type']},{balance_str},{result['status']},{result['source_url']},{result['discovered_at']},{result['checked_at']}\n")
            
            print(f"💾 تم حفظ النتائج في: {filename}")
        except Exception as e:
            print(f"❌ خطأ في حفظ الملف: {e}")

def main():
    """
    الدالة الرئيسية
    """
    print("🔬 المحلل المتكامل - مراقبة Pastebin + فحص الأرصدة")
    print("=" * 60)
    print("ℹ️  هذا إصدار تجريبي يستخدم بيانات وهمية")
    print("ℹ️  للاستخدام الحقيقي، ادمج مع مراقب Pastebin الفعلي")
    print("=" * 60)
    
    # إنشاء المحلل
    analyzer = IntegratedAnalyzer()
    
    # تشغيل التحليل التجريبي
    analyzer.analyze_sample_data()
    
    # عرض التقرير
    analyzer.display_comprehensive_report()
    
    # حفظ النتائج
    analyzer.save_results()

if __name__ == "__main__":
    main()
