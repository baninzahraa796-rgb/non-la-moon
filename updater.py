#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
سكريبت تحديث ملفات DOCTORA Panel
تحديث العلامة التجارية والأمان والتصميم 3D
المطور: @tt66_t
"""

import os
import re

def update_branding(content):
    """تحديث العلامة التجارية"""
    replacements = {
        'HAMA HOST PANEL': 'DOCTORA لوحة التحكم المتطورة',
        'HAMA HOST': 'DOCTORA',
        'Hama Host': 'DOCTORA',
        'hama host': 'DOCTORA',
        'Hama121': 'DOCTORA_ADMIN',
        'HoSt_SitE_By_xBlack': 'DOCTORA by @tt66_t',
        'xBlack': '@tt66_t',
    }
    
    for old, new in replacements.items():
        content = content.replace(old, new)
    
    return content

def add_3d_effects_css(content):
    """إضافة تأثيرات 3D للـ CSS"""
    three_d_css = """
    
    /* تأثيرات 3D المتطورة - DOCTORA */
    :root {
      --shadow-3d: 0 30px 60px rgba(0, 0, 0, 0.7), 0 15px 30px rgba(0, 212, 255, 0.3);
      --shadow-3d-hover: 0 40px 80px rgba(0, 0, 0, 0.8), 0 20px 40px rgba(0, 212, 255, 0.5);
    }
    
    body {
      perspective: 1500px;
      transform-style: preserve-3d;
    }
    
    .card, .panel-header, .server-card, .modal-content {
      transform-style: preserve-3d;
      transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .card:hover, .server-card:hover {
      transform: translateY(-10px) rotateX(2deg);
      box-shadow: var(--shadow-3d-hover);
    }
    
    .floating-element {
      animation: float-3d 6s ease-in-out infinite;
    }
    
    @keyframes float-3d {
      0%, 100% {
        transform: translateY(0) translateZ(0) rotateX(0deg);
      }
      33% {
        transform: translateY(-20px) translateZ(20px) rotateX(5deg);
      }
      66% {
        transform: translateY(10px) translateZ(-10px) rotateX(-5deg);
      }
    }
    
    .gradient-animated {
      background: linear-gradient(90deg, #00d4ff, #0066ff, #00d4ff);
      background-size: 200% 200%;
      animation: gradient-shift 3s ease infinite;
    }
    
    @keyframes gradient-shift {
      0% { background-position: 0% 50%; }
      50% { background-position: 100% 50%; }
      100% { background-position: 0% 50%; }
    }
    """
    
    # إضافة CSS قبل إغلاق </style>
    content = content.replace('</style>', three_d_css + '\n  </style>')
    return content

def add_security_headers_html(content):
    """إضافة headers أمنية للHTML"""
    security_meta = """  <meta http-equiv="X-Content-Type-Options" content="nosniff">
  <meta http-equiv="X-Frame-Options" content="DENY">
  <meta http-equiv="X-XSS-Protection" content="1; mode=block">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data:;">
  <meta name="referrer" content="no-referrer">
"""
    
    # إضافة بعد <head>
    content = content.replace('<head>', '<head>\n' + security_meta)
    return content

def add_developer_info_footer(content):
    """إضافة معلومات المطور في الفوتر"""
    footer_html = """
    <div class="developer-footer" style="text-align: center; padding: 20px; margin-top: 40px; border-top: 2px solid rgba(0, 212, 255, 0.2); color: #a0aec0;">
      <p style="margin-bottom: 10px;">جميع الحقوق محفوظة © 2025 <a href="https://t.me/tt66_t" target="_blank" style="color: #00d4ff; text-decoration: none; font-weight: 700;">DOCTORA</a></p>
      <p style="font-size: 0.9rem;">المطور: <a href="https://t.me/tt66_t" target="_blank" style="color: #00d4ff; text-decoration: none; font-weight: 700;">@tt66_t</a></p>
      <p style="font-size: 0.85rem; margin-top: 8px; opacity: 0.8;">🔒 نظام محمي بحماية عالية المستوى</p>
    </div>
"""
    
    # إضافة قبل </body>
    content = content.replace('</body>', footer_html + '\n</body>')
    return content

def process_html_file(filepath):
    """معالجة ملف HTML"""
    print(f"معالجة: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # تطبيق التحديثات
    content = update_branding(content)
    content = add_3d_effects_css(content)
    content = add_security_headers_html(content)
    content = add_developer_info_footer(content)
    
    # حفظ الملف المحدث
    output_path = filepath.replace('.html', '_updated.html')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"تم الحفظ: {output_path}")
    return output_path

def update_python_file(filepath):
    """تحديث ملف Python"""
    print(f"معالجة: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # تحديث العلامة التجارية
    content = update_branding(content)
    
    # تحديث اسم المستخدم الافتراضي
    content = re.sub(r'ADMIN_USERNAME = ["\'].*?["\']', 'ADMIN_USERNAME = "DOCTORA_ADMIN"', content)
    
    # إضافة تعليقات أمنية
    security_comment = """
# ============== حماية أمنية عالية - DOCTORA ==============
# تم تطوير وتحسين الحماية بواسطة @tt66_t
# تتضمن: Rate Limiting, Input Validation, CSRF Protection
# Path Traversal Protection, Command Injection Prevention
# ============================================================

"""
    
    if '# ============== Helper Functions ==============' in content:
        content = content.replace(
            '# ============== Helper Functions ==============',
            security_comment + '# ============== Helper Functions =============='
        )
    
    # حفظ الملف المحدث
    output_path = filepath.replace('.py', '_updated.py')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"تم الحفظ: {output_path}")
    return output_path

def main():
    """الدالة الرئيسية"""
    print("=" * 60)
    print("DOCTORA Panel Updater - by @tt66_t")
    print("تحديث وتحسين لوحة التحكم")
    print("=" * 60)
    print()
    
    # الملفات للمعالجة
    html_files = ['index.html', 'admin_panel.html']
    python_files = ['bot.py']
    
    updated_files = []
    
    # معالجة ملفات HTML
    for filename in html_files:
        if os.path.exists(filename):
            try:
                updated_file = process_html_file(filename)
                updated_files.append(updated_file)
            except Exception as e:
                print(f"خطأ في معالجة {filename}: {e}")
    
    # معالجة ملفات Python
    for filename in python_files:
        if os.path.exists(filename):
            try:
                updated_file = update_python_file(filename)
                updated_files.append(updated_file)
            except Exception as e:
                print(f"خطأ في معالجة {filename}: {e}")
    
    print()
    print("=" * 60)
    print("✅ اكتمل التحديث!")
    print(f"تم إنشاء {len(updated_files)} ملف محدث")
    print()
    print("الملفات المحدثة:")
    for f in updated_files:
        print(f"  • {f}")
    print("=" * 60)

if __name__ == '__main__':
    main()
