#!/usr/bin/env python3
"""
فاحص أرصدة العناوين - للأغراض البحثية والتعليمية
سكربت للتحقق من أرصدة عناوين Bitcoin و Ethereum
"""

import sys
import requests
import re
import time
from typing import Optional, Tuple
from proxy_handler import get_proxy

class BalanceChecker:
    def __init__(self):
        """
        تهيئة فاحص الأرصدة
        """
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'BalanceChecker/1.0 (Research Purpose)'
        })
        self.proxies = get_proxy()
        
        # أنماط التحقق من صحة العناوين
        self.btc_pattern = re.compile(r'^[13][a-km-zA-HJ-NP-Z1-9]{25,34}$')
        self.eth_pattern = re.compile(r'^0x[a-fA-F0-9]{40}$')
        
        # إعدادات API
        self.timeout = 10
        self.retry_attempts = 3
        self.retry_delay = 2
    
    def is_valid_btc_address(self, address: str) -> bool:
        """
        التحقق من صحة عنوان Bitcoin
        
        Args:
            address: عنوان Bitcoin
            
        Returns:
            True إذا كان العنوان صحيحاً
        """
        return bool(self.btc_pattern.match(address))
    
    def is_valid_eth_address(self, address: str) -> bool:
        """
        التحقق من صحة عنوان Ethereum
        
        Args:
            address: عنوان Ethereum
            
        Returns:
            True إذا كان العنوان صحيحاً
        """
        return bool(self.eth_pattern.match(address))
    
    def detect_address_type(self, address: str) -> Optional[str]:
        """
        تحديد نوع العنوان
        
        Args:
            address: العنوان المراد فحصه
            
        Returns:
            'btc' أو 'eth' أو None
        """
        if self.is_valid_btc_address(address):
            return 'btc'
        elif self.is_valid_eth_address(address):
            return 'eth'
        else:
            return None
    
    def get_btc_balance_blockchair(self, address: str) -> Optional[float]:
        """
        الحصول على رصيد Bitcoin باستخدام Blockchair API
        
        Args:
            address: عنوان Bitcoin
            
        Returns:
            الرصيد بالـ BTC أو None في حالة الخطأ
        """
        try:
            url = f"https://api.blockchair.com/bitcoin/dashboards/address/{address}"
            
            for attempt in range(self.retry_attempts):
                try:
                    response = self.session.get(url, timeout=self.timeout, proxies=self.proxies)
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        if 'data' in data and address in data['data']:
                            balance_satoshi = data['data'][address]['address']['balance']
                            # تحويل من Satoshi إلى BTC
                            balance_btc = balance_satoshi / 100000000
                            return balance_btc
                        else:
                            print(f"⚠️  لم يتم العثور على بيانات للعنوان: {address}")
                            return 0.0
                    
                    elif response.status_code == 429:
                        print(f"⚠️  تم تجاوز حد الطلبات، محاولة {attempt + 1}/{self.retry_attempts}")
                        time.sleep(self.retry_delay * (attempt + 1))
                        continue
                    
                    else:
                        print(f"❌ خطأ HTTP: {response.status_code}")
                        return None
                        
                except requests.exceptions.RequestException as e:
                    print(f"❌ خطأ في الشبكة (محاولة {attempt + 1}): {e}")
                    if attempt < self.retry_attempts - 1:
                        time.sleep(self.retry_delay)
                        continue
                    return None
            
            return None
            
        except Exception as e:
            print(f"❌ خطأ غير متوقع في فحص Bitcoin: {e}")
            return None
    
    def get_btc_balance_blockchain_info(self, address: str) -> Optional[float]:
        """
        الحصول على رصيد Bitcoin باستخدام Blockchain.info API (بديل)
        
        Args:
            address: عنوان Bitcoin
            
        Returns:
            الرصيد بالـ BTC أو None في حالة الخطأ
        """
        try:
            url = f"https://blockchain.info/q/addressbalance/{address}"
            
            for attempt in range(self.retry_attempts):
                try:
                    response = self.session.get(url, timeout=self.timeout, proxies=self.proxies)
                    
                    if response.status_code == 200:
                        balance_satoshi = int(response.text.strip())
                        # تحويل من Satoshi إلى BTC
                        balance_btc = balance_satoshi / 100000000
                        return balance_btc
                    
                    elif response.status_code == 429:
                        print(f"⚠️  تم تجاوز حد الطلبات، محاولة {attempt + 1}/{self.retry_attempts}")
                        time.sleep(self.retry_delay * (attempt + 1))
                        continue
                    
                    else:
                        print(f"❌ خطأ HTTP: {response.status_code}")
                        return None
                        
                except requests.exceptions.RequestException as e:
                    print(f"❌ خطأ في الشبكة (محاولة {attempt + 1}): {e}")
                    if attempt < self.retry_attempts - 1:
                        time.sleep(self.retry_delay)
                        continue
                    return None
            
            return None
            
        except Exception as e:
            print(f"❌ خطأ غير متوقع في فحص Bitcoin: {e}")
            return None
    
    def get_eth_balance_etherscan(self, address: str, api_key: str = None) -> Optional[float]:
        """
        الحصول على رصيد Ethereum باستخدام Etherscan API

        Args:
            address: عنوان Ethereum
            api_key: مفتاح API (اختياري، لكن مُوصى به)

        Returns:
            الرصيد بالـ ETH أو None في حالة الخطأ
        """
        try:
            url = "https://api.etherscan.io/api"
            params = {
                'module': 'account',
                'action': 'balance',
                'address': address,
                'tag': 'latest'
            }

            # إضافة مفتاح API إذا كان متوفراً
            if api_key:
                params['apikey'] = api_key

            for attempt in range(self.retry_attempts):
                try:
                    response = self.session.get(url, params=params, timeout=self.timeout)

                    if response.status_code == 200:
                        data = response.json()

                        if data['status'] == '1':
                            balance_wei = int(data['result'])
                            # تحويل من Wei إلى ETH
                            balance_eth = balance_wei / 1000000000000000000
                            return balance_eth
                        else:
                            error_msg = data.get('message', 'خطأ غير معروف')
                            if 'api key' in error_msg.lower() or 'invalid' in error_msg.lower():
                                print(f"⚠️  يتطلب مفتاح API صالح: {error_msg}")
                            else:
                                print(f"❌ خطأ من API: {error_msg}")
                            return None

                    elif response.status_code == 429:
                        print(f"⚠️  تم تجاوز حد الطلبات، محاولة {attempt + 1}/{self.retry_attempts}")
                        time.sleep(self.retry_delay * (attempt + 1))
                        continue

                    else:
                        print(f"❌ خطأ HTTP: {response.status_code}")
                        return None

                except requests.exceptions.RequestException as e:
                    print(f"❌ خطأ في الشبكة (محاولة {attempt + 1}): {e}")
                    if attempt < self.retry_attempts - 1:
                        time.sleep(self.retry_delay)
                        continue
                    return None

            return None

        except Exception as e:
            print(f"❌ خطأ غير متوقع في فحص Ethereum: {e}")
            return None

    def get_eth_balance_blockchair(self, address: str) -> Optional[float]:
        """
        الحصول على رصيد Ethereum باستخدام Blockchair API (بديل)

        Args:
            address: عنوان Ethereum

        Returns:
            الرصيد بالـ ETH أو None في حالة الخطأ
        """
        try:
            url = f"https://api.blockchair.com/ethereum/dashboards/address/{address}"

            for attempt in range(self.retry_attempts):
                try:
                    response = self.session.get(url, timeout=self.timeout, proxies=self.proxies)

                    if response.status_code == 200:
                        data = response.json()

                        if 'data' in data and address in data['data']:
                            balance_wei = data['data'][address]['address']['balance']
                            # تحويل من Wei إلى ETH
                            balance_eth = int(balance_wei) / 1000000000000000000
                            return balance_eth
                        else:
                            print(f"⚠️  لم يتم العثور على بيانات للعنوان: {address}")
                            return 0.0

                    elif response.status_code == 429:
                        print(f"⚠️  تم تجاوز حد الطلبات، محاولة {attempt + 1}/{self.retry_attempts}")
                        time.sleep(self.retry_delay * (attempt + 1))
                        continue

                    else:
                        print(f"❌ خطأ HTTP: {response.status_code}")
                        return None

                except requests.exceptions.RequestException as e:
                    print(f"❌ خطأ في الشبكة (محاولة {attempt + 1}): {e}")
                    if attempt < self.retry_attempts - 1:
                        time.sleep(self.retry_delay)
                        continue
                    return None

            return None

        except Exception as e:
            print(f"❌ خطأ غير متوقع في فحص Ethereum: {e}")
            return None
    
    def check_balance(self, address: str, api_key: str = None) -> Tuple[Optional[str], Optional[float]]:
        """
        فحص رصيد العنوان (يحدد النوع تلقائياً)
        
        Args:
            address: العنوان المراد فحصه
            api_key: مفتاح API للـ Etherscan (اختياري)
            
        Returns:
            tuple: (نوع العنوان, الرصيد)
        """
        address_type = self.detect_address_type(address)
        
        if address_type == 'btc':
            print(f"🔍 فحص رصيد Bitcoin للعنوان: {address}")
            
            # محاولة Blockchair أولاً
            balance = self.get_btc_balance_blockchair(address)
            
            # إذا فشل، جرب Blockchain.info
            if balance is None:
                print("🔄 محاولة API بديل...")
                balance = self.get_btc_balance_blockchain_info(address)
            
            return ('btc', balance)
        
        elif address_type == 'eth':
            print(f"🔍 فحص رصيد Ethereum للعنوان: {address}")

            # محاولة Etherscan أولاً (إذا كان لديك API key)
            if api_key:
                balance = self.get_eth_balance_etherscan(address, api_key)
            else:
                # محاولة Blockchair إذا لم يكن لديك API key
                print("ℹ️  لا يوجد مفتاح API، استخدام Blockchair...")
                balance = self.get_eth_balance_blockchair(address)

                # إذا فشل، جرب Etherscan بدون مفتاح
                if balance is None:
                    print("🔄 محاولة Etherscan بدون مفتاح API...")
                    balance = self.get_eth_balance_etherscan(address, None)

            return ('eth', balance)
        
        else:
            print(f"❌ عنوان غير صحيح أو غير مدعوم: {address}")
            return (None, None)

