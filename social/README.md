# نشر انستقرام الأوتوماتيكي (شمس أجا)

- الصور: `social/posts/` (1080×1350)، والنصوص في `social/posts.json`.
- النشر: Actions ← Instagram ← Run workflow ← اختر المنشور. يعتمد على أن الصور على فرع `main` لأن انستقرام يسحبها برابط عام.
- التقرير الأسبوعي: كل أحد 9 صباحًا بتوقيت الرياض، يظهر في ملخص التشغيل.
- الأسرار المطلوبة (Settings ← Secrets and variables ← Actions): `IG_USER_ID` و `IG_ACCESS_TOKEN`.
- التوكن (Instagram Login) بصلاحيتي `instagram_business_content_publish` و `instagram_business_manage_insights`، وينتهي بعد 60 يومًا فجدّده.
