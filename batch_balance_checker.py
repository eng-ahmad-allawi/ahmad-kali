#!/usr/bin/env python3
"""
فاحص أرصدة متعدد - للأغراض البحثية والتعليمية
سكربت لفحص أرصدة عناوين متعددة من ملف أو قائمة
"""

import sys
import time
from balance_checker import BalanceChecker

def read_addresses_from_file(filename):
    """
    قراءة العناوين من ملف
    
    Args:
        filename: اسم الملف
        
    Returns:
        قائمة بالعناوين
    """
    addresses = []
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            for line in file:
                address = line.strip()
                if address and not address.startswith('#'):  # تجاهل التعليقات
                    addresses.append(address)
        return addresses
    except FileNotFoundError:
        print(f"❌ لم يتم العثور على الملف: {filename}")
        return []
    except Exception as e:
        print(f"❌ خطأ في قراءة الملف: {e}")
        return []

def check_multiple_addresses(addresses, api_key=None, delay=2):
    """
    فحص عناوين متعددة
    
    Args:
        addresses: قائمة العناوين
        api_key: مفتاح API للـ Etherscan
        delay: التأخير بين الطلبات (ثواني)
    """
    checker = BalanceChecker()
    results = []
    
    print(f"🔍 بدء فحص {len(addresses)} عنوان...")
    print("=" * 60)
    
    for i, address in enumerate(addresses, 1):
        print(f"\n[{i}/{len(addresses)}] فحص العنوان: {address}")
        
        address_type, balance = checker.check_balance(address, api_key)
        
        if address_type and balance is not None:
            currency = 'BTC' if address_type == 'btc' else 'ETH'
            status = 'نشط' if balance > 0 else 'فارغ'
            
            result = {
                'address': address,
                'type': address_type,
                'balance': balance,
                'currency': currency,
                'status': status
            }
            results.append(result)
            
            print(f"✅ النتيجة: {balance:.8f} {currency} ({status})")
        else:
            print(f"❌ فشل في فحص العنوان")
            results.append({
                'address': address,
                'type': 'unknown',
                'balance': None,
                'currency': 'N/A',
                'status': 'خطأ'
            })
        
        # تأخير بين الطلبات لتجنب تجاوز حدود API
        if i < len(addresses):
            print(f"⏳ انتظار {delay} ثانية...")
            time.sleep(delay)
    
    return results

def display_summary(results):
    """
    عرض ملخص النتائج
    
    Args:
        results: قائمة النتائج
    """
    print("\n" + "=" * 60)
    print("📊 ملخص النتائج")
    print("=" * 60)
    
    # إحصائيات عامة
    total = len(results)
    successful = len([r for r in results if r['balance'] is not None])
    failed = total - successful
    
    # إحصائيات حسب النوع
    btc_addresses = [r for r in results if r['type'] == 'btc']
    eth_addresses = [r for r in results if r['type'] == 'eth']
    
    # إحصائيات النشاط
    active_addresses = [r for r in results if r['balance'] is not None and r['balance'] > 0]
    empty_addresses = [r for r in results if r['balance'] is not None and r['balance'] == 0]
    
    print(f"📈 إجمالي العناوين: {total}")
    print(f"✅ نجح الفحص: {successful}")
    print(f"❌ فشل الفحص: {failed}")
    print()
    
    print(f"🪙 عناوين Bitcoin: {len(btc_addresses)}")
    print(f"💎 عناوين Ethereum: {len(eth_addresses)}")
    print()
    
    print(f"🟢 عناوين نشطة (تحتوي على رصيد): {len(active_addresses)}")
    print(f"⚪ عناوين فارغة: {len(empty_addresses)}")
    print()
    
    # عرض العناوين النشطة
    if active_addresses:
        print("🔥 العناوين النشطة:")
        print("-" * 40)
        for result in active_addresses:
            print(f"  {result['address'][:20]}... : {result['balance']:.8f} {result['currency']}")
    
    # عرض إجمالي الأرصدة
    total_btc = sum(r['balance'] for r in btc_addresses if r['balance'] is not None)
    total_eth = sum(r['balance'] for r in eth_addresses if r['balance'] is not None)
    
    if total_btc > 0 or total_eth > 0:
        print("\n💰 إجمالي الأرصدة:")
        print("-" * 20)
        if total_btc > 0:
            print(f"  Bitcoin: {total_btc:.8f} BTC")
        if total_eth > 0:
            print(f"  Ethereum: {total_eth:.8f} ETH")

def save_results_to_file(results, filename):
    """
    حفظ النتائج في ملف
    
    Args:
        results: قائمة النتائج
        filename: اسم الملف
    """
    try:
        with open(filename, 'w', encoding='utf-8') as file:
            file.write("# نتائج فحص الأرصدة\n")
            file.write("# العنوان,النوع,الرصيد,العملة,الحالة\n")
            
            for result in results:
                balance_str = str(result['balance']) if result['balance'] is not None else 'N/A'
                file.write(f"{result['address']},{result['type']},{balance_str},{result['currency']},{result['status']}\n")
        
        print(f"💾 تم حفظ النتائج في: {filename}")
    except Exception as e:
        print(f"❌ خطأ في حفظ الملف: {e}")

def main():
    """
    الدالة الرئيسية
    """
    print("💰 فاحص أرصدة متعدد - للأغراض البحثية")
    print("=" * 50)
    
    if len(sys.argv) < 2:
        print("❌ يرجى تمرير ملف العناوين أو عناوين مفصولة بفواصل")
        print("\nالاستخدام:")
        print("  py batch_balance_checker.py <addresses_file>")
        print("  py batch_balance_checker.py <addresses_file> <etherscan_api_key>")
        print("  py batch_balance_checker.py \"address1,address2,address3\"")
        print("\nأمثلة:")
        print("  py batch_balance_checker.py addresses.txt")
        print("  py batch_balance_checker.py addresses.txt YOUR_API_KEY")
        print("  py batch_balance_checker.py \"1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa,0x742d35Cc6634C0532925a3b8D4C9db96590c4C5d\"")
        print("\nتنسيق ملف العناوين:")
        print("  - عنوان واحد في كل سطر")
        print("  - الأسطر التي تبدأ بـ # تُعتبر تعليقات")
        return
    
    input_param = sys.argv[1]
    api_key = sys.argv[2] if len(sys.argv) > 2 else None
    
    # تحديد ما إذا كان المدخل ملف أم قائمة عناوين
    if ',' in input_param:
        # قائمة عناوين مفصولة بفواصل
        addresses = [addr.strip() for addr in input_param.split(',')]
        print(f"📋 تم تحديد {len(addresses)} عنوان من القائمة")
    else:
        # ملف عناوين
        addresses = read_addresses_from_file(input_param)
        if not addresses:
            return
        print(f"📋 تم تحميل {len(addresses)} عنوان من الملف: {input_param}")
    
    if api_key:
        print(f"🔑 استخدام مفتاح API: {api_key[:8]}...")
    
    # فحص العناوين
    results = check_multiple_addresses(addresses, api_key, delay=3)
    
    # عرض الملخص
    display_summary(results)
    
    # حفظ النتائج
    output_file = f"balance_results_{int(time.time())}.csv"
    save_results_to_file(results, output_file)
    
    print("\n" + "=" * 60)
    print("✅ انتهى فحص جميع العناوين")

if __name__ == "__main__":
    main()