def main():
    """
    الدالة الرئيسية
    """
    print("💰 فاحص أرصدة العناوين - للأغراض البحثية")
    print("=" * 50)

    # التحقق من وجود معاملات سطر الأوامر
    if len(sys.argv) < 2:
        print("❌ يرجى تمرير عنوان للفحص")
        print("\nالاستخدام:")
        print("  py balance_checker.py <address>")
        print("  py balance_checker.py <address> <etherscan_api_key>")
        print("\nأمثلة:")
        print("  py balance_checker.py 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa")
        print("  py balance_checker.py 0x742d35Cc6634C0532925a3b8D4C9db96590c4C5d")
        print("  py balance_checker.py 0x742d35Cc6634C0532925a3b8D4C9db96590c4C5d YOUR_API_KEY")
        print("\nملاحظات:")
        print("  - Bitcoin: يعمل بدون مفتاح API")
        print("  - Ethereum: يُنصح بمفتاح API من etherscan.io")
        print("  - للحصول على مفتاح API مجاني: https://etherscan.io/apis")
        return
    
    address = sys.argv[1].strip()
    api_key = sys.argv[2].strip() if len(sys.argv) > 2 else None
    
    if api_key:
        print(f"🔑 استخدام مفتاح API: {api_key[:8]}...")
    
    # إنشاء فاحص الأرصدة
    checker = BalanceChecker()
    
    # فحص الرصيد
    address_type, balance = checker.check_balance(address, api_key)
    
    # عرض النتيجة
    print("\n" + "=" * 50)
    if address_type and balance is not None:
        if address_type == 'btc':
            print(f"💰 رصيد البيتكوين: {balance:.8f} BTC")
            if balance > 0:
                print(f"📊 الحالة: نشط (يحتوي على رصيد)")
            else:
                print(f"📊 الحالة: فارغ (لا يحتوي على رصيد)")
        
        elif address_type == 'eth':
            print(f"💰 رصيد الإيثريوم: {balance:.8f} ETH")
            if balance > 0:
                print(f"📊 الحالة: نشط (يحتوي على رصيد)")
            else:
                print(f"📊 الحالة: فارغ (لا يحتوي على رصيد)")
    else:
        print("❌ فشل في الحصول على الرصيد")
    
    print("=" * 50)

if __name__ == "__main__":
    main()
