import random
import os

PROXIES_FILE = 'proxies.txt'

def load_proxies():
    proxies = []
    if os.path.exists(PROXIES_FILE):
        with open(PROXIES_FILE, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    proxies.append(line)
    return proxies

def get_proxy():
    proxies = load_proxies()
    if not proxies:
        return None
    
    proxy = random.choice(proxies)
    # Assuming proxies are in format like 'http://user:pass@host:port' or 'host:port'
    # requests library expects {'http': 'http://host:port', 'https': 'https://host:port'}
    if '://' not in proxy:
        proxy = 'http://' + proxy # Default to http if no scheme is provided

    return {
        'http': proxy,
        'https': proxy
    }

if __name__ == '__main__':
    # Create a dummy proxies.txt for testing
    with open(PROXIES_FILE, 'w') as f:
        f.write('http://user1:pass1@192.168.1.1:8080\n')
        f.write('socks5://user2:pass2@192.168.1.2:9050\n')
        f.write('192.168.1.3:3128\n')

    print("Generated a dummy proxies.txt for testing.")
    print("Testing get_proxy():")
    for _ in range(5):
        print(get_proxy())


