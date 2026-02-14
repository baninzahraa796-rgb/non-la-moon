#!/bin/bash
# DOCTORA Panel - سكريبت التثبيت التلقائي
# المطور: @tt66_t

echo "========================================"
echo "   DOCTORA Panel - التثبيت التلقائي"
echo "   المطور: @tt66_t"
echo "========================================"
echo ""

# فحص Python
echo "🔍 فحص Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 غير مثبت!"
    echo "الرجاء تثبيت Python 3.8 أو أحدث"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✅ Python $PYTHON_VERSION متوفر"
echo ""

# فحص pip
echo "🔍 فحص pip..."
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip غير مثبت!"
    echo "الرجاء تثبيت pip"
    exit 1
fi

echo "✅ pip متوفر"
echo ""

# تثبيت المكتبات
echo "📦 تثبيت المكتبات المطلوبة..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ تم تثبيت جميع المكتبات بنجاح"
else
    echo "⚠️ حدثت بعض المشاكل في التثبيت"
    echo "جرب: pip3 install flask psutil"
fi
echo ""

# إنشاء المجلدات
echo "📁 إنشاء المجلدات..."
mkdir -p USERS
mkdir -p logs
echo "✅ تم إنشاء المجلدات"
echo ""

# فحص المنفذ
echo "🔍 فحص المنفذ 21910..."
if lsof -Pi :21910 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "⚠️ المنفذ 21910 مستخدم بالفعل!"
    echo "يمكنك تغيير المنفذ بتعيين: export SERVER_PORT=8080"
else
    echo "✅ المنفذ 21910 متاح"
fi
echo ""

# عرض معلومات البدء
echo "========================================"
echo "   ✅ اكتمل التثبيت بنجاح!"
echo "========================================"
echo ""
echo "🚀 لتشغيل السيرفر:"
echo "   python3 bot_updated.py"
echo ""
echo "🌐 افتح المتصفح على:"
echo "   http://localhost:21910"
echo ""
echo "🔐 بيانات الدخول الافتراضية:"
echo "   المستخدم: DOCTORA_ADMIN"
echo "   كلمة المرور: 123123123"
echo ""
echo "⚠️  مهم: غيّر كلمة المرور فوراً!"
echo ""
echo "📚 للمزيد من المعلومات:"
echo "   اقرأ README.md"
echo "   اقرأ QUICKSTART.md"
echo ""
echo "📱 التواصل: @tt66_t"
echo "========================================"
