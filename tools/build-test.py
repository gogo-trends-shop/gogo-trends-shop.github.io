# -*- coding: utf-8 -*-
"""بناء النسخة التجريبية مع حماية: يرفض البناء لو بتشاور على داتابيز الحقيقية
أو بتشارك أسماء تخزين الحقيقية (localStorage / IndexedDB)."""
import sys, re
LIVE_REF="vxvhhaswbbfvrudpvykn"
LIVE_KEY="sb_publishable_iAtb7IbhMNrhZiZMhYNXMg_fB6VOTEW"
TEST_REF="wftyrxmrokqfwnytcqzn"
TEST_KEY="sb_publishable_mjQapvHC2BYwXUXJHiWkjA_GGeD1HLY"
SRC='/tmp/cashier-fix/index.html'
OUT='/tmp/testrepo2/cashier-test/index.html'
MK='/tmp/mktest.py'

def die(m):
    print("BUILD REFUSED: "+m); sys.exit(1)

mk=open(MK,encoding='utf-8').read()
a=mk.index("shim='''")+len("shim='''"); b=mk.index("'''",a)
SHIM=mk[a:b]
if 'TEST:' not in SHIM or '__gogoTestWrapped' not in SHIM: die("الـ shim في mktest.py ناقص")

src=open(SRC,encoding='utf-8').read()
if LIVE_REF not in src: die("مصدر الحقيقي مش فيه مشروع الداتابيز الحقيقي")
if LIVE_KEY not in src: die("مصدر الحقيقي مش فيه مفتاح الداتابيز الحقيقي")
out=src.replace(LIVE_REF,TEST_REF).replace(LIVE_KEY,TEST_KEY)
if LIVE_REF in out or LIVE_KEY in out: die("لسه فيه أثر للداتابيز الحقيقية بعد الاستبدال")
if TEST_REF not in out or TEST_KEY not in out: die("مشروع/مفتاح التجريبية مش موجود")
if SHIM in out: die("الملف فيه shim بالفعل")
i=out.find('<head>')
if i<0: die("مفيش <head>")
out=out[:i+6]+SHIM+out[i+6:]
if out.count(SHIM)!=1: die("الـ shim اتحقن غلط")
if 'window.DBN=' not in out: die("تعريف قاعدة IndexedDB مش موجود")
keys=set(re.findall(r'(?:get|set|remove)Item\("(jp[a-zA-Z0-9_-]*|jpa-[a-zA-Z0-9_-]*)"', out))
if not keys: die("مش لاقي أسماء تخزين حقيقية")
# كل أسماء التخزين لازم تكون جوّه دالة الـ shim (يعني بتتغطى بالبادئة) — نتأكد إنها مش متعرّفة قبل الـ shim
shim_end=out.index('</script>', out.index(SHIM))+9
for k in keys:
    for m in re.finditer(r'(?:get|set|remove)Item\("%s"' % re.escape(k), out):
        if m.start()<shim_end: die("مفتاح تخزين بيتقرأ قبل الـ shim: "+k)
open(OUT,'w',encoding='utf-8').write(out)
print("BUILD OK: %d bytes | live_db_refs=%d | test_db_refs=%d | shim=1 | guarded_keys=%d" % (len(out), out.count(LIVE_REF), out.count(TEST_REF), len(keys)))
