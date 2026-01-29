#!/bin/bash
# Trading Bot Test Script Runner

echo "🤖 3 Katmanlı Trading Bot - Test Başlatılıyor..."
echo ""

# Virtual environment kontrolü
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment bulunamadı. Oluşturuluyor..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    echo "✅ Virtual environment hazır!"
    echo ""
else
    echo "✅ Virtual environment mevcut"
    source venv/bin/activate
fi

# Testleri çalıştır
echo "🧪 Testler çalıştırılıyor..."
echo ""
python test_bot.py

# Sonuç
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Tüm testler başarıyla tamamlandı!"
else
    echo ""
    echo "❌ Testlerde hata oluştu!"
    exit 1
fi
