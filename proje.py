import json, os
from datetime import datetime

DOSYA = "hesaplar.json"
YETKİ = {
    "user": {"bakiye": True, "para_yatir": True, "para_cek": True, "gecmis": True, "sifre": True, "goruntule": False, "sil": False},
    "admin": {"bakiye": True, "para_yatir": True, "para_cek": True, "gecmis": True, "sifre": True, "goruntule": True, "sil": True}
}


class Bank:
    def __init__(self):
        self.user = None
        self.role = None
        self.data = self._load()
    
    def _check(self, action):
        return YETKİ.get(self.role, {}).get(action, False) if self.role else False
    
    def _load(self):
        if os.path.exists(DOSYA):
            try:
                with open(DOSYA, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save(self):
        with open(DOSYA, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def _log(self, msg, amount, balance):
        self.data[self.user]["log"].append({
            "t": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "msg": msg, "amount": amount, "balance": balance
        })
    
    def new_account(self):
        print("\n" + "="*40)
        print("HESAP OLUŞTUR")
        print("="*40)
        username = input("Kullanıcı adı: ").strip()
        if username in self.data or len(username) < 3:
            print("❌ Hata!")
            return
        password = input("Şifre: ").strip()
        if len(password) < 4:
            print("❌ Şifre en az 4 karakter!")
            return
        print("1. Kullanıcı\n2. Yönetici")
        role = "admin" if input("Seçin (1-2): ").strip() == "2" else "user"
        self.data[username] = {
            "pass": password, "role": role, "balance": 0.0,
            "log": [{"t": datetime.now().strftime("%d/%m/%Y %H:%M:%S"), "msg": "Hesap oluşturuldu", "amount": 0, "balance": 0}]
        }
        self._save()
        print(f"✅ Hesap oluşturuldu! ({role.upper()})")
    
    def login(self):
        print("\n" + "="*40)
        print("GİRİŞ YAP")
        print("="*40)
        username = input("Kullanıcı adı: ").strip()
        if username not in self.data:
            print("❌ Kullanıcı yok!")
            return
        password = input("Şifre: ").strip()
        if self.data[username]["pass"] != password:
            print("❌ Şifre yanlış!")
            return
        self.user = username
        self.role = self.data[username]["role"]
        print(f"✅ Hoşgeldiniz, {username}!")
        return True
    
    def balance(self):
        if not self._check("bakiye"):
            print("❌ Yetkisiz!")
            return
        print(f"\n💰 Bakiye: ₺{self.data[self.user]['balance']:,.2f}")
    
    def deposit(self):
        if not self._check("para_yatir"):
            print("❌ Yetkisiz!")
            return
        try:
            amount = float(input("\n₺ Tutar: "))
            if amount <= 0:
                print("❌ Hata!")
                return
            self.data[self.user]["balance"] += amount
            self._log("Para yatır", amount, self.data[self.user]["balance"])
            self._save()
            print(f"✅ {amount:,.2f} yatırıldı!")
        except:
            print("❌ Hata!")
    
    def withdraw(self):
        if not self._check("para_cek"):
            print("❌ Yetkisiz!")
            return
        try:
            amount = float(input("\n₺ Tutar: "))
            if amount <= 0 or amount > self.data[self.user]["balance"]:
                print("❌ Hata!")
                return
            self.data[self.user]["balance"] -= amount
            self._log("Para çek", -amount, self.data[self.user]["balance"])
            self._save()
            print(f"✅ {amount:,.2f} çekildi!")
        except:
            print("❌ Hata!")
    
    def history(self):
        if not self._check("gecmis"):
            print("❌ Yetkisiz!")
            return
        print("\n" + "="*60)
        print("İŞLEM GEÇMİŞİ")
        print("="*60)
        for log in self.data[self.user]["log"]:
            print(f"{log['t']} | {log['msg']:<15} | ₺{log['amount']:>10,.2f} | ₺{log['balance']:>10,.2f}")
        print("="*60)
    
    def change_pass(self):
        if not self._check("sifre"):
            print("❌ Yetkisiz!")
            return
        old = input("\nEski şifre: ").strip()
        if self.data[self.user]["pass"] != old:
            print("❌ Yanlış!")
            return
        new = input("Yeni şifre: ").strip()
        if len(new) < 4:
            print("❌ 4+ karakter!")
            return
        self.data[self.user]["pass"] = new
        self._save()
        print("✅ Şifre değişti!")
    
    def view_all(self):
        if not self._check("goruntule"):
            print("❌ Yetkisiz!")
            return
        print("\n" + "="*50)
        print("TÜM HESAPLAR")
        print("="*50)
        for u, d in self.data.items():
            print(f"{u:<15} {d['role'].upper():<8} ₺{d['balance']:>10,.2f}")
        print("="*50)
    
    def delete(self):
        if not self._check("sil"):
            print("❌ Yetkisiz!")
            return
        target = input("\nSilinecek kullanıcı: ").strip()
        if target not in self.data or target == self.user:
            print("❌ Hata!")
            return
        if input(f"'{target}' silinsin mi? (e/h): ").lower() == "e":
            del self.data[target]
            self._save()
            print("✅ Silindi!")
        else:
            print("❌ İptal!")
    
    def menu(self):
        while True:
            print("\n" + "="*40)
            print("ANA MENU")
            print("="*40)
            print("1. Bakiye\n2. Para Yatır\n3. Para Çek\n4. Geçmiş\n5. Şifre Değiştir")
            if self.role == "admin":
                print("6. Tüm Hesaplar\n7. Hesap Sil\n8. Çıkış")
                c = input("Seçin (1-8): ").strip()
            else:
                print("6. Çıkış")
                c = input("Seçin (1-6): ").strip()
            
            if c == "1": self.balance()
            elif c == "2": self.deposit()
            elif c == "3": self.withdraw()
            elif c == "4": self.history()
            elif c == "5": self.change_pass()
            elif self.role == "admin" and c == "6": self.view_all()
            elif self.role == "admin" and c == "7": self.delete()
            elif (self.role == "admin" and c == "8") or (self.role == "user" and c == "6"):
                print("👋 Çıkış!")
                self.user = self.role = None
                break
            else:
                print("❌ Geçersiz!")
    
    def start(self):
        while True:
            print("\n" + "="*40)
            print("BANKA OTOMASYONU")
            print("="*40)
            print("1. Hesap Oluştur\n2. Giriş Yap\n3. Çıkış")
            c = input("Seçin (1-3): ").strip()
            
            if c == "1": self.new_account()
            elif c == "2":
                if self.login():
                    self.menu()
            elif c == "3":
                print("👋 Hoşça kalın!")
                break
            else:
                print("❌ Geçersiz!")

if __name__ == "__main__":
    Bank().start()
