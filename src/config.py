CONFIG = {
    "accounts": {
        "account2": {
            "username": "name",
            "password": "******",
            "profile": "../Profiles/acc2",
            "proxy": "ProxyName:ProxyPW@IP.IP.IP.IP:Port",
            "target_list": [
                    "https://de252.die-staemme.de/game.php?village=71XXXX",
            ],
            "Dorf": [
                "XXX","8XX","8271","11261","8174"
            ],
            "Deff_Dorf": [
                "8XXX","XXXXXX"
            ],
            "Off_Dorf": [
                "XXX","xx"
            ],
            ##Das kann ignoriert werden
            "Angreifen": [
                "XXXX",
            ]
        }
    },

    "settings": {
        "headless": True,
        "timeout": 30000,
        "base_url": "https://www.die-staemme.de/"
    }
}
